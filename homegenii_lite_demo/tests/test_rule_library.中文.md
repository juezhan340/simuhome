最后修改：2026-11-27 23:13（Asia/Shanghai）

职责：检查25条唯一规则、五种模式各5条、四类目标覆盖与索引实际使用；验证计时取消、事件顺序、事件消费、通知冷却、投票重置、低温约束和水阀去重等反例。

输入：fixtures的独立规则、模拟家庭与事件序列。输出：pytest断言；不触碰真实HA。运行：python -m pytest homegenii_lite_demo/tests -q。
