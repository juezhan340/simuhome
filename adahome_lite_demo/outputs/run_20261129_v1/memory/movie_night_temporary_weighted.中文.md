# 偏好反馈数据库

最后修改：2026-11-29 21:51（Asia/Shanghai）

本文件对应movie_night_temporary的weighted方法，仅保存本序列已确认或纠正的动作。预测只查询day早于当前轮的数据，当前偏好不提前写入。
