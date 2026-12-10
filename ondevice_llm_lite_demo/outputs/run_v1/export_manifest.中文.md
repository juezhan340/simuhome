最后修改：2026-12-09 22:56（Asia/Shanghai）

# export_manifest

同一末轮微调权重的三种CPU部署格式及未微调基座对照，完整转换命令和日志可追溯。

```json
{
  "models": [
    {
      "group": "base_f16",
      "format": "f16",
      "path": "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\base_f16.gguf",
      "command": [
        "D:\\D_program\\venvs\\minimind\\Scripts\\python.exe",
        "D:\\D_program\\llama.cpp\\src-b10991\\llama.cpp-b10991\\convert_hf_to_gguf.py",
        "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\base_canonical",
        "--outfile",
        "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\base_f16.gguf",
        "--outtype",
        "f16"
      ],
      "seconds": 23.45,
      "bytes": 1198182112,
      "sha256": "1a8b20a0f3462eee98f43f06ee0e7506009d47089a0af4312c5742f7d0adc2b6"
    },
    {
      "group": "sft_f16",
      "format": "f16",
      "path": "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\sft_f16.gguf",
      "already_exists": true,
      "bytes": 1198182112,
      "sha256": "ccb1922dfe1156ba53aa1696516ef5f0a52f9793a87922c9522f9d5a1406d867"
    },
    {
      "group": "sft_q8",
      "format": "Q8_0",
      "path": "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\sft_q8.gguf",
      "already_exists": true,
      "bytes": 639446752,
      "sha256": "35f6522d1d7d586c1526b1d639812fdd7f3960401842eeea11401d10b9fde3c8"
    },
    {
      "group": "sft_q4",
      "format": "Q4_0",
      "path": "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\sft_q4.gguf",
      "already_exists": true,
      "bytes": 381565664,
      "sha256": "f3625fabac3510249324d090071669010d9927fd252f550fccb560c8af8a746e"
    }
  ],
  "merged_model_sha256": "d549832dfb69fcf75cc2d1f274e3a95a8cd96e001f8fc9494ab9118e032a1ca6",
  "base_canonical_sha256": "e2c6471fedf92223e6bd28ac296e720f1ab91cecb531bc91c7cfe03b52daff98",
  "note": "llama.cpp GGUF F16/Q8_0/Q4_0；不同于原文bitsandbytes NF8/NF4，不能按数字直接复现其量化结论。"
}
```
