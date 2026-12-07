# audit：运行数据说明

最后修改：2026-11-29 03:41（Asia/Shanghai）

八组终审：600份实际首轮消息与基线一致，所有通过格式检查规则的回放结果一致，思考开关及权重身份核对通过。

```json
{
  "time": "2026-11-29 03:41",
  "groups": 8,
  "answers": 600,
  "verified": true,
  "frozen_inputs_unchanged": true,
  "weights_consistent_within_model": {
    "qwen17b": "9860780f3a1fab1f8f909a1b549ea3e62c22d19ab1a492b3a1026b38c5bd3ec3",
    "qwen4b": "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
  },
  "execution_code_hashes": {
    "experiment_suite.py": "7ea6619ee405d428eddb6b6befc08235305abd8ca3243d030f11f7a779123d74",
    "run_benchmark50.py": "3b88fdbc6a1a272aa2648da273a2f385aabf1797c98b13e099a168af98c4f90b",
    "benchmark_easy100.py": "4badea99c1f183d04c0577953caa24fe1ba7e91cec01bd2a0c7aa5308ef94508"
  },
  "all_local_servers_stopped": true,
  "all_json_have_chinese_companions": true,
  "groups_checked": [
    {
      "id": "qwen17b_old50_nothink",
      "answers": 50,
      "first_prompts_match": true,
      "replayed_rules": 42,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 0,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 8,
        "runtime_error": 2,
        "behavior_mismatch": 10,
        "passed": 30
      }
    },
    {
      "id": "qwen17b_old50_think",
      "answers": 50,
      "first_prompts_match": true,
      "replayed_rules": 42,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 71,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 8,
        "runtime_error": 11,
        "behavior_mismatch": 5,
        "passed": 26
      }
    },
    {
      "id": "qwen17b_easy100_nothink",
      "answers": 100,
      "first_prompts_match": true,
      "replayed_rules": 98,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 0,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 2,
        "runtime_error": 0,
        "behavior_mismatch": 1,
        "passed": 97
      }
    },
    {
      "id": "qwen17b_easy100_think",
      "answers": 100,
      "first_prompts_match": true,
      "replayed_rules": 93,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 134,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 7,
        "runtime_error": 2,
        "behavior_mismatch": 4,
        "passed": 87
      }
    },
    {
      "id": "qwen4b_old50_nothink",
      "answers": 50,
      "first_prompts_match": true,
      "replayed_rules": 47,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 0,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 3,
        "runtime_error": 8,
        "behavior_mismatch": 10,
        "passed": 29
      }
    },
    {
      "id": "qwen4b_old50_think",
      "answers": 50,
      "first_prompts_match": true,
      "replayed_rules": 49,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 53,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 1,
        "runtime_error": 10,
        "behavior_mismatch": 3,
        "passed": 36
      }
    },
    {
      "id": "qwen4b_easy100_nothink",
      "answers": 100,
      "first_prompts_match": true,
      "replayed_rules": 100,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 0,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 0,
        "runtime_error": 0,
        "behavior_mismatch": 0,
        "passed": 100
      }
    },
    {
      "id": "qwen4b_easy100_think",
      "answers": 100,
      "first_prompts_match": true,
      "replayed_rules": 100,
      "replays_match_saved_results": true,
      "actual_reasoning_calls": 101,
      "network_error_calls": 0,
      "failure_stages": {
        "static_failed": 0,
        "runtime_error": 0,
        "behavior_mismatch": 3,
        "passed": 97
      }
    }
  ]
}
```
