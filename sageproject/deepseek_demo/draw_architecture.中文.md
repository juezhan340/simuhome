最后修改：2026-12-04 16:28（Asia/Shanghai）

# draw_architecture.py：SAGE官方源码核心架构总览

输入为核对官方源码后固定的组件关系：主Agent、用户偏好工具、设备子Agent、条件子Agent、条件注册与后台监控。输出到1129目录assets的新版本总览SVG与同名_preview.png，同时为CLIP、后台监控和独立评分生成新版本细节图，以统一全文模块编号。旧图与实验数据均保留。

总览按请求与资料、SAGE动态调度、回答与环境执行三列排列，展开一层工具职责，使用32～40大字号。图中LLM标签明确表示需要模型推理的模块；实线为调用与返回，虚线为后台条件通知经过宿主再次进入主Agent。API规划器在设备工具内部也调用LLM，CLIP与MiniLM分别承担图文匹配、向量检索；正文补充具体例子和源码对应。

运行使用已安装CairoSVG的系统Python：`python sageproject/deepseek_demo/draw_architecture.py`。每次产生新文件名，随后必须查看PNG并更新第4文档引用与修改时间。
