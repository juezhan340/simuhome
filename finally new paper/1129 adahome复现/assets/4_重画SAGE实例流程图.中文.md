最后修改：2026-12-07 20:31（Asia/Shanghai）

# 4 SAGE实例流程图重画说明

对应代码为同目录`4_重画SAGE实例流程图.py`。输入为`sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light`中的正式记录，以及作者在`SAGE-main/sage/testing/assets/images`提供的四张原照片。使用第3文档的1600px宽版排版函数，字号22～34px，不再强制分成输入、处理、输出三个模块。

初始化图解释本机依赖接在哪里、原测试怎样建立家庭、何时交给主Agent决定工具。CLIP图嵌入四张实际候选原图，完整显示设备ID并高亮真实选中项；没有重新运行图文匹配，也没有编造相似度分数。通知图讲登记、外部开门、后台轮询、再次调用主Agent和模拟设备执行。评分图按四个真实时点说明实际状态与原断言的关系。

每次生成带新版本时间的四张SVG、同名PNG和同名中文说明，同时更新`4_SAGE实例配图清单.json`及中文说明。第一张SAGE源码总架构图保持原样。旧版本不覆盖，生成后打开全部PNG检查字体、照片、箭头和状态顺序，再更新主文档引用及修改时间。

本程序只读取封存数据，不调用DeepSeek或CLIP，不运行条件服务或设备，也不修改结果、评分或原项目源码。代码中的完整ID来自原记录，正文中的模块编号①—⑥保持不变。

```powershell
python -X utf8 "finally new paper/1129 adahome复现/assets/4_重画SAGE实例流程图.py"
```
