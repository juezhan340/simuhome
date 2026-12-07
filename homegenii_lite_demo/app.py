"""中文：提供仅监听本机的轻量审阅界面，展示完整检索、生成与批准流程。"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading

from core import Pipeline, write_json, run_case
from fixtures import demo_cases
from model_client import FixtureProvider, ModelProvider, load_settings


ROOT = Path(__file__).parent
PENDING = {}
LOCK = threading.Lock()
PIPELINES = {}


class Handler(BaseHTTPRequestHandler):
    """中文：固定路径的本地接口，不接受文件路径或任意后端地址。"""

    def log_message(self, fmt, *args):
        """中文：只记录普通请求，不记录请求体或模型凭据。"""
        return

    def respond(self, value, status=200):
        """中文：返回UTF-8 JSON并禁止跨源读写。"""
        raw = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_GET(self):
        """中文：提供单页与场景配置，客户端永远拿不到API密钥。"""
        if self.path == "/":
            raw = (ROOT / "web" / "index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
        elif self.path == "/api/config":
            settings = load_settings()
            self.respond({"cases": {k: x["query"] for k, x in demo_cases().items()},
                          "llm_available": bool(settings.get("DEEPSEEK_API_KEY")), "model": settings.get("DEEPSEEK_MODEL")})
        else: self.respond({"error": "not found"}, 404)

    def do_POST(self):
        """中文：生成后停在待审阅状态；批准只登记Demo规则，不部署真实HA规则。"""
        origin = self.headers.get("Origin")
        if origin and origin not in {"http://127.0.0.1:8767", "http://localhost:8767"}:
            self.respond({"error": "不接受跨源写入"}, 403); return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 20000: raise ValueError("请求长度不合法")
            body = json.loads(self.rfile.read(length))
            if self.path == "/api/generate":
                name = body.get("provider", "fixture")
                if name not in {"fixture", "llm"}: raise ValueError("未知provider")
                case = body.get("case")
                if case not in demo_cases(): raise ValueError("未知演示场景")
                query = str(body.get("query", "")).strip()
                if not query or len(query) > 2000: raise ValueError("需求长度不合法")
                if name == "fixture" and query != demo_cases()[case]["query"]:
                    raise ValueError("离线回放仅支持原预设需求；修改自然语言后请选择真实LLM")
                with LOCK:
                    if name not in PIPELINES: PIPELINES[name] = Pipeline(FixtureProvider() if name == "fixture" else ModelProvider())
                    result = PIPELINES[name].generate(query, case=case, inject_error=bool(body.get("inject_error")))
                    if result["status"] == "pending_review":
                        PENDING[result["id"]] = result
                        write_json(ROOT / "outputs" / "ui" / (result["id"] + ".json"), result, "界面候选规则")
                self.respond(result)
            elif self.path == "/api/approve":
                with LOCK:
                    result = PENDING.get(body.get("id"))
                    if not result: raise ValueError("未找到待审阅候选")
                    if not result.get("behavior_test", {}).get("passed"): raise ValueError("预设场景验收未通过，不能登记为已验证规则")
                    result["status"] = "approved_demo_rule"
                    result["approval"] = {"approved": True, "source": "local UI button"}
                    write_json(ROOT / "outputs" / "ui" / (result["id"] + ".json"), result, "界面已批准规则")
                    write_json(ROOT / "outputs" / "approved_rules.json", {k: v["rule"] for k, v in PENDING.items() if v["status"] == "approved_demo_rule"}, "已批准Demo规则")
                self.respond({"status": result["status"], "scope": "Demo登记；未部署真实HA自动化", "behavior_test": result["behavior_test"]})
            elif self.path == "/api/replay":
                with LOCK:
                    result = PENDING.get(body.get("id"))
                    if not result or result["status"] != "approved_demo_rule":
                        raise ValueError("请先审阅并批准候选")
                    # 中文：批准后重新初始化演示家庭并实际重放事件，与批准前的沙箱验收分开记录。
                    execution = run_case(result["rule"], demo_cases()[result["case"]])
                    result["approved_execution"] = execution
                    write_json(ROOT / "outputs" / "ui" / (result["id"] + ".json"), result, "批准后触发执行记录")
                self.respond({"scope": "已在独立模拟家庭重放触发并执行脚本；未部署HA", "execution": execution})
            else: self.respond({"error": "not found"}, 404)
        except Exception as exc:
            self.respond({"error": type(exc).__name__ + ": " + str(exc)}, 400)


def main():
    """中文：仅在localhost提供界面，避免默认暴露到局域网。"""
    print("HomeGenii Lite: http://127.0.0.1:8767", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8767), Handler).serve_forever()


if __name__ == "__main__":
    main()
