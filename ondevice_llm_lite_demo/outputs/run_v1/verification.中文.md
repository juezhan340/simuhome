最后修改：2026-12-10 16:51（Asia/Shanghai）

# verification

本次核对中断后保存状态：主文3张图，首张为独立生图PNG，原0.2图已移除，本地链接均有效；实验结果不变。

```json
{
  "scores": {
    "base_f16": {
      "n": 189,
      "correct": 0,
      "cache_hits": 0,
      "generation_limit_stops": 0
    },
    "sft_f16": {
      "n": 189,
      "correct": 149,
      "cache_hits": 0,
      "generation_limit_stops": 0
    },
    "sft_q8": {
      "n": 189,
      "correct": 149,
      "cache_hits": 0,
      "generation_limit_stops": 0
    },
    "sft_q4": {
      "n": 189,
      "correct": 120,
      "cache_hits": 0,
      "generation_limit_stops": 0
    }
  },
  "document_local_links": 17,
  "svg_images": 2,
  "broken_links": [],
  "missing_json_notes": [],
  "data_hashes_unchanged": true,
  "code_hashes": {
    "analyze_results.py": "e8973ab65dabe9fe73c122c2f9a8f6c576b403657db5040964aa7981a02cf784",
    "audit_responses.py": "11699a1150aa6b374cbd0a81908afbf6bb58c02098fba92cfe4e9679603678b8",
    "build_data.py": "2416f44db6c07e3a37ed104d0735c452f437d913015c5b857c39835b441b2467",
    "build_report.py": "d302d56c75f6b248a2b4b2b77f93252cacb2d199787202832c85462ae62ffbe1",
    "common.py": "4467d5ed362d386304995f452c669aea7cf804e33b0467100622ba289cf557c4",
    "demo.py": "7fc9d2eac1148968dc93f0b99c8096bae04ae0b1892ca5252a74ffd969ea9512",
    "download_data.py": "55d8c374be8b45eb414e1a807df663f445984fa460f88985df77f7ada1e13173",
    "evaluate_cpu.py": "ee2aad01e8ebbc4cee529e19369c3f91b2b177f214ccd17c390fa67d2d0251ac",
    "export_models.py": "b384ea4195aebe32cc8488d569b6c4fe1ff7834eb7a510dbf389b814dcc73132",
    "render_figures.py": "237ea51ce20e0d25d660e82cceb12cc7ed0e561e2898bbc47fe483e179dcdaf2",
    "test_core.py": "528bb06af57db552b8f8ee5ee76a3c6bf4d33542fdcf24359d5ee419befd6cab",
    "train.py": "8d896b55d8b2c0572ea39d6e33f44ea48b8ffd7f5e3b0859e36f058dd43efff6"
  },
  "document_sha256": "42b28041e933134be598df720fb045e621e17133ed52fef7a2d22031b4bb849b",
  "svg_previews_visually_checked": true,
  "document_revision": "0.1直接嵌入原文独立生图PNG，移除原0.2细化图及图解，生成脚本同步",
  "generated_figure": {
    "filename": "10_OnDevice_原文独立生图_v1_20261209_234310.png",
    "prompt_file": "10_OnDevice_从论文重新组织的生图提示词_v2_20261209_234100.md",
    "reference_images": 0,
    "native_pixels": [
      1752,
      897
    ],
    "interpolated": false
  },
  "embedded_png_images": 1
}
```
