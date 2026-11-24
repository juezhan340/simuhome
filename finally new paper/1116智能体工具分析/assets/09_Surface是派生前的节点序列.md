# Surface 是派生前的节点序列图说明

该图只保留理解 Surface 所必需的三层关系。Session Event Log 保存完整事件；Surface 保存当前可见消息事件的 seq 成员与顺序，它由每条事件的 `surfaceOp: append` 或 `replace` 更新；`deriveMessages()` 再遍历 Surface，把事件投影成模型请求中的 Message History。

checkpoint S 的 `replace(A…C)` 把 A、B、C 从 `surface.nodes` 移除，并把 checkpoint 的 seq 放入原来的 Surface 位置。A、B、C 的正文仍保存在 Event Log 中。图中明确指出 Surface 存的是成员和顺序，不是消息正文；Message History 才是 derive 之后的结果。
