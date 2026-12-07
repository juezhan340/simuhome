# 本轮自动测试、原生执行与文档链接验收

最后修改：2026-11-27 23:05（Asia/Shanghai）

同名JSON保存本次本轮自动测试、原生执行与文档链接验收。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:05",
  "pytest": {
    "passed": 36,
    "seconds": 3.23,
    "command": "python -m pytest homegenii_lite_demo/tests -q"
  },
  "native_events": {
    "passed": 4,
    "total": 4
  },
  "native_clock_passed": true,
  "markdown_checked": [
    {
      "document": "deploy/08_HomeGenii轻量复现_方法对应与实测结果.md",
      "local_links": 17,
      "fences_balanced": true
    },
    {
      "document": "deploy/09_HomeGenii核心接口与Agent组件说明.md",
      "local_links": 9,
      "fences_balanced": true
    },
    {
      "document": "homegenii_lite_demo/01_运行说明.md",
      "local_links": 2,
      "fences_balanced": true
    },
    {
      "document": "homegenii_lite_demo/native_ha.中文.md",
      "local_links": 0,
      "fences_balanced": true
    },
    {
      "document": "homegenii_lite_demo/run_native_demo.中文.md",
      "local_links": 0,
      "fences_balanced": true
    }
  ],
  "missing_links": [],
  "source": "本轮实际命令输出与原生运行记录；历史产物不覆盖。"
}
```
