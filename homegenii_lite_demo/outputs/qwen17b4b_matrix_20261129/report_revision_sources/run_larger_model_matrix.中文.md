# 1.7B与4B八组实验执行器说明

最后修改：2026-11-29 03:46（Asia/Shanghai）

输入为已经冻结的旧50题和新100题；模型固定为本机Qwen3-1.7B Q8_0和Qwen3-4B Q4_K_M。分别运行两数据集的开／关思考，共八组、600个题目实例。运行入口为run_larger_model_matrix.py，--output指定新的实验根目录，--workers默认5；共享执行器按显存预算选择五、三或两路，不改变FP16 KV缓存和每槽8192上下文。

make_plan固定八组顺序，组间串行以免抢占GPU。write_status保存实时状态和结果索引；完成组可直接续用，preserve_incomplete验证源目标均位于实验根目录内后，把未完成组改名归档，不覆盖已存在的原始调用。每组保留独立的answers、raw_calls、配置、思考验证、槽位现场、汇总和服务回收记录；所有JSON配同名中文说明。

audit核对600份实际首轮HTTP消息与冻结提示一致、全部通过格式检查规则的执行结果与保存结果一致、两模型内部四组权重哈希一致、执行器代码版本相同。旧评分函数的tuple在JSON保存后变成list，因此回放比较先统一JSON表示；这不修改执行结果。失败、截断和网络错误不从分母剔除。

write_report在八组全部完成并审计通过后生成deploy/14_1.7B与4B新旧题开关思考八组评测.md。主文围绕新旧Q001解释，分开记录首次通过和最多三轮格式修正后通过。example_detail把失败转成完整的人类可读状态与动作差异，不在JSON中途截断。4B的GGUF内部元数据带Instruct-awq标记，原始身份完整保存，不把不同量化与来源的差异全部归于规模。

八组评测结束后仅修订了example_detail的报告呈现，未修改生成请求、冻结判据或原始回答。项目源文件保留这次呈现修订；reproducibility_snapshot/code保存评测开始时的代码版本。直接调用write_report读取既有matrix_status和audit即可重新生成基础报告，不会再调用模型。

示例命令：

```powershell
python homegenii_lite_demo/run_larger_model_matrix.py --output homegenii_lite_demo/outputs/qwen17b4b_matrix_20261129 --workers 5
```

原50题的历史评分缺陷保留，新100题不含持续计时／配对；本轮全部为模拟后端评测，不连接HA或SimuHome，不重新调用DeepSeek出题或改写参考。
