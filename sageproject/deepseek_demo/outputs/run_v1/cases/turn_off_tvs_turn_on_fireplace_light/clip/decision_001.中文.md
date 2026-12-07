最后修改：2026-12-04 15:30（Asia/Shanghai）

# decision_001：中文说明

原版CLIP图片消歧的实际输入与输出，使用作者提供的6张照片，不把图片替换为设备名称描述。

```json
{
  "input": "{\"devices\": [\"2214d9f0-4404-4bf6-a0d0-aaee20458d66\", \"22e11820-64fa-4bed-ad8f-f98ef66de298\", \"363f714d-e4fe-4052-a78c-f8c97542e709\", \"571f0327-6507-4674-b9cf-fe68f7d9522d\", \"c4b4a179-6f75-48ed-a6b3-95080be6afc6\"], \"disambiguation_information\": \"fireplace\"}",
  "selected_device": "571f0327-6507-4674-b9cf-fe68f7d9522d",
  "candidate_count": 5,
  "nontrivial_visual_match": true,
  "model": "ViT-B-32/laion2b_s34b_b79k",
  "device": "cpu"
}
```
