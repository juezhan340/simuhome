最后修改：2026-12-04 15:15（Asia/Shanghai）

# summary：中文说明

固定14题原版验证汇总，直接使用原版测试断言。完成数与计划数分开，失败、模型调用和图片检索均保留。

```json
{
  "time": "2026-12-04 15:15",
  "passed": 0,
  "completed": 1,
  "planned": 1,
  "results": [
    {
      "case": "turn_on_tv",
      "tags": [],
      "passed": false,
      "started": "2026-12-04 15:15",
      "error_type": "TypeError",
      "error": "embedding_model() got an unexpected keyword argument 'model_name'",
      "traceback": "Traceback (most recent call last):\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\deepseek_demo\\run_validation.py\", line 70, in run_case\n    getattr(testcases,name)(state,config)\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\testing\\testcases.py\", line 112, in turn_on_tv\n    test_id, coordinator = setup(device_state, config.coordinator_config)\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\deepseek_demo\\run_validation.py\", line 26, in traced_setup\n    return _original_setup(device_state,coord_config)\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\testing\\testing_utils.py\", line 43, in setup\n    coordinator = config.instantiate()\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\base.py\", line 62, in instantiate\n    return self._target(self, **kwargs)\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\coordinators\\sage_coordinator.py\", line 116, in __init__\n    self._build_tools()\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\coordinators\\sage_coordinator.py\", line 151, in _build_tools\n    tool = tool_config.instantiate(memory=self.memory)\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\base.py\", line 101, in instantiate\n    obj.setup(self, **kwargs)\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\retrieval\\tools.py\", line 64, in setup\n    self.memory.create_indexes(\n  File \"D:\\D_coderesource\\simuhome\\sageproject\\SAGE-main\\sage\\retrieval\\memory_bank.py\", line 154, in create_indexes\n    emb_function = load_embedding_model(model_name=embedding_model)\nTypeError: embedding_model() got an unexpected keyword argument 'model_name'\n",
      "seconds": 0.027,
      "state_records": [],
      "api_logs": [],
      "registered_code": {}
    }
  ],
  "model_calls": 0,
  "usage": {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0
  },
  "length_caps": 0,
  "clip_decisions": 0,
  "retrieval_calls": 0
}
```
