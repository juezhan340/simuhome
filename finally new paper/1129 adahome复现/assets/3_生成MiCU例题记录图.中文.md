最后修改：2026-12-07 18:06（Asia/Shanghai）

# 3 MiCU例题记录图生成说明

对应代码为同目录的`3_生成MiCU例题记录图.py`。程序从`micu_token_demo/data/test.json`读取正式测试题`test_light_max_00_1`，从`specs.json`读取该题两台设备所登记的规格。所有设备ID、当前值、规格范围、token及标准答案均取自冻结数据。

图中两张设备卡片串起“具体设备ID→内部规格编号→规格能力→特殊token”；绿色区域说明哪些材料进入模型请求，黄色区域展示仅由外围程序保存的出题标签与评分依据。完整中文规格说明压缩为动作、类型、范围及电源约束，防止重复长文本淹没关系。

运行后生成带版本时间的新SVG、同名`_preview.png`及同名`.中文.md`，不覆盖旧图，不触发模型、训练或重新评测。正文不由此脚本自动修改，确认PNG预览后再更新Markdown引用。图的最小字号为30px，生成时检查文字宽度和SVG结构；视觉布局还需打开PNG检查。

```powershell
python -X utf8 "finally new paper/1129 adahome复现/assets/3_生成MiCU例题记录图.py"
```
