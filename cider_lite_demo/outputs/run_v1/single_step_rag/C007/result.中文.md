最后修改：2026-12-04 17:10（Asia/Shanghai）

实际单题结果：只有流水线完成后才合并隐藏类别与独立预期，不反馈给作答模型。

```json
{
  "id": "C007",
  "mode": "single_step_rag",
  "question": "调亮一点。",
  "expected_category": "b",
  "error_type": "JSONDecodeError",
  "error": "Extra data: line 1 column 828 (char 827)",
  "traceback": "Traceback (most recent call last):\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\run_experiment.py\", line 75, in result_case\n    pipeline=solve(world,rules,task['utterance'],mode,folder,task['id'])\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\pipeline.py\", line 59, in solve\n    response=chat(folder,label+'_plans',PLAN,{'utterance':question,'intent':intent,'evidence':evidence,'candidate_count':count},max_tokens=1500)\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\common.py\", line 90, in chat\n    return parse_json(payload['choices'][0]['message']['content'])\n  File \"D:\\D_coderesource\\simuhome\\cider_lite_demo\\common.py\", line 68, in parse_json\n    return json.loads(s)\n  File \"D:\\D_program\\conda_envs\\langchain-learn\\lib\\json\\__init__.py\", line 346, in loads\n    return _default_decoder.decode(s)\n  File \"D:\\D_program\\conda_envs\\langchain-learn\\lib\\json\\decoder.py\", line 340, in decode\n    raise JSONDecodeError(\"Extra data\", s, end)\njson.decoder.JSONDecodeError: Extra data: line 1 column 828 (char 827)\n",
  "grading": {
    "passed": false,
    "reason": "流水线异常"
  },
  "seconds": 3.7064
}
```
