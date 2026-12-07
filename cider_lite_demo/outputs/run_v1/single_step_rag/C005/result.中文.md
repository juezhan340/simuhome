最后修改：2026-12-04 17:09（Asia/Shanghai）

实际单题结果：只有流水线完成后才合并隐藏类别与独立预期，不反馈给作答模型。

```json
{
  "id": "C005",
  "mode": "single_step_rag",
  "question": "把入口门锁上。",
  "expected_category": "a",
  "error_type": "AssertionError",
  "error": "",
  "traceback": "Traceback (most recent call last):\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\run_experiment.py\", line 75, in result_case\n    pipeline=solve(world,rules,task['utterance'],mode,folder,task['id'])\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\pipeline.py\", line 60, in solve\n    plans=response['plans'];assert isinstance(plans,list) and 1<=len(plans)<=2\nAssertionError\n",
  "grading": {
    "passed": false,
    "reason": "流水线异常"
  },
  "seconds": 1.3951
}
```
