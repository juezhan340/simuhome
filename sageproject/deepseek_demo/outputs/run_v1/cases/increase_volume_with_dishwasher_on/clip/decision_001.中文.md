最后修改：2026-12-04 15:32（Asia/Shanghai）

# decision_001：中文说明

原版CLIP图片消歧的实际输入与输出，使用作者提供的6张照片，不把图片替换为设备名称描述。

```json
{
  "input": "{\"devices\": [\"415228e4-456c-44b1-8602-70f98c67fba8\", \"8e20883f-c444-4edf-86bf-64e74c1d70e2\"], \"disambiguation_information\": \"located by the credenza\"}",
  "selected_device": "8e20883f-c444-4edf-86bf-64e74c1d70e2",
  "candidate_count": 2,
  "nontrivial_visual_match": true,
  "model": "ViT-B-32/laion2b_s34b_b79k",
  "device": "cpu"
}
```
