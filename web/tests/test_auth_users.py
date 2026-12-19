"""多用户账号体系测试。

此前 Web 版只有一个全局共享令牌，所有人共享同一身份、看到同一批任务，
但 README 承诺的是「团队 / 多人共享」。这个模块把共享密钥升级为
「一账号一令牌 + 任务按人隔离」。
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.auth import Identity, UserStore, hash_token  # noqa: E402

class TestUserStore:
    """用户存储的基本行为。"""

    @pytest.fixture()
    def store(self, tmp_path):
        return UserStore(tmp_path / "users.db")

    def test_create_and_verify(self, store):
        token, name = store.create_user("张三")
        assert name == "张三"
        assert token
        identity = store.verify(token)
        assert identity is not None
        assert identity.kind == "user"
        assert identity.name == "张三"

    def test_token_is_not_stored_in_plaintext(self, store, tmp_path):
        """令牌只存哈希——库文件泄露也拿不到可直接使用的令牌。"""
        token, _ = store.create_user("李四")
        raw = (tmp_path / "users.db").read_bytes()
        assert token.encode() not in raw
        assert hash_token(token).encode() in raw

    def test_verify_rejects_unknown_token(self, store):
        assert store.verify("never-issued") is None
        assert store.verify("") is None

    def test_revoked_token_no_longer_verifies(self, store):
        token, _ = store.create_user("王五")
        assert store.verify(token) is not None
        assert store.revoke(token) is True
        assert store.verify(token) is None

    def test_revoke_unknown_token_returns_false(self, store):
        assert store.revoke("nope") is False

    def test_list_users_excludes_revoked_flag_only(self, store):
        store.create_user("甲")
        token_b, _ = store.create_user("乙")
        store.revoke(token_b)
        users = store.list_users()
        assert len(users) == 2
        assert {u["name"] for u in users} == {"甲", "乙"}
        revoked = {u["name"]: u["revoked"] for u in users}
        assert revoked["甲"] is False
        assert revoked["乙"] is True

    def test_count_active(self, store):
        store.create_user("甲")
        token_b, _ = store.create_user("乙")
        store.revoke(token_b)
        assert store.count_active() == 1

    def test_empty_name_gets_default(self, store):
        token, name = store.create_user("   ")
        assert name == "user"


class TestIdentityOwnership:
    """身份与任务归属的判定。"""

    def test_admin_owns_everything(self):
        admin = Identity(kind="admin", name="admin", token_hash="h")
        assert admin.owns("")
        assert admin.owns("someone-else")

    def test_anonymous_owns_everything(self):
        anon = Identity(kind="anonymous", name="anonymous")
        assert anon.owns("")
        assert anon.owns("someone-else")

    def test_user_only_owns_own_tasks(self):
        user = Identity(kind="user", name="张三", token_hash="mine")
        assert user.owns("mine")
        assert not user.owns("theirs")
        assert not user.owns("")


class TestMultiUserAPI:
    """HTTP 接口层的行为。"""

    @pytest.fixture(autouse=True)
    def admin_token(self, monkeypatch):
        from app import main as main_module

        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "admin-secret")
        self.main = main_module

    def _admin_headers(self):
        return {"X-Access-Token": "admin-secret"}

    def test_me_reports_admin(self, client):
        resp = client.get("/api/me", headers=self._admin_headers())
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "admin"
        assert data["isAdmin"] is True

    def test_me_requires_token(self, client):
        assert client.get("/api/me").status_code == 401

    def test_admin_can_create_user(self, client):
        resp = client.post("/api/users", headers=self._admin_headers(),
                           json={"name": "张三"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "张三"
        assert data["token"]

    def test_created_token_can_access_api(self, client):
        token = client.post("/api/users", headers=self._admin_headers(),
                            json={"name": "李四"}).json()["token"]
        resp = client.get("/api/me", headers={"X-Access-Token": token})
        assert resp.status_code == 200
        assert resp.json()["kind"] == "user"
        assert resp.json()["name"] == "李四"

    def test_non_admin_cannot_create_user(self, client):
        token = client.post("/api/users", headers=self._admin_headers(),
                            json={"name": "李四"}).json()["token"]
        resp = client.post("/api/users", headers={"X-Access-Token": token},
                           json={"name": "王五"})
        assert resp.status_code == 403

    def test_non_admin_cannot_list_users(self, client):
        token = client.post("/api/users", headers=self._admin_headers(),
                            json={"name": "李四"}).json()["token"]
        resp = client.get("/api/users", headers={"X-Access-Token": token})
        assert resp.status_code == 403

    def test_admin_can_list_and_revoke(self, client):
        created = client.post("/api/users", headers=self._admin_headers(),
                               json={"name": "赵六"}).json()
        token = created["token"]
        listing = client.get("/api/users", headers=self._admin_headers()).json()
        assert any(u["name"] == "赵六" for u in listing["users"])

        resp = client.delete(f"/api/users/{token}", headers=self._admin_headers())
        assert resp.status_code == 200
        # 撤销后令牌立即失效
        assert client.get("/api/me", headers={"X-Access-Token": token}).status_code == 401

    def test_invalid_token_rejected(self, client):
        resp = client.get("/api/me", headers={"X-Access-Token": "wrong"})
        assert resp.status_code == 401


class TestJobIsolation:
    """任务按人隔离——这是账号体系存在的核心理由。"""

    @pytest.fixture(autouse=True)
    def admin_token(self, monkeypatch):
        from app import main as main_module

        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "admin-secret")

    def _user_token(self, client, name):
        return client.post("/api/users",
                           headers={"X-Access-Token": "admin-secret"},
                           json={"name": name}).json()["token"]

    def _create_job(self, client, token):
        resp = client.post(
            "/api/jobs",
            headers={"X-Access-Token": token},
            data={"type": "pdfToText", "params": "{}"},
            files={"files": ("in.pdf", b"%PDF-1.4 fake", "application/pdf")},
        )
        assert resp.status_code == 200, resp.text
        return resp.json()["id"]

    def test_user_sees_only_own_jobs(self, client, monkeypatch):
        from app import orchestrator as orchestrator_module

        # 换成假引擎，避免真的去调 pdftotext
        async def fake_engine(ctx):
            out = ctx.output("input", "_text", "txt")
            out.write_text("x", "utf-8")
            return [out]

        monkeypatch.setitem(orchestrator_module.ENGINES, "pdfToText", fake_engine)

        token_a = self._user_token(client, "甲")
        token_b = self._user_token(client, "乙")
        job_a = self._create_job(client, token_a)

        # 甲看得到自己的任务
        jobs_a = client.get("/api/jobs", headers={"X-Access-Token": token_a}).json()
        assert any(j["id"] == job_a for j in jobs_a)

        # 乙看不到
        jobs_b = client.get("/api/jobs", headers={"X-Access-Token": token_b}).json()
        assert not any(j["id"] == job_a for j in jobs_b)

        # 乙直接访问该任务 → 404（不用 403，避免泄露任务是否存在）
        resp = client.get(f"/api/jobs/{job_a}", headers={"X-Access-Token": token_b})
        assert resp.status_code == 404

    def test_admin_sees_all_jobs(self, client, monkeypatch):
        from app import orchestrator as orchestrator_module

        async def fake_engine(ctx):
            out = ctx.output("input", "_text", "txt")
            out.write_text("x", "utf-8")
            return [out]

        monkeypatch.setitem(orchestrator_module.ENGINES, "pdfToText", fake_engine)

        token_a = self._user_token(client, "甲")
        job_a = self._create_job(client, token_a)

        jobs = client.get("/api/jobs",
                          headers={"X-Access-Token": "admin-secret"}).json()
        assert any(j["id"] == job_a for j in jobs)
