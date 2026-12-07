最后修改：2026-12-04 17:10（Asia/Shanghai）

实际单题结果：只有流水线完成后才合并隐藏类别与独立预期，不反馈给作答模型。

```json
{
  "id": "C007",
  "mode": "cider",
  "question": "调亮一点。",
  "expected_category": "b",
  "error_type": "AssertionError",
  "error": "",
  "traceback": "Traceback (most recent call last):\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\run_experiment.py\", line 75, in result_case\n    pipeline=solve(world,rules,task['utterance'],mode,folder,task['id'])\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\pipeline.py\", line 60, in solve\n    plans=response['plans'];assert isinstance(plans,list) and 1<=len(plans)<=2\nAssertionError\n",
  "grading": {
    "passed": false,
    "reason": "流水线异常"
  },
  "seconds": 2.64
}
```
