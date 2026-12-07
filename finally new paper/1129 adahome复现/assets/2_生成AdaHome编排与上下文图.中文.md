最后修改：2026-12-07 16:25（Asia/Shanghai）

# 2 生成AdaHome编排与上下文图

职责：为02文档新增编排导读图，上方说明论文模块原则，下方沿实际电影指令展示宿主控制、三次独立模型请求和记忆捷径。

输入：interactive_demo/demo_1795960700618524200/raw_calls中的extract、classify1、plan1三份冻结请求；图中的实现边界依据demo.py、pipeline.py、io_client.py与world_memory.py。运行前核对三份请求均为独立的system与user，规划输入没有前序提取结果和分类标签。

输出：assets内带新时间版本的SVG、同名_preview.png及同名中文说明。若02文档已有figure:2_orchestration标记，仅刷新这处图片引用和文档修改时间，正文及其他图不变。初次插入由正文编辑完成。

运行：python "finally new paper/1129 adahome复现/assets/2_生成AdaHome编排与上下文图.py"。依赖cairosvg；Microsoft YaHei字体用于大字排版。脚本只读已存轨迹，不发送模型请求，不执行设备，不修改任何冻结评分或实验数据。

本轮统一：步骤名读取2_工作流统一术语.py。②a提取核心意图、②b检索偏好历史、②c加权预测设备状态；第二次请求复用同一流程，不增加⑨。图使用v2新文件名并同步文档引用。
