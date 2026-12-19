"""大模型配置的环境变量测试。

Web 版此前把服务商硬编码成 DeepSeek（`DEEPSEEK_BASE_URL` / `DEEPSEEK_MODEL`），
但协议层本来就是 OpenAI 兼容的——改成 `LLM_*` 后，任何兼容端点都能接上，
**老的部署脚本不需要改**（`DEEPSEEK_*` 作为兼容别名保留）。
"""
import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture()
def reload_config(monkeypatch):
    """重新加载 config 模块，并在结束后恢复默认环境。"""
    from app import config

    def _reload():
        return importlib.reload(config)

    yield _reload
    # 清掉测试期间设置的环境变量后恢复
    for key in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY",
                "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL", "DEEPSEEK_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    importlib.reload(config)


class TestLLMConfig:
    """LLM_* 环境变量与 DEEPSEEK_* 兼容别名。"""

    def test_llm_vars_take_precedence(self, reload_config, monkeypatch):
        monkeypatch.setenv("LLM_BASE_URL", "http://localhost:11434")
        monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        monkeypatch.setenv("LLM_MODEL", "qwen2.5:7b")
        monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-chat")
        config = reload_config()
        assert config.LLM_BASE_URL == "http://localhost:11434"
        assert config.LLM_MODEL == "qwen2.5:7b"

    def test_deepseek_alias_still_works(self, reload_config, monkeypatch):
        """老部署脚本只设 DEEPSEEK_* 时依然可用。"""
        monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-chat")
        monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-legacy")
        config = reload_config()
        assert config.LLM_BASE_URL == "https://api.deepseek.com"
        assert config.LLM_MODEL == "deepseek-chat"
        assert config.LLM_API_KEY == "sk-legacy"

    def test_legacy_names_are_aliases(self, reload_config, monkeypatch):
        """旧的常量名指向新常量，不会出现两套配置源。"""
        monkeypatch.setenv("LLM_BASE_URL", "http://localhost:11434")
        config = reload_config()
        assert config.DEEPSEEK_BASE_URL == config.LLM_BASE_URL
        assert config.DEEPSEEK_MODEL == config.LLM_MODEL
        assert config.DEEPSEEK_API_KEY == config.LLM_API_KEY

    def test_defaults_when_unset(self, reload_config, monkeypatch):
        for key in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY",
                    "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL", "DEEPSEEK_API_KEY"):
            monkeypatch.delenv(key, raising=False)
        config = reload_config()
        assert config.LLM_BASE_URL == "https://api.deepseek.com"
        assert config.LLM_MODEL == "deepseek-chat"
        assert config.LLM_API_KEY == ""

    def test_empty_llm_var_falls_back_to_alias(self, reload_config, monkeypatch):
        """LLM_BASE_URL 设为空串时，应回落到兼容别名而不是变成空地址。"""
        monkeypatch.setenv("LLM_BASE_URL", "")
        monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        config = reload_config()
        assert config.LLM_BASE_URL == "https://api.deepseek.com"


class TestCatalogEngineLabel:
    """AI 类型的引擎标识与显示名不再绑定 DeepSeek。"""

    def test_ai_types_use_generic_engine(self):
        from app.catalog import TYPES_BY_KEY

        for key in ("pdfAISummary", "pdfAITranslate", "pdfAIToMarkdown"):
            t = TYPES_BY_KEY[key]
            assert t.engine == "llm", f"{key} 的引擎标识应为 llm"
            assert t.engine_display == "AI", f"{key} 的引擎显示名应为 AI"

    def test_display_names_have_no_vendor_suffix(self):
        """用户可能用的是 Ollama，显示名不该再写死 DeepSeek。"""
        from app.catalog import TYPES_BY_KEY

        for key in ("pdfAISummary", "pdfAITranslate", "pdfAIToMarkdown"):
            assert "DeepSeek" not in TYPES_BY_KEY[key].display

    def test_category_label_is_generic(self):
        from app.catalog import CATEGORIES

        ai_cat = [c for c in CATEGORIES if c[0] == "ai"][0]
        assert ai_cat[1] == "AI"
