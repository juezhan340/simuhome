最后修改：2026-12-04 15:08（Asia/Shanghai）

# decision_006：中文说明

原版CLIP图片消歧的实际输入与输出，使用作者提供的6张照片，不把图片替换为设备名称描述。

```json
{
  "input": "{\"devices\": [\"22e11820-64fa-4bed-ad8f-f98ef66de298\", \"571f0327-6507-4674-b9cf-fe68f7d9522d\", \"363f714d-e4fe-4052-a78c-f8c97542e709\", \"c4b4a179-6f75-48ed-a6b3-95080be6afc6\", \"415228e4-456c-44b1-8602-70f98c67fba8\", \"8e20883f-c444-4edf-86bf-64e74c1d70e2\"], \"disambiguation_information\": \"a television above a wooden credenza\"}",
  "selected_device": "363f714d-e4fe-4052-a78c-f8c97542e709",
  "model": "ViT-B-32/laion2b_s34b_b79k",
  "device": "cpu"
}
```
