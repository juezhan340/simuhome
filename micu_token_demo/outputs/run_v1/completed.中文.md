最后修改：2026-11-30 17:53（Asia/Shanghai）

# completed：数据说明


训练结束证据；成功仅表示三阶段训练完成，不等同于测试通过。

[完整JSON](completed.json)

```json
{
  "started": "2026-11-30 17:11",
  "base": "D:/D_program/models/Qwen3-0.6B",
  "base_sha256": "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b",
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
  "code_hashes": {
    "build_data.py": "01015afe5c7f24d48a1840919d1cf61144cf644953c2841f624b6e57362e66ef",
    "common.py": "156110a0ad279894cbc6b43f3375d9c36471a66c26d6a1e65ec3c4a2d874f793",
    "evaluate.py": "61fc1be9d24b25769a917283563d97096b5af096057e7e50353e4882760d37a7",
    "test_core.py": "58ba5c2b4fc93678107501317d49d7575563a2d6942b545a9acc49f9828d8cef",
    "train.py": "346bfe18b723c311acbbcef978efc97fba5c7eba7d5946fd7678bd2b0fe2d0de"
  },
  "torch": "2.9.1+cu128",
  "gpu": "NVIDIA GeForce RTX 5060 Laptop GPU",
  "trainable_parameters": 10100736,
  "token_ids": {
    "<spec_token_1>": 151669,
    "<spec_token_7>": 151670,
    "<spec_token_2>": 151671,
    "<spec_token_3>": 151672,
    "<spec_token_4>": 151673,
    "<spec_token_5>": 151674,
    "<spec_token_8>": 151675,
    "<spec_token_6>": 151676
  },
  "initial_embedding_sha256": "f506250e40ea18978a9b3cea9527fc37254058b747d6c06999382479d77c3996",
  "config": {
    "method": "LoRA r16 + 新增token嵌入可训练",
    "epochs": [
      3,
      3,
      2
    ],
    "batch_size": 4,
    "gradient_accumulation": 4,
    "learning_rates": [
      0.001,
      0.0005,
      0.0003
    ],
    "max_length": 896,
    "seed": 1130
  },
  "smoke_only": false,
  "stages": [
    {
      "stage": "mapping",
      "rows": 192,
      "epochs": 3,
      "updates": 36,
      "initial_loss": 4.696083664894104,
      "final_loss": 0.023302013985812664,
      "embedding_sha256": "ff6047f253e5e6d3a2d3c50deb0576ce2b1f1b4e81ea5b2d25c2155e92e6878b"
    },
    {
      "stage": "qa",
      "rows": 512,
      "epochs": 3,
      "updates": 96,
      "initial_loss": 3.0978229641914368,
      "final_loss": 4.982029440725455e-05,
      "embedding_sha256": "297fd87e1bf745612158e26a0bb9e49cdc94f20c052880d6a80517dc41f9f68d"
    },
    {
      "stage": "task_train",
      "rows": 1848,
      "epochs": 2,
      "updates": 232,
      "initial_loss": 0.38298461213707924,
      "final_loss": 1.7095336261263583e-05,
      "embedding_sha256": "03f0b86e9f879586c2609e6d6a17d126c9de7ee1b9eedac432309b97e31d403e"
    }
  ],
  "finished": "2026-11-30 17:38",
  "seconds": 1609.22,
  "final_embedding_sha256": "03f0b86e9f879586c2609e6d6a17d126c9de7ee1b9eedac432309b97e31d403e",
  "embeddings_changed": true,
  "peak_memory_mib": 3204.6
}
```
