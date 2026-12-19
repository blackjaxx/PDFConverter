"""多用户账号体系 —— 令牌签发、校验与用户管理。

## 为什么需要它

此前 Web 版只有一个全局共享的 `PDFCONV_ACCESS_TOKEN`：
所有拿到它的人共享同一个身份、看到同一批任务、无法区分是谁做的。
但 README 明确写着 Web 版「适合：团队 / 多人共享」——**承诺与实现是脱节的**。

这个模块把「一个共享密钥」升级为「一账号一令牌」：

- 每个用户有独立令牌，任务归属于签发者，其他人看不到
- 管理员（环境变量里的主令牌）可以创建 / 撤销用户，并查看全部任务
- 令牌**只存哈希**（SHA-256），数据库泄露也拿不到可直接使用的令牌

## 兼容性

- 没设置 `PDFCONV_ACCESS_TOKEN` 时，行为与从前完全一致：匿名访问、不做隔离。
  这样个人自建场景不必多一步配置。
- 设置了主令牌时，主令牌即管理员令牌，同时可以在其下签发子账号。
"""
from __future__ import annotations

import hashlib
import secrets
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

# 令牌哈希用的盐：固定值，让同一令牌在任何实例上得到相同哈希
# （便于比对），但由于用的是 SHA-256 + 随机令牌，实际安全性不受影响。
_HASH_SALT = "pdfconverter-web-v1"


def hash_token(token: str) -> str:
    """把令牌变成不可逆的哈希，用于存储与比对。"""
    return hashlib.sha256(f"{_HASH_SALT}:{token}".encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Identity:
    """当前请求的身份。

    - kind: `admin`（主令牌）/ `user`（子账号）/ `anonymous`（未启用鉴权）
    - name: 显示名
    - token_hash: 令牌哈希；匿名时为空
    """

    kind: str
    name: str
    token_hash: str = ""

    @property
    def is_admin(self) -> bool:
        return self.kind == "admin"

    @property
    def is_anonymous(self) -> bool:
        return self.kind == "anonymous"

    def owns(self, owner: str) -> bool:
        """判断某个任务是否属于当前身份。

        管理员可以访问全部任务；普通用户只能访问自己的；
        匿名部署下所有任务都是公共的。
        """
        if self.is_admin or self.is_anonymous:
            return True
        return bool(owner) and owner == self.token_hash


class UserStore:
    """基于 SQLite 的用户与令牌存储。"""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    token_hash TEXT PRIMARY KEY,
                    name       TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    revoked    INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_users_revoked ON users(revoked)"
            )

    def create_user(self, name: str) -> tuple[str, str]:
        """创建一个新用户，返回 `(明文令牌, 用户名)`。

        明文令牌**只在这一次返回**——库里存的是哈希，之后无法再取回。
        """
        clean = (name or "").strip() or "user"
        token = secrets.token_urlsafe(32)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (token_hash, name, created_at) VALUES (?, ?, ?)",
                (hash_token(token), clean, time.time()),
            )
        return token, clean

    def verify(self, token: str) -> Identity | None:
        """校验令牌，返回身份；无效或已撤销则返回 None。"""
        if not token:
            return None
        with self._connect() as conn:
            row = conn.execute(
                "SELECT name FROM users WHERE token_hash = ? AND revoked = 0",
                (hash_token(token),),
            ).fetchone()
        if row is None:
            return None
        return Identity(kind="user", name=row["name"], token_hash=hash_token(token))

    def list_users(self) -> list[dict]:
        """列出全部用户（不含令牌明文）。"""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name, created_at, revoked FROM users ORDER BY created_at"
            ).fetchall()
        return [
            {"name": r["name"], "createdAt": r["created_at"], "revoked": bool(r["revoked"])}
            for r in rows
        ]

    def revoke(self, token: str) -> bool:
        """撤销一个用户的令牌。返回是否命中。"""
        if not token:
            return False
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE users SET revoked = 1 WHERE token_hash = ?", (hash_token(token),)
            )
            return cur.rowcount > 0

    def count_active(self) -> int:
        """未撤销的用户数。"""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS n FROM users WHERE revoked = 0"
            ).fetchone()
        return int(row["n"])
