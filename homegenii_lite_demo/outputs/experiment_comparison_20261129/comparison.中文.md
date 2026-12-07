# comparison：运行数据说明

最后修改：2026-11-29 01:52（Asia/Shanghai）

两项连续实验总览及最终核验：新100题三组同提示，全部可执行规则回放结果一致，冻结数据和评分代码未变，服务已回收。旧50题仍保留已知评分缺陷。

```json
{
  "time": "2026-11-29 01:52",
  "old50_thinking": {
    "time": "2026-11-29 01:36",
    "dataset": "old50",
    "model": "qwen3-0.6b-q4_0-local",
    "thinking": true,
    "workers": 5,
    "questions": 50,
    "first_passed": 8,
    "passed": 11,
    "accuracy": 0.22,
    "max_http_concurrency": 5,
    "formal_calls": 107,
    "calls_with_reasoning": 107,
    "length_limited_calls": 1,
    "http_errors": 0,
    "usage": {
      "completion_tokens": 80649,
      "prompt_tokens": 226792,
      "total_tokens": 307441
    },
    "wall_seconds": 417.217,
    "task_seconds_median": 34.64385,
    "task_seconds_max": 210.7431,
    "failed_ids": [
      "Q002",
      "Q003",
      "Q004",
      "Q005",
      "Q006",
      "Q007",
      "Q010",
      "Q011",
      "Q012",
      "Q013",
      "Q014",
      "Q015",
      "Q017",
      "Q019",
      "Q020",
      "Q021",
      "Q023",
      "Q024",
      "Q025",
      "Q026",
      "Q027",
      "Q028",
      "Q029",
      "Q030",
      "Q031",
      "Q032",
      "Q033",
      "Q034",
      "Q035",
      "Q036",
      "Q037",
      "Q038",
      "Q039",
      "Q040",
      "Q042",
      "Q046",
      "Q047",
      "Q048",
      "Q050"
    ],
    "per_family": {
      "aggregate": {
        "total": 5,
        "passed": 4
      },
      "cooldown": {
        "total": 5,
        "passed": 0
      },
      "double_event": {
        "total": 5,
        "passed": 0
      },
      "duration": {
        "total": 5,
        "passed": 1
      },
      "mode_branch": {
        "total": 5,
        "passed": 2
      },
      "mode_group": {
        "total": 5,
        "passed": 0
      },
      "power": {
        "total": 5,
        "passed": 1
      },
      "schedule": {
        "total": 5,
        "passed": 2
      },
      "sequence": {
        "total": 5,
        "passed": 0
      },
      "threshold": {
        "total": 5,
        "passed": 1
      }
    },
    "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
  },
  "old50_historical_nothink": {
    "time": "2026-11-28 19:41",
    "model": "Qwen3-0.6B",
    "quantization": "Q4_0 GGUF",
    "thinking": false,
    "workers": 5,
    "max_observed_http_concurrency": 5,
    "questions": 50,
    "first_passed": 5,
    "first_accuracy": 0.1,
    "after_static_repair_passed": 5,
    "after_static_repair_accuracy": 0.1,
    "per_family": {
      "threshold": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "schedule": {
        "total": 5,
        "first_passed": 4,
        "passed": 4
      },
      "mode_group": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "mode_branch": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "duration": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "cooldown": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "sequence": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "double_event": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      },
      "aggregate": {
        "total": 5,
        "first_passed": 1,
        "passed": 1
      },
      "power": {
        "total": 5,
        "first_passed": 0,
        "passed": 0
      }
    },
    "failed_ids": [
      "Q001",
      "Q002",
      "Q003",
      "Q004",
      "Q005",
      "Q010",
      "Q011",
      "Q012",
      "Q013",
      "Q014",
      "Q015",
      "Q016",
      "Q017",
      "Q018",
      "Q019",
      "Q020",
      "Q021",
      "Q022",
      "Q023",
      "Q024",
      "Q025",
      "Q026",
      "Q027",
      "Q028",
      "Q029",
      "Q030",
      "Q031",
      "Q032",
      "Q033",
      "Q034",
      "Q035",
      "Q036",
      "Q037",
      "Q038",
      "Q039",
      "Q040",
      "Q041",
      "Q042",
      "Q044",
      "Q045",
      "Q046",
      "Q047",
      "Q048",
      "Q049",
      "Q050"
    ],
    "all_prompts_match_baseline": true,
    "recorded_model_calls": 98,
    "calls_with_thinking_output": 0,
    "length_limited_calls": 2,
    "http_error_calls": 0,
    "evaluation_wall_seconds": 181.388,
    "per_task_seconds": {
      "median": 11.4744,
      "max": 115.5813
    },
    "deepseek_baseline": {
      "first_passed": 47,
      "after_static_repair_passed": 47,
      "questions": 50
    },
    "scope": "同一冻结50题/参考/家庭/提示/原271场景；本机RTX5060 Vulkan五槽并发，非手机或Jetson。没有行为反馈修正。"
  },
  "new100": {
    "deepseek_easy100_20261129": {
      "time": "2026-11-29 01:37",
      "dataset": "easy100",
      "model": "deepseek-flash",
      "thinking": false,
      "workers": 5,
      "questions": 100,
      "first_passed": 91,
      "passed": 100,
      "accuracy": 1.0,
      "max_http_concurrency": 5,
      "formal_calls": 109,
      "calls_with_reasoning": 0,
      "length_limited_calls": 0,
      "http_errors": 0,
      "usage": {
        "prompt_tokens": 151401,
        "completion_tokens": 17460,
        "total_tokens": 168861,
        "prompt_cache_hit_tokens": 37248,
        "prompt_cache_miss_tokens": 114153
      },
      "wall_seconds": 56.366,
      "task_seconds_median": 2.56285,
      "task_seconds_max": 5.3897,
      "failed_ids": [],
      "per_family": {
        "interval_weather": {
          "total": 10,
          "passed": 10
        },
        "mode_branch": {
          "total": 10,
          "passed": 10
        },
        "mode_group": {
          "total": 10,
          "passed": 10
        },
        "numeric_above": {
          "total": 10,
          "passed": 10
        },
        "numeric_below": {
          "total": 10,
          "passed": 10
        },
        "state_action": {
          "total": 10,
          "passed": 10
        },
        "state_gate": {
          "total": 10,
          "passed": 10
        },
        "time_mean": {
          "total": 10,
          "passed": 10
        },
        "time_pair": {
          "total": 10,
          "passed": 10
        },
        "time_single": {
          "total": 10,
          "passed": 10
        }
      },
      "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
    },
    "qwen06b_easy100_nothink_20261129": {
      "time": "2026-11-29 01:41",
      "dataset": "easy100",
      "model": "qwen3-0.6b-q4_0-local",
      "thinking": false,
      "workers": 5,
      "questions": 100,
      "first_passed": 14,
      "passed": 14,
      "accuracy": 0.14,
      "max_http_concurrency": 5,
      "formal_calls": 246,
      "calls_with_reasoning": 0,
      "length_limited_calls": 0,
      "http_errors": 0,
      "usage": {
        "completion_tokens": 42136,
        "prompt_tokens": 355331,
        "total_tokens": 397467
      },
      "wall_seconds": 187.399,
      "task_seconds_median": 9.4849,
      "task_seconds_max": 19.9128,
      "failed_ids": [
        "Q001",
        "Q003",
        "Q005",
        "Q006",
        "Q007",
        "Q009",
        "Q010",
        "Q011",
        "Q013",
        "Q014",
        "Q016",
        "Q017",
        "Q019",
        "Q021",
        "Q022",
        "Q023",
        "Q024",
        "Q026",
        "Q027",
        "Q028",
        "Q029",
        "Q030",
        "Q031",
        "Q032",
        "Q033",
        "Q034",
        "Q035",
        "Q036",
        "Q037",
        "Q038",
        "Q040",
        "Q042",
        "Q043",
        "Q044",
        "Q045",
        "Q048",
        "Q049",
        "Q050",
        "Q051",
        "Q052",
        "Q053",
        "Q054",
        "Q055",
        "Q056",
        "Q057",
        "Q058",
        "Q059",
        "Q060",
        "Q061",
        "Q062",
        "Q063",
        "Q064",
        "Q065",
        "Q066",
        "Q067",
        "Q068",
        "Q069",
        "Q070",
        "Q071",
        "Q072",
        "Q074",
        "Q075",
        "Q076",
        "Q077",
        "Q079",
        "Q080",
        "Q081",
        "Q082",
        "Q083",
        "Q084",
        "Q085",
        "Q086",
        "Q087",
        "Q088",
        "Q089",
        "Q090",
        "Q091",
        "Q092",
        "Q093",
        "Q094",
        "Q095",
        "Q096",
        "Q097",
        "Q098",
        "Q099",
        "Q100"
      ],
      "per_family": {
        "interval_weather": {
          "total": 10,
          "passed": 0
        },
        "mode_branch": {
          "total": 10,
          "passed": 2
        },
        "mode_group": {
          "total": 10,
          "passed": 0
        },
        "numeric_above": {
          "total": 10,
          "passed": 3
        },
        "numeric_below": {
          "total": 10,
          "passed": 4
        },
        "state_action": {
          "total": 10,
          "passed": 1
        },
        "state_gate": {
          "total": 10,
          "passed": 1
        },
        "time_mean": {
          "total": 10,
          "passed": 0
        },
        "time_pair": {
          "total": 10,
          "passed": 0
        },
        "time_single": {
          "total": 10,
          "passed": 3
        }
      },
      "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
    },
    "qwen06b_easy100_think_20261129": {
      "time": "2026-11-29 01:49",
      "dataset": "easy100",
      "model": "qwen3-0.6b-q4_0-local",
      "thinking": true,
      "workers": 5,
      "questions": 100,
      "first_passed": 27,
      "passed": 40,
      "accuracy": 0.4,
      "max_http_concurrency": 5,
      "formal_calls": 216,
      "calls_with_reasoning": 216,
      "length_limited_calls": 0,
      "http_errors": 0,
      "usage": {
        "completion_tokens": 142188,
        "prompt_tokens": 311846,
        "total_tokens": 454034
      },
      "wall_seconds": 460.721,
      "task_seconds_median": 24.106,
      "task_seconds_max": 72.2072,
      "failed_ids": [
        "Q002",
        "Q003",
        "Q004",
        "Q005",
        "Q006",
        "Q007",
        "Q008",
        "Q009",
        "Q010",
        "Q011",
        "Q013",
        "Q021",
        "Q022",
        "Q023",
        "Q024",
        "Q027",
        "Q028",
        "Q029",
        "Q031",
        "Q032",
        "Q033",
        "Q034",
        "Q035",
        "Q036",
        "Q037",
        "Q039",
        "Q040",
        "Q043",
        "Q045",
        "Q046",
        "Q047",
        "Q048",
        "Q050",
        "Q055",
        "Q056",
        "Q057",
        "Q060",
        "Q061",
        "Q062",
        "Q063",
        "Q064",
        "Q065",
        "Q066",
        "Q067",
        "Q068",
        "Q069",
        "Q070",
        "Q072",
        "Q073",
        "Q074",
        "Q078",
        "Q079",
        "Q081",
        "Q084",
        "Q087",
        "Q092",
        "Q095",
        "Q096",
        "Q097",
        "Q099"
      ],
      "per_family": {
        "interval_weather": {
          "total": 10,
          "passed": 7
        },
        "mode_branch": {
          "total": 10,
          "passed": 5
        },
        "mode_group": {
          "total": 10,
          "passed": 0
        },
        "numeric_above": {
          "total": 10,
          "passed": 1
        },
        "numeric_below": {
          "total": 10,
          "passed": 8
        },
        "state_action": {
          "total": 10,
          "passed": 3
        },
        "state_gate": {
          "total": 10,
          "passed": 1
        },
        "time_mean": {
          "total": 10,
          "passed": 5
        },
        "time_pair": {
          "total": 10,
          "passed": 6
        },
        "time_single": {
          "total": 10,
          "passed": 4
        }
      },
      "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
    }
  },
  "failure_stages": {
    "deepseek_easy100_20261129": {
      "static_failed": 0,
      "runtime_error": 0,
      "behavior_mismatch": 0,
      "passed": 100
    },
    "qwen06b_easy100_nothink_20261129": {
      "static_failed": 71,
      "runtime_error": 1,
      "behavior_mismatch": 14,
      "passed": 14
    },
    "qwen06b_easy100_think_20261129": {
      "static_failed": 48,
      "runtime_error": 2,
      "behavior_mismatch": 10,
      "passed": 40
    },
    "qwen06b_50_think_20261129": {
      "static_failed": 24,
      "runtime_error": 3,
      "behavior_mismatch": 12,
      "passed": 11
    }
  },
  "verification": {
    "deepseek_easy100_20261129": {
      "answers": 100,
      "first_http_prompts_match": true,
      "replayed_rules": 100,
      "replays_match_saved_results": true,
      "actual_nonempty_reasoning_calls": 0,
      "reported_models": [
        "deepseek-flash"
      ],
      "all_formal_http_statuses_200": true,
      "all_local_requests_fit_context": true
    },
    "qwen06b_easy100_nothink_20261129": {
      "answers": 100,
      "first_http_prompts_match": true,
      "replayed_rules": 29,
      "replays_match_saved_results": true,
      "actual_nonempty_reasoning_calls": 0,
      "reported_models": [
        "qwen3-0.6b-q4_0-local"
      ],
      "all_formal_http_statuses_200": true,
      "all_local_requests_fit_context": true
    },
    "qwen06b_easy100_think_20261129": {
      "answers": 100,
      "first_http_prompts_match": true,
      "replayed_rules": 52,
      "replays_match_saved_results": true,
      "actual_nonempty_reasoning_calls": 216,
      "reported_models": [
        "qwen3-0.6b-q4_0-local"
      ],
      "all_formal_http_statuses_200": true,
      "all_local_requests_fit_context": true
    },
    "qwen06b_50_think_20261129": {
      "answers": 50,
      "first_http_prompts_match": true,
      "replayed_rules": 26,
      "replays_match_saved_results": true,
      "actual_nonempty_reasoning_calls": 107,
      "reported_models": [
        "qwen3-0.6b-q4_0-local"
      ],
      "all_formal_http_statuses_200": true,
      "all_local_requests_fit_context": true
    }
  },
  "dataset": {
    "time": "2026-11-29 01:36",
    "version": "easy_moderate_v2",
    "references": 50,
    "questions": 100,
    "scenarios": 420,
    "families": {
      "numeric_above": "上穿阈值与状态门控",
      "numeric_below": "下穿阈值与状态门控",
      "state_action": "单个状态事件控制",
      "state_gate": "状态事件加一个条件",
      "time_single": "定时单设备控制",
      "time_pair": "定时两个设备控制",
      "mode_group": "模式切换控制一个分组",
      "mode_branch": "模式切换加读数分支",
      "interval_weather": "定期检查天气控制",
      "time_mean": "定时计算两个读数平均值"
    },
    "question_semantic_reviews": 100,
    "reference_execution_checks": 50,
    "construction_model": "deepseek-flash",
    "difficulty": "每题一个触发器、最多一个附加条件或一次两数平均、最多两个受控设备；无持续计时/冷却/事件配对/优先级",
    "hashes": {
      "reference_library.json": "6519ab08f641b71152560721bb85b30624c3fb5d16fac6706434c5e123e2ff59",
      "questions.json": "90ede31642dace1fb231a5c0602afcbd7faedfc5f76af768c81d6227a828ff94",
      "worlds.json": "b95094570d6b7fb1de3e42ab7e5710e79d953a7f20f8bca79f3c31c77b65e3b6",
      "prompts.json": "0658eb8bb6ca2637b105a1f7beba79c2f13a518b68a1e7daa3b15d63ea7c29b5",
      "retrievals.json": "b939a3e225d1c6f66015827664f81809416dcf3b3db3bb5ea1fd81b013345984"
    },
    "code_hashes": {
      "benchmark_easy100.py": "4badea99c1f183d04c0577953caa24fe1ba7e91cec01bd2a0c7aa5308ef94508",
      "runtime.py": "dddfc28464cc6f95dca8161bcaac56aecf8dddefa9b7bd4984467a15b0b963f1",
      "core.py": "a188cbf02a16e2786d4612982effca2f129d83dd431c3981816652be6f578175"
    },
    "scope": "同一DeepSeek合成并审阅，非独立真实用户数据；保留RAG固定宿主流程，模拟后端执行，不部署HA。"
  },
  "reference_replays_passed": 50,
  "question_reviews_approved": 100,
  "construction": {
    "api_calls": 265,
    "reference_generation_calls": 65,
    "question_generation_calls": 100,
    "review_calls": 100,
    "usage": {
      "prompt_tokens": 119305,
      "completion_tokens": 26427,
      "total_tokens": 145732,
      "prompt_cache_hit_tokens": 28160,
      "prompt_cache_miss_tokens": 91145
    },
    "formal_deepseek_evaluation_calls": 109,
    "total_deepseek_calls_this_task": 374
  },
  "paired_json_markdown_files": 1477,
  "missing_companions": [],
  "frozen_data_and_scoring_code_unchanged": true,
  "all_local_servers_stopped": true,
  "final_program_hashes": {
    "experiment_suite.py": "a51ef56590ed5063f8b7db42463352d0171e630f3bb46e3db9e5b9a0333f0b0f",
    "build_easy100.py": "5bec2ff894ab4790fd1435e5eb0850db85bbad4717510a416467be65eb5d1ce9",
    "benchmark_easy100.py": "4badea99c1f183d04c0577953caa24fe1ba7e91cec01bd2a0c7aa5308ef94508"
  }
}
```
