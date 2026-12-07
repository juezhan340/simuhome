最后修改：2026-12-04 17:10（Asia/Shanghai）

实际单题结果：只有流水线完成后才合并隐藏类别与独立预期，不反馈给作答模型。

```json
{
  "id": "C013",
  "mode": "no_kg",
  "question": "客厅有点闷，帮我改善一下空气和舒适度。",
  "expected_category": "c",
  "error_type": "AssertionError",
  "error": "",
  "traceback": "Traceback (most recent call last):\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\run_experiment.py\", line 75, in result_case\n    pipeline=solve(world,rules,task['utterance'],mode,folder,task['id'])\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\pipeline.py\", line 47, in solve\n    assert all(t in {d['type'] for d in world['devices'].values()} for t in intent['target_types'])\nAssertionError\n",
  "grading": {
    "passed": false,
    "reason": "流水线异常"
  },
  "seconds": 0.9863
}
```
