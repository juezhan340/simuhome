最后修改：2026-12-09 22:56（Asia/Shanghai）

# manifest

正式冻结数据、规范化、模型输入及训练配置。预检后只调整执行批量；训练、验证、测试题未改变。

```json
{
  "seed": 1209,
  "system": "You are a home assistant. Convert the request into one JSON object with exactly service, device, assistant. service is the Home Assistant service and device is its entity ID. assistant is one short, natural English acknowledgement describing the same action. Do not repeat any information. No explanations, status reports, markdown, or emoji.",
  "source_hash": "d12a94680874bc1dc4f9513f505b9e3947311f90f0cee9700cc3275fe909444e",
  "counts": {
    "train": 1536,
    "validation": 96,
    "synthetic": 128,
    "noisy": 32,
    "paraphrase": 29
  },
  "services": [
    "cover.close_cover",
    "cover.open_cover",
    "fan.turn_off",
    "fan.turn_on",
    "light.turn_off",
    "light.turn_on",
    "lock.lock",
    "lock.unlock",
    "switch.turn_off",
    "switch.turn_on",
    "vacuum.start",
    "vacuum.stop"
  ],
  "devices_train": 575,
  "test_known_device_count": 112,
  "aliases": {
    "cover.open": "cover.open_cover",
    "cover.close": "cover.close_cover"
  },
  "splits": "重新拆分去重后的原始train+test，不等同于论文划分",
  "training": {
    "epochs": 2,
    "batch_size": 8,
    "gradient_accumulation": 2,
    "learning_rate": 0.0002,
    "lora_r": 16,
    "lora_alpha": 32,
    "max_length": 320,
    "gradient_checkpointing": false
  },
  "data_hashes": {
    "train": "53042c83d0a68b9737a072110189d4b97b0ec2d227271c08d4b8301093e23b6b",
    "validation": "c9c5559aea4b21ca39a200f724d03afe9e4f415949296aadede99fcfb4e7df0b",
    "test": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4"
  },
  "preflight_adjustment": "8条smoke显存1555.9MiB；正式训练前批量4→8、累积4→2、关闭重计算，未查看测试结果"
}
```
