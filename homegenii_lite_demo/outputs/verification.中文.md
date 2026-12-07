# 轻量复现验证总览

最后修改：2026-11-27 21:53（Asia/Shanghai）

同名JSON保存本次轻量复现验证总览。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "checked_at": "2026-11-27 21:53",
  "pytest": {
    "passed": 26,
    "source": "python -m pytest homegenii_lite_demo/tests/test_demo.py -q，最后一次控制台输出26 passed in 5.08s"
  },
  "fixture": {
    "passed": 8,
    "total": 8,
    "scope": "确定性规则回放，不是LLM"
  },
  "llm": {
    "passed": 7,
    "total": 8,
    "runs": [
      {
        "case": "air",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 1.8242,
        "compression": {
          "raw_chars": 890,
          "compact_chars": 502,
          "saved_ratio": 0.436,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 837,
          "completion_tokens": 150,
          "total_tokens": 987,
          "prompt_tokens_details": {
            "cached_tokens": 0
          },
          "prompt_cache_hit_tokens": 0,
          "prompt_cache_miss_tokens": 837
        }
      },
      {
        "case": "night",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 1.4141,
        "compression": {
          "raw_chars": 1062,
          "compact_chars": 637,
          "saved_ratio": 0.4002,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 1066,
          "completion_tokens": 153,
          "total_tokens": 1219,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 810
        }
      },
      {
        "case": "average",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 1.6157,
        "compression": {
          "raw_chars": 1028,
          "compact_chars": 601,
          "saved_ratio": 0.4154,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 849,
          "completion_tokens": 192,
          "total_tokens": 1041,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 593
        }
      },
      {
        "case": "sequence",
        "status": "pending_review",
        "behavior_passed": false,
        "attempts": 1,
        "seconds": 3.0876,
        "compression": {
          "raw_chars": 773,
          "compact_chars": 395,
          "saved_ratio": 0.489,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 838,
          "completion_tokens": 136,
          "total_tokens": 974,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 582
        }
      },
      {
        "case": "duration",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 2.041,
        "compression": {
          "raw_chars": 945,
          "compact_chars": 530,
          "saved_ratio": 0.4392,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 814,
          "completion_tokens": 123,
          "total_tokens": 937,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 558
        }
      },
      {
        "case": "weather",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 3.7209,
        "compression": {
          "raw_chars": 1139,
          "compact_chars": 718,
          "saved_ratio": 0.3696,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 1118,
          "completion_tokens": 140,
          "total_tokens": 1258,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 862
        }
      },
      {
        "case": "away",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 3.9465,
        "compression": {
          "raw_chars": 1044,
          "compact_chars": 627,
          "saved_ratio": 0.3994,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 1091,
          "completion_tokens": 129,
          "total_tokens": 1220,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 835
        }
      },
      {
        "case": "poll",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 1,
        "seconds": 1.6617,
        "compression": {
          "raw_chars": 890,
          "compact_chars": 502,
          "saved_ratio": 0.436,
          "metric": "字符数，非真实token数",
          "ast_equivalence": true
        },
        "model": "deepseek-flash",
        "usage": {
          "prompt_tokens": 876,
          "completion_tokens": 139,
          "total_tokens": 1015,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 620
        }
      }
    ]
  },
  "repair": {
    "provider": "llm",
    "model": "deepseek-flash",
    "passed": 1,
    "total": 1,
    "runs": [
      {
        "case": "air",
        "status": "approved_demo_rule",
        "behavior_passed": true,
        "attempts": 2,
        "seconds": 9.1734
      }
    ],
    "ha_verification": {
      "scope": "本地脚本触发后，将生成动作经HA/MQTT施加到现有SimuHome；未部署持久化HA规则",
      "before": {
        "ha": "on",
        "simuhome": true
      },
      "baseline": {
        "ha": "off",
        "simuhome": false
      },
      "after_generated_action": {
        "ha": "on",
        "simuhome": true
      },
      "passed": true,
      "restored": {
        "ha": "on",
        "simuhome": true
      }
    }
  },
  "ui": {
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
  },
  "python": "3.13.5",
  "dependencies": {
    "numpy": "2.1.3",
    "scikit-learn": "1.6.1",
    "requests": "2.32.5",
    "pytest": "8.3.4"
  }
}
```
