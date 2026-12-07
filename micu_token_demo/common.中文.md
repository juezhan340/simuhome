最后修改：2026-11-30 17:53（Asia/Shanghai）

# common：中文说明

统一路径、证据保存、提示词和独立标准答案。输入冻结题目与设备规格，输出完整或压缩提示、标准动作。render只替换静态规格；模型输入不包含expected。凭据通过既有io_client读取，不写入产物。

复用客户端后恢复本demo的模块查找优先级，防止同名build_data导入到AdaHome。
