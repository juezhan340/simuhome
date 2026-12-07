"""中文：调用已有OpenAI兼容API，或显式回放离线规则fixture。"""

import json
import os
from pathlib import Path
import re
import time
import requests

from fixtures import fixture_rule


def load_settings(env_file=None):
    """中文：优先读取本Demo的.env，兼容旧配置；凭据不写入日志、提示词或产物。"""
    values = {}
    local_env = Path(__file__).resolve().parent / ".env"
    legacy_env = Path(__file__).resolve().parents[1] / "ha_mcp_server" / ".env"
    # 中文：显式路径优先，其次使用Demo专用文件；没有专用文件时才兼容旧MCP配置。
    path = Path(env_file) if env_file else (local_env if local_env.exists() else legacy_env)
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            match = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)", line)
            if match: values[match[1]] = match[2].strip().strip('"').strip("'")
    for key in ("DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL"):
        if os.getenv(key): values[key] = os.environ[key]
    return values


class ModelProvider:
    """中文：真实模型生成接口；不在失败时偷偷切换成规则模板。"""

    def __init__(self, env_file=None):
        """中文：初始化模型与请求地址，缺少凭据时明确报错。"""
        settings = load_settings(env_file)
        self.key = settings.get("DEEPSEEK_API_KEY", "")
        self.model = settings.get("DEEPSEEK_MODEL", "deepseek-flash")
        base = settings.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
        self.url = base + ("/chat/completions" if base.endswith("/v1") else "/v1/chat/completions")
        if not self.key: raise ValueError("缺少DEEPSEEK_API_KEY；可用--provider fixture显式离线回放")
        self.name = "llm"

    def generate(self, system, user, case=None, feedback=None, previous=None):
        """中文：发送真实生成/纠错请求，只返回安全的模型元信息与JSON候选。"""
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        if previous is not None:
            messages.extend([{"role": "assistant", "content": json.dumps(previous, ensure_ascii=False)},
                             {"role": "user", "content": "验证失败，请修正并重新输出完整JSON：" + str(feedback)}])
        start = time.perf_counter()
        response = requests.post(self.url, headers={"Authorization": "Bearer " + self.key},
            json={"model": self.model, "messages": messages, "temperature": 0,
                  "max_tokens": 2200, "thinking": {"type": "disabled"},
                  "response_format": {"type": "json_object"}}, timeout=(15, 90))
        if not response.ok: raise RuntimeError(f"模型API返回HTTP {response.status_code}，未输出响应体以避免泄漏配置")
        payload = response.json()
        text = payload["choices"][0]["message"]["content"].strip()
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
        return json.loads(text), {"provider": "llm", "model": payload.get("model", self.model),
                "seconds": round(time.perf_counter() - start, 4), "usage": payload.get("usage", {})}


class FixtureProvider:
    """中文：仅供已命名场景回归测试的确定性回放，不能代表LLM生成能力。"""

    name = "fixture"
    model = "offline-fixture-not-llm"

    def generate(self, system, user, case=None, feedback=None, previous=None):
        """中文：返回显式指定的测试规则；任意自然语言请求不会被伪装成理解成功。"""
        if not case: raise ValueError("fixture模式必须指定已有case，不支持任意自然语言")
        return fixture_rule(case), {"provider": self.name, "model": self.model, "seconds": 0, "usage": {}}
