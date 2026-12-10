最后修改：2026-12-09 22:56（Asia/Shanghai）

# training_complete

固定末轮检查点与合并权重的完整训练证据；训练完成不代表行为评测通过。

```json
{
  "started": "2026-12-09 22:19",
  "base": "D:\\D_program\\models\\Qwen3-0.6B",
  "base_sha256": "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b",
  "training_data_sha256": "53042c83d0a68b9737a072110189d4b97b0ec2d227271c08d4b8301093e23b6b",
  "validation_sha256": "c9c5559aea4b21ca39a200f724d03afe9e4f415949296aadede99fcfb4e7df0b",
  "config": {
    "epochs": 2,
    "batch_size": 8,
    "gradient_accumulation": 2,
    "learning_rate": 0.0002,
    "lora_r": 16,
    "lora_alpha": 32,
    "max_length": 320,
    "gradient_checkpointing": false
  },
  "trainable_parameters": 10092544,
  "total_parameters": 606142464,
  "gpu": "NVIDIA GeForce RTX 5060 Laptop GPU",
  "torch": "2.9.1+cu128",
  "smoke_only": false,
  "code_hashes": {
    "build_data.py": "2416f44db6c07e3a37ed104d0735c452f437d913015c5b857c39835b441b2467",
    "common.py": "4467d5ed362d386304995f452c669aea7cf804e33b0467100622ba289cf557c4",
    "download_data.py": "55d8c374be8b45eb414e1a807df663f445984fa460f88985df77f7ada1e13173",
    "train.py": "8d896b55d8b2c0572ea39d6e33f44ea48b8ffd7f5e3b0859e36f058dd43efff6"
  },
  "gradient_checkpointing": false,
  "max_train_tokens": 144,
  "finished": "2026-12-09 22:23",
  "seconds": 208.19,
  "peak_cuda_mib": 4943.5,
  "epochs": [
    {
      "epoch": 1,
      "train_loss": 0.7306753856440386,
      "validation_loss": 0.3193491945664088
    },
    {
      "epoch": 2,
      "train_loss": 0.21067080930030593,
      "validation_loss": 0.22546734536687532
    }
  ],
  "merged_sha256": "d549832dfb69fcf75cc2d1f274e3a95a8cd96e001f8fc9494ab9118e032a1ca6"
}
```
