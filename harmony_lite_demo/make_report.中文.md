最后修改：2026-12-05 23:07（Asia/Shanghai）

# make_report：刷新Harmony架构与实例配图

职责：复用1129文件夹assets内的`5_6_生成架构与实例配图.py`，仅刷新第6份的四张图和正文中的图片引用。人工核验过的章节、原始输出节选、分数与失败记录均保留。

输入：既有run_v4中M01第一、二轮轨迹，以及已经带figure标记的第6份Markdown。读取Controller原始输出和独立评分结果，不调用模型，不重做实验。

输出：新版本SVG、同名_preview.png、配套中文说明、带说明的图片清单，以及更新时间和引用后的第6份文档。四张图依次为论文整体架构、M01记忆与规划、命令修正与执行、独立验收与记忆干预。编号始终为①Handler、②Agent、③Controller、④执行、⑤独立验收。

运行：`python harmony_lite_demo/make_report.py`。固定历史结果仍保存在outputs/run_v4，source_snapshot不变。该入口不再从旧模板重写整篇报告，避免新版结构被覆盖；修改真实实验或统计后，应另行核验并修改正文。
