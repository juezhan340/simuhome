最后修改：2026-11-30 17:53（Asia/Shanghai）

# completed：数据说明


训练结束证据；成功仅表示三阶段训练完成，不等同于测试通过。

[完整JSON](completed.json)

```json
{
  "started": "2026-11-30 17:06",
  "base": "D:/D_program/models/Qwen3-0.6B",
  "base_sha256": "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b",
  "data_hashes": {
    "deduplication.json": "c90419b132c1beee7cd27a2172f3241af5e110043717fc4e3fd4d03abf21cb8e",
    "manifest.json": "72f6e5b7e10ad06baebdcfdf36a31cd8c71e24eb6e90f7bf42faaa7a85e33af8",
    "mapping.json": "2ebe0e437538898035fd45496a36f54b03665a42f319a1f05eb7606b56c2bc2f",
    "qa.json": "14f589dcb8bfefc87b98a8ae3d9025f47808757d650adee0149db131ac88ba4b",
    "specs.json": "99070284e477f002d6651e6018deef6e0e5738933d028dad496543f6607c9b4b",
    "task_train.json": "72af7ac64b8c59cb63588275184b562def993137faa945e333a22fb32c857662",
    "teacher_materials.json": "88ae5fe1ca57106bfdfa0ecd33e2365b34b6f4562a1c906f612d8d2a4c11573e",
    "test.json": "2e4a241fdf4d1ed197dd77453909d8ba7b4af6018c6b9f702320f265dcb22bac",
    "train.json": "c24fd011bece77f14a5354d11b64d15c70565701e780744a2dd45a6ac911fe0f",
    "validation.json": "b3af83ef3373ebb2025a71a9e9c9a0ebcf363916d541c9f94ccf5528c2abfa47"
  },
  "code_hashes": {
    "build_data.py": "eae39596f0cb8db0024b7d185d63bb8a7503ad3465ecc01f02b3e709617764ef",
    "common.py": "eee96f2f2d07d07ec0e9137695af474f3233142c905d3b0f4afe67593812606f",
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
    "batch_size": 2,
    "gradient_accumulation": 8,
    "learning_rates": [
      0.001,
      0.0005,
      0.0003
    ],
    "max_length": 896,
    "seed": 1130
  },
  "smoke_only": true,
  "stages": [
    {
      "stage": "mapping",
      "rows": 4,
      "epochs": 1,
      "updates": 1,
      "initial_loss": 4.324864625930786,
      "final_loss": 4.324864625930786,
      "embedding_sha256": "8d0e51a9679330f64271bfe586baa32d662579a57432e7554df0ae43846be7d8"
    },
    {
      "stage": "qa",
      "rows": 4,
      "epochs": 1,
      "updates": 1,
      "initial_loss": 1.9353309273719788,
      "final_loss": 1.9353309273719788,
      "embedding_sha256": "0976c24f67efec8d130db52ad3334de9d02cd54ffc4755491be394b837c3f7f9"
    },
    {
      "stage": "task_train",
      "rows": 4,
      "epochs": 1,
      "updates": 1,
      "initial_loss": 0.32730185240507126,
      "final_loss": 0.32730185240507126,
      "embedding_sha256": "588e1c391aba9f207b176ed007e62074fb93b4667e68ea1c3bc6f001b2856db8"
    }
  ],
  "finished": "2026-11-30 17:07",
  "seconds": 16.82,
  "final_embedding_sha256": "588e1c391aba9f207b176ed007e62074fb93b4667e68ea1c3bc6f001b2856db8",
  "embeddings_changed": true,
  "peak_memory_mib": 2390.7
}
```
