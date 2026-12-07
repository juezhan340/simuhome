# 本地界面交互与布局验证

最后修改：2026-11-27 21:51（Asia/Shanghai）

同名JSON保存本次本地界面交互与布局验证。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "http_status": 200,
  "cases": 8,
  "fixture_ui": {
    "provider": "fixture",
    "attempts": 2,
    "before_validation": true,
    "after_approval": true
  },
  "llm_ui": {
    "provider": "llm",
    "status": "预设场景行为验证通过；请核对意图与代码。",
    "passed": true,
    "attempts": 1
  },
  "page_errors": [],
  "desktop_overflow": false,
  "mobile_overflow": false
}
```
