最后修改：2026-12-04 15:14（Asia/Shanghai）

# clip_probe_plan：中文说明

在CLIP运行前固定的六条图片描述与人工核对预期；图片原样来自官方仓库。

```json
{
  "queries": [
    [
      "a lamp on a nightstand",
      "22e11820-64fa-4bed-ad8f-f98ef66de298"
    ],
    [
      "a light by the fireplace",
      "571f0327-6507-4674-b9cf-fe68f7d9522d"
    ],
    [
      "a lamp below a television",
      "363f714d-e4fe-4052-a78c-f8c97542e709"
    ],
    [
      "a light above a dining table",
      "c4b4a179-6f75-48ed-a6b3-95080be6afc6"
    ],
    [
      "a television by a plant",
      "415228e4-456c-44b1-8602-70f98c67fba8"
    ],
    [
      "a television above a wooden credenza",
      "8e20883f-c444-4edf-86bf-64e74c1d70e2"
    ]
  ],
  "candidate_rule": "前4条只在4张灯图中选择，后2条只在2张电视图中选择，遵守原工具一次一种设备类型的约束",
  "images": {
    "22e11820-64fa-4bed-ad8f-f98ef66de298.jpg": "44e26eedf4d290a6b5c4847ccd57f003aaa4c2f31667dbe6dd91550fb849ef22",
    "363f714d-e4fe-4052-a78c-f8c97542e709.jpg": "456b4a01115a5ef5bb2c322825bc0db63a802ea41313d306e07b54f045d006b6",
    "415228e4-456c-44b1-8602-70f98c67fba8.jpg": "9000e3aed8fef7ee41a7b64067b1d15460b15e55edd3046ba3b0ba5444220ad5",
    "571f0327-6507-4674-b9cf-fe68f7d9522d.jpg": "f5d0cd58aa30239c309184584adaf4ee62f5a8169e2de76976a2a1a455a2812c",
    "8e20883f-c444-4edf-86bf-64e74c1d70e2.jpg": "fccba50121d6af3ee4720d2eb4a0edff79d6aaaf90dc227fa7ce945d12e535aa",
    "c4b4a179-6f75-48ed-a6b3-95080be6afc6.jpg": "e679fbb3b8c6298da0918fb1b3450d1c0ba62a841732195363caf32acd4af138"
  }
}
```
