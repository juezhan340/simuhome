最后修改：2026-12-04 17:25（Asia/Shanghai）

# draw_report.py：CIDER复现说明配图

输入为已经实现的离线规则构建、在线检索、候选检查与独立评分关系。输出1129目录assets下带时间版本的SVG与同名_preview.png，统一36大字号和输入、单模块、输出结构。①—⑨与第5文档正文逐一对应；37为冻结用户偏好，不是DeepSeek给测试题生成的答案。

本脚本使用已安装CairoSVG的系统Python运行：`python cider_lite_demo/draw_report.py`。每次生成新文件名，必须查看PNG并同步正文引用与最后修改时间。它不修改任何题目、提示、模型或运行输出。
