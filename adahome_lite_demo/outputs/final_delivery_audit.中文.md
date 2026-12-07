# final_delivery_audit：数据说明

最后修改：2026-11-29 22:02（Asia/Shanghai）

交付终审：固定数据和执行代码、270单轮实例、216偏好轮次、真实CLI验收、凭据未落盘、链接及中文说明齐全；仅本轮模型服务已回收。

[完整JSON](final_delivery_audit.json)

```json
{
  "time": "2026-11-29 22:02",
  "final_data_directory": "data_v2",
  "final_run": "outputs/run_20261129_v2",
  "single_instances": 270,
  "preference_method_turns": 216,
  "data_frozen_unchanged": true,
  "execution_sources_unchanged": true,
  "all_json_chinese_docs_present": true,
  "functions_and_modules_have_chinese_docs": true,
  "local_doc_links_valid": true,
  "credential_leaks_found": 0,
  "interactive_acceptance_passed": true,
  "owned_model_services_shutdown": [
    {
      "path": "outputs\\run_20261129_v1\\server_shutdown.json",
      "pid": 30152,
      "stopped": true
    },
    {
      "path": "outputs\\run_20261129_v2\\server_shutdown.json",
      "pid": 38660,
      "stopped": true
    },
    {
      "path": "outputs\\interactive_demo\\demo_1795960645331885500\\server_shutdown.json",
      "pid": 1356,
      "stopped": true
    },
    {
      "path": "outputs\\interactive_demo\\demo_1795960700618524200\\server_shutdown.json",
      "pid": 39688,
      "stopped": true
    },
    {
      "path": "outputs\\interactive_demo\\demo_1795960718895988800\\server_shutdown.json",
      "pid": 40836,
      "stopped": true
    }
  ],
  "formal_audit": {
    "time": "2026-11-29 21:55",
    "single_instances": 270,
    "preference_instances": 216,
    "all_single_replays_match": true,
    "frozen_data_unchanged": true,
    "feedback_written_after_prediction": true,
    "execution_sources_unchanged_during_final_run": true,
    "local_raw_calls": 809,
    "http_errors": 0,
    "length_limited": 0,
    "missing_json_companions": []
  },
  "single_spec_scores": {
    "always_direct": 63,
    "always_cod": 42,
    "adaptive": 59
  },
  "preference_before_feedback": {
    "none": 4,
    "recent": 46,
    "weighted": 45
  }
}
```
