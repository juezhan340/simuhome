最后修改：2026-12-09 22:56（Asia/Shanghai）

# training_complete

固定末轮检查点与合并权重的完整训练证据；训练完成不代表行为评测通过。

```json
{
  "started": "2026-12-09 22:18",
  "base": "D:\\D_program\\models\\Qwen3-0.6B",
  "base_sha256": "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b",
  "training_data_sha256": "53042c83d0a68b9737a072110189d4b97b0ec2d227271c08d4b8301093e23b6b",
  "validation_sha256": "c9c5559aea4b21ca39a200f724d03afe9e4f415949296aadede99fcfb4e7df0b",
  "config": {
    "epochs": 1,
    "batch_size": 4,
    "gradient_accumulation": 4,
    "learning_rate": 0.0002,
    "lora_r": 16,
    "lora_alpha": 32,
    "max_length": 320
  },
  "trainable_parameters": 10092544,
  "total_parameters": 606142464,
  "gpu": "NVIDIA GeForce RTX 5060 Laptop GPU",
  "torch": "2.9.1+cu128",
  "smoke_only": true,
  "code_hashes": {
    "build_data.py": "a21b1371cb7fe5159697ad45b7a2118aa90810d6f43ae027cef4e88daf72bf08",
    "common.py": "4467d5ed362d386304995f452c669aea7cf804e33b0467100622ba289cf557c4",
    "download_data.py": "55d8c374be8b45eb414e1a807df663f445984fa460f88985df77f7ada1e13173",
    "train.py": "63f945b2e549d68815996afea72d375679d96c8105029124e9d6c575ec9c8c0f"
  },
  "gradient_checkpointing": true,
  "max_train_tokens": 128,
  "finished": "2026-12-09 22:18",
  "seconds": 9.16,
  "peak_cuda_mib": 1555.9,
  "epochs": [
    {
      "epoch": 1,
      "train_loss": 3.7187306880950928,
      "validation_loss": 3.2141213417053223
    }
  ],
  "merged_sha256": "1ec90fd88798251f30306bec4337b25fbb3d9851c70d1606cd4992ba39bfeedd"
}
```
