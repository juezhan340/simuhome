最后修改：2026-12-04 15:14（Asia/Shanghai）

# models：中文说明

原版CLIP及MiniLM的真实预检，含六条预先冻结的图片消歧结果。CPU实现未替换图片语义。

```json
{
  "time": "2026-12-04 15:14",
  "clip_model": "ViT-B-32/laion2b_s34b_b79k",
  "clip_device": "cpu",
  "clip_passed": 6,
  "clip_total": 6,
  "clip_results": [
    {
      "query": "a lamp on a nightstand",
      "expected": "22e11820-64fa-4bed-ad8f-f98ef66de298",
      "actual": "22e11820-64fa-4bed-ad8f-f98ef66de298",
      "passed": true
    },
    {
      "query": "a light by the fireplace",
      "expected": "571f0327-6507-4674-b9cf-fe68f7d9522d",
      "actual": "571f0327-6507-4674-b9cf-fe68f7d9522d",
      "passed": true
    },
    {
      "query": "a lamp below a television",
      "expected": "363f714d-e4fe-4052-a78c-f8c97542e709",
      "actual": "363f714d-e4fe-4052-a78c-f8c97542e709",
      "passed": true
    },
    {
      "query": "a light above a dining table",
      "expected": "c4b4a179-6f75-48ed-a6b3-95080be6afc6",
      "actual": "c4b4a179-6f75-48ed-a6b3-95080be6afc6",
      "passed": true
    },
    {
      "query": "a television by a plant",
      "expected": "415228e4-456c-44b1-8602-70f98c67fba8",
      "actual": "415228e4-456c-44b1-8602-70f98c67fba8",
      "passed": true
    },
    {
      "query": "a television above a wooden credenza",
      "expected": "8e20883f-c444-4edf-86bf-64e74c1d70e2",
      "actual": "8e20883f-c444-4edf-86bf-64e74c1d70e2",
      "passed": true
    }
  ],
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "embedding_dimensions": 384,
  "seconds": 11.273070299999745,
  "torch": "2.6.0+cpu"
}
```
