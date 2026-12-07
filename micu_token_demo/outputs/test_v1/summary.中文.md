最后修改：2026-11-30 17:53（Asia/Shanghai）

# summary：数据说明


冻结测试的最终汇总。所有主指标来自程序独立标准答案；移除和交换token组用于诊断模型对规格的依赖。

[完整JSON](summary.json)

```json
{
  "configuration": {
    "split": "test",
    "case_count": 128,
    "groups": [
      "base_full",
      "base_compressed",
      "trained_full",
      "trained_compressed",
      "trained_masked",
      "trained_swapped"
    ],
    "checkpoint": "D:\\D_coderesource\\simuhome\\micu_token_demo\\outputs\\run_v1\\task_train",
    "checkpoint_sha256": "d094ba9f1da44f6c607c94805efd9e15c31ef4a00511f56b0f32c5fd158a7e32",
    "data_hashes": {
      "deduplication.json": "c90419b132c1beee7cd27a2172f3241af5e110043717fc4e3fd4d03abf21cb8e",
      "manifest.json": "0dfa1921e24fb7379af1cc5b230e55bb8d152495ce75d7211d0930836d53cfd3",
      "mapping.json": "879cebef66532b462d6bcbb66fecd8789da78645d2d71a26466bdbd2d8a30073",
      "qa.json": "14f589dcb8bfefc87b98a8ae3d9025f47808757d650adee0149db131ac88ba4b",
      "specs.json": "c8f4f845ca315dad287264c34b8e5476ead67103ec85712dbc0fae9988c45378",
      "task_train.json": "1ec53d530ca5628ff7edd60bd78c95b3aa3d7e83e0deeaae49641a0f9648ba98",
      "teacher_materials.json": "961f2f852661bfd1118a7a2cb241e38d956e3d7220cda9c8e081706c461c6cf4",
      "test.json": "2e4a241fdf4d1ed197dd77453909d8ba7b4af6018c6b9f702320f265dcb22bac",
      "train.json": "c24fd011bece77f14a5354d11b64d15c70565701e780744a2dd45a6ac911fe0f",
      "validation.json": "b3af83ef3373ebb2025a71a9e9c9a0ebcf363916d541c9f94ccf5528c2abfa47"
    },
    "seed": 1130,
    "batch_size": 8,
    "do_sample": false,
    "max_new_tokens": 64,
    "started": "2026-11-30 17:41",
    "code_hashes": {
      "build_data.py": "01015afe5c7f24d48a1840919d1cf61144cf644953c2841f624b6e57362e66ef",
      "common.py": "156110a0ad279894cbc6b43f3375d9c36471a66c26d6a1e65ec3c4a2d874f793",
      "demo.py": "dc9fa45a0fdecc4397dd7f537240c0fa64ea07a88ba41c912a4cdcb564ef77f7",
      "evaluate.py": "676cfd0540adff5282748ff861ba5834241face37b60e7c7ce03f39422babd76",
      "test_core.py": "58ba5c2b4fc93678107501317d49d7575563a2d6942b545a9acc49f9828d8cef",
      "train.py": "346bfe18b723c311acbbcef978efc97fba5c7eba7d5946fd7678bd2b0fe2d0de"
    }
  },
  "groups": {
    "base_full": {
      "passed": 48,
      "total": 128,
      "accuracy": 0.375,
      "mean_input_tokens": 398.3359375,
      "mean_output_tokens": 21.1796875,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 11,
          "total": 32
        },
        "fan": {
          "passed": 17,
          "total": 32
        },
        "humidifier": {
          "passed": 11,
          "total": 32
        },
        "light": {
          "passed": 9,
          "total": 32
        }
      }
    },
    "base_compressed": {
      "passed": 2,
      "total": 128,
      "accuracy": 0.015625,
      "mean_input_tokens": 175.0859375,
      "mean_output_tokens": 24.078125,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 0,
          "total": 32
        },
        "fan": {
          "passed": 1,
          "total": 32
        },
        "humidifier": {
          "passed": 0,
          "total": 32
        },
        "light": {
          "passed": 1,
          "total": 32
        }
      }
    },
    "trained_full": {
      "passed": 128,
      "total": 128,
      "accuracy": 1.0,
      "mean_input_tokens": 398.3359375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 32,
          "total": 32
        },
        "fan": {
          "passed": 32,
          "total": 32
        },
        "humidifier": {
          "passed": 32,
          "total": 32
        },
        "light": {
          "passed": 32,
          "total": 32
        }
      }
    },
    "trained_compressed": {
      "passed": 128,
      "total": 128,
      "accuracy": 1.0,
      "mean_input_tokens": 175.0859375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 32,
          "total": 32
        },
        "fan": {
          "passed": 32,
          "total": 32
        },
        "humidifier": {
          "passed": 32,
          "total": 32
        },
        "light": {
          "passed": 32,
          "total": 32
        }
      }
    },
    "trained_masked": {
      "passed": 94,
      "total": 128,
      "accuracy": 0.734375,
      "mean_input_tokens": 185.0859375,
      "mean_output_tokens": 18.453125,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 20,
          "total": 32
        },
        "fan": {
          "passed": 26,
          "total": 32
        },
        "humidifier": {
          "passed": 24,
          "total": 32
        },
        "light": {
          "passed": 24,
          "total": 32
        }
      }
    },
    "trained_swapped": {
      "passed": 56,
      "total": 128,
      "accuracy": 0.4375,
      "mean_input_tokens": 175.0859375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 8,
          "total": 32
        },
        "fan": {
          "passed": 16,
          "total": 32
        },
        "humidifier": {
          "passed": 16,
          "total": 32
        },
        "light": {
          "passed": 16,
          "total": 32
        }
      },
      "counterfactual_passed": 128,
      "changed_answer_count": 72,
      "changed_answer_followed": 72
    }
  },
  "knowledge_probe_passed": 8,
  "knowledge_probe_total": 8,
  "finished": "2026-11-30 17:50"
}
```
