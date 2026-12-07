# matrix_plan：运行数据说明

最后修改：2026-11-29 02:50（Asia/Shanghai）

预先固定的八组实验，不新出题、不改变参考、提示或评分。

```json
{
  "time": "2026-11-29 02:50",
  "plan": [
    {
      "id": "qwen17b_old50_nothink",
      "model": {
        "tag": "qwen17b",
        "label": "Qwen3-1.7B Q8_0",
        "alias": "qwen3-1.7b-q8_0-local",
        "path": "D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf"
      },
      "dataset": "old50",
      "thinking": false,
      "questions": 50,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark50_20261128"
    },
    {
      "id": "qwen17b_old50_think",
      "model": {
        "tag": "qwen17b",
        "label": "Qwen3-1.7B Q8_0",
        "alias": "qwen3-1.7b-q8_0-local",
        "path": "D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf"
      },
      "dataset": "old50",
      "thinking": true,
      "questions": 50,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark50_20261128"
    },
    {
      "id": "qwen17b_easy100_nothink",
      "model": {
        "tag": "qwen17b",
        "label": "Qwen3-1.7B Q8_0",
        "alias": "qwen3-1.7b-q8_0-local",
        "path": "D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf"
      },
      "dataset": "easy100",
      "thinking": false,
      "questions": 100,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark_easy100_20261129"
    },
    {
      "id": "qwen17b_easy100_think",
      "model": {
        "tag": "qwen17b",
        "label": "Qwen3-1.7B Q8_0",
        "alias": "qwen3-1.7b-q8_0-local",
        "path": "D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf"
      },
      "dataset": "easy100",
      "thinking": true,
      "questions": 100,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark_easy100_20261129"
    },
    {
      "id": "qwen4b_old50_nothink",
      "model": {
        "tag": "qwen4b",
        "label": "Qwen3-4B Q4_K_M",
        "alias": "qwen3-4b-q4_k_m-local",
        "path": "D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf"
      },
      "dataset": "old50",
      "thinking": false,
      "questions": 50,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark50_20261128"
    },
    {
      "id": "qwen4b_old50_think",
      "model": {
        "tag": "qwen4b",
        "label": "Qwen3-4B Q4_K_M",
        "alias": "qwen3-4b-q4_k_m-local",
        "path": "D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf"
      },
      "dataset": "old50",
      "thinking": true,
      "questions": 50,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark50_20261128"
    },
    {
      "id": "qwen4b_easy100_nothink",
      "model": {
        "tag": "qwen4b",
        "label": "Qwen3-4B Q4_K_M",
        "alias": "qwen3-4b-q4_k_m-local",
        "path": "D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf"
      },
      "dataset": "easy100",
      "thinking": false,
      "questions": 100,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark_easy100_20261129"
    },
    {
      "id": "qwen4b_easy100_think",
      "model": {
        "tag": "qwen4b",
        "label": "Qwen3-4B Q4_K_M",
        "alias": "qwen3-4b-q4_k_m-local",
        "path": "D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf"
      },
      "dataset": "easy100",
      "thinking": true,
      "questions": 100,
      "source": "D:\\D_coderesource\\simuhome\\homegenii_lite_demo\\outputs\\benchmark_easy100_20261129"
    }
  ],
  "models": [
    {
      "tag": "qwen17b",
      "label": "Qwen3-1.7B Q8_0",
      "alias": "qwen3-1.7b-q8_0-local",
      "path": "D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf",
      "metadata": {
        "gguf_version": 3,
        "tensor_count": 311,
        "general.architecture": "qwen3",
        "general.type": "model",
        "general.name": "Qwen3 1.7B",
        "general.basename": "Qwen3",
        "general.size_label": "1.7B",
        "general.license": "apache-2.0",
        "general.license.link": "https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/LICENSE",
        "general.base_model.count": 1,
        "general.base_model.0.name": "Qwen3 1.7B Base",
        "general.base_model.0.organization": "Qwen",
        "general.base_model.0.repo_url": "https://huggingface.co/Qwen/Qwen3-1.7B-Base",
        "general.tags": null,
        "qwen3.block_count": 28,
        "qwen3.embedding_length": 2048,
        "qwen3.attention.head_count": 16,
        "qwen3.attention.head_count_kv": 8,
        "qwen3.attention.key_length": 128,
        "qwen3.attention.value_length": 128,
        "tokenizer.chat_template": "{%- if tools %}\n    {{- '<|im_start|>system\\n' }}\n    {%- if messages[0].role == 'system' %}\n        {{- messages[0].content + '\\n\\n' }}\n    {%- endif %}\n    {{- \"# Tools\\n\\nYou may call one or more functions to assist with the user query.\\n\\nYou are provided with function signatures within <tools></tools> XML tags:\\n<tools>\" }}\n    {%- for tool in tools %}\n        {{- \"\\n\" }}\n        {{- tool | tojson }}\n    {%- endfor %}\n    {{- \"\\n</tools>\\n\\nFor each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:\\n<tool_call>\\n{\\\"name\\\": <function-name>, \\\"arguments\\\": <args-json-object>}\\n</tool_call><|im_end|>\\n\" }}\n{%- else %}\n    {%- if messages[0].role == 'system' %}\n        {{- '<|im_start|>system\\n' + messages[0].content + '<|im_end|>\\n' }}\n    {%- endif %}\n{%- endif %}\n{%- set ns = namespace(multi_step_tool=true, last_query_index=messages|length - 1) %}\n{%- for message in messages[::-1] %}\n    {%- set index = (messages|length - 1) - loop.index0 %}\n    {%- if ns.multi_step_tool and message.role == \"user\" and not(message.content.startswith('<tool_response>') and message.content.endswith('</tool_response>')) %}\n        {%- set ns.multi_step_tool = false %}\n        {%- set ns.last_query_index = index %}\n    {%- endif %}\n{%- endfor %}\n{%- for message in messages %}\n    {%- if (message.role == \"user\") or (message.role == \"system\" and not loop.first) %}\n        {{- '<|im_start|>' + message.role + '\\n' + message.content + '<|im_end|>' + '\\n' }}\n    {%- elif message.role == \"assistant\" %}\n        {%- set content = message.content %}\n        {%- set reasoning_content = '' %}\n        {%- if message.reasoning_content is defined and message.reasoning_content is not none %}\n            {%- set reasoning_content = message.reasoning_content %}\n        {%- else %}\n            {%- if '</think>' in message.content %}\n                {%- set content = message.content.split('</think>')[-1].lstrip('\\n') %}\n                {%- set reasoning_content = message.content.split('</think>')[0].rstrip('\\n').split('<think>')[-1].lstrip('\\n') %}\n            {%- endif %}\n        {%- endif %}\n        {%- if loop.index0 > ns.last_query_index %}\n            {%- if loop.last or (not loop.last and reasoning_content) %}\n                {{- '<|im_start|>' + message.role + '\\n<think>\\n' + reasoning_content.strip('\\n') + '\\n</think>\\n\\n' + content.lstrip('\\n') }}\n            {%- else %}\n                {{- '<|im_start|>' + message.role + '\\n' + content }}\n            {%- endif %}\n        {%- else %}\n            {{- '<|im_start|>' + message.role + '\\n' + content }}\n        {%- endif %}\n        {%- if message.tool_calls %}\n            {%- for tool_call in message.tool_calls %}\n                {%- if (loop.first and content) or (not loop.first) %}\n                    {{- '\\n' }}\n                {%- endif %}\n                {%- if tool_call.function %}\n                    {%- set tool_call = tool_call.function %}\n                {%- endif %}\n                {{- '<tool_call>\\n{\"name\": \"' }}\n                {{- tool_call.name }}\n                {{- '\", \"arguments\": ' }}\n                {%- if tool_call.arguments is string %}\n                    {{- tool_call.arguments }}\n                {%- else %}\n                    {{- tool_call.arguments | tojson }}\n                {%- endif %}\n                {{- '}\\n</tool_call>' }}\n            {%- endfor %}\n        {%- endif %}\n        {{- '<|im_end|>\\n' }}\n    {%- elif message.role == \"tool\" %}\n        {%- if loop.first or (messages[loop.index0 - 1].role != \"tool\") %}\n            {{- '<|im_start|>user' }}\n        {%- endif %}\n        {{- '\\n<tool_response>\\n' }}\n        {{- message.content }}\n        {{- '\\n</tool_response>' }}\n        {%- if loop.last or (messages[loop.index0 + 1].role != \"tool\") %}\n            {{- '<|im_end|>\\n' }}\n        {%- endif %}\n    {%- endif %}\n{%- endfor %}\n{%- if add_generation_prompt %}\n    {{- '<|im_start|>assistant\\n' }}\n    {%- if enable_thinking is defined and enable_thinking is false %}\n        {{- '<think>\\n\\n</think>\\n\\n' }}\n    {%- endif %}\n{%- endif %}",
        "general.quantization_version": 2,
        "general.file_type": 7
      },
      "sha256": "9860780f3a1fab1f8f909a1b549ea3e62c22d19ab1a492b3a1026b38c5bd3ec3"
    },
    {
      "tag": "qwen4b",
      "label": "Qwen3-4B Q4_K_M",
      "alias": "qwen3-4b-q4_k_m-local",
      "path": "D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf",
      "metadata": {
        "gguf_version": 3,
        "tensor_count": 398,
        "general.architecture": "qwen3",
        "general.type": "model",
        "general.name": "Qwen3 4B Instruct Awq",
        "general.finetune": "Instruct-awq",
        "general.basename": "Qwen3",
        "general.size_label": "4B",
        "qwen3.block_count": 36,
        "qwen3.embedding_length": 2560,
        "qwen3.attention.head_count": 32,
        "qwen3.attention.head_count_kv": 8,
        "qwen3.attention.key_length": 128,
        "qwen3.attention.value_length": 128,
        "tokenizer.chat_template": "{%- if tools %}\n    {{- '<|im_start|>system\\n' }}\n    {%- if messages[0].role == 'system' %}\n        {{- messages[0].content + '\\n\\n' }}\n    {%- endif %}\n    {{- \"# Tools\\n\\nYou may call one or more functions to assist with the user query.\\n\\nYou are provided with function signatures within <tools></tools> XML tags:\\n<tools>\" }}\n    {%- for tool in tools %}\n        {{- \"\\n\" }}\n        {{- tool | tojson }}\n    {%- endfor %}\n    {{- \"\\n</tools>\\n\\nFor each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:\\n<tool_call>\\n{\\\"name\\\": <function-name>, \\\"arguments\\\": <args-json-object>}\\n</tool_call><|im_end|>\\n\" }}\n{%- else %}\n    {%- if messages[0].role == 'system' %}\n        {{- '<|im_start|>system\\n' + messages[0].content + '<|im_end|>\\n' }}\n    {%- endif %}\n{%- endif %}\n{%- set ns = namespace(multi_step_tool=true, last_query_index=messages|length - 1) %}\n{%- for index in range(ns.last_query_index, -1, -1) %}\n    {%- set message = messages[index] %}\n    {%- if ns.multi_step_tool and message.role == \"user\" and not('<tool_response>' in message.content and '</tool_response>' in message.content) %}\n        {%- set ns.multi_step_tool = false %}\n        {%- set ns.last_query_index = index %}\n    {%- endif %}\n{%- endfor %}\n{%- for message in messages %}\n    {%- if (message.role == \"user\") or (message.role == \"system\" and not loop.first) %}\n        {{- '<|im_start|>' + message.role + '\\n' + message.content + '<|im_end|>' + '\\n' }}\n    {%- elif message.role == \"assistant\" %}\n        {%- set content = message.content %}\n        {%- set reasoning_content = '' %}\n        {%- if message.reasoning_content is defined and message.reasoning_content is not none %}\n            {%- set reasoning_content = message.reasoning_content %}\n        {%- else %}\n            {%- if '</think>' in message.content %}\n                {%- set content = message.content.split('</think>')[-1].lstrip('\\n') %}\n                {%- set reasoning_content = message.content.split('</think>')[0].rstrip('\\n').split('<think>')[-1].lstrip('\\n') %}\n            {%- endif %}\n        {%- endif %}\n        {%- if loop.index0 > ns.last_query_index %}\n            {%- if loop.last or (not loop.last and reasoning_content) %}\n                {{- '<|im_start|>' + message.role + '\\n<think>\\n' + reasoning_content.strip('\\n') + '\\n</think>\\n\\n' + content.lstrip('\\n') }}\n            {%- else %}\n                {{- '<|im_start|>' + message.role + '\\n' + content }}\n            {%- endif %}\n        {%- else %}\n            {{- '<|im_start|>' + message.role + '\\n' + content }}\n        {%- endif %}\n        {%- if message.tool_calls %}\n            {%- for tool_call in message.tool_calls %}\n                {%- if (loop.first and content) or (not loop.first) %}\n                    {{- '\\n' }}\n                {%- endif %}\n                {%- if tool_call.function %}\n                    {%- set tool_call = tool_call.function %}\n                {%- endif %}\n                {{- '<tool_call>\\n{\"name\": \"' }}\n                {{- tool_call.name }}\n                {{- '\", \"arguments\": ' }}\n                {%- if tool_call.arguments is string %}\n                    {{- tool_call.arguments }}\n                {%- else %}\n                    {{- tool_call.arguments | tojson }}\n                {%- endif %}\n                {{- '}\\n</tool_call>' }}\n            {%- endfor %}\n        {%- endif %}\n        {{- '<|im_end|>\\n' }}\n    {%- elif message.role == \"tool\" %}\n        {%- if loop.first or (messages[loop.index0 - 1].role != \"tool\") %}\n            {{- '<|im_start|>user' }}\n        {%- endif %}\n        {{- '\\n<tool_response>\\n' }}\n        {{- message.content }}\n        {{- '\\n</tool_response>' }}\n        {%- if loop.last or (messages[loop.index0 + 1].role != \"tool\") %}\n            {{- '<|im_end|>\\n' }}\n        {%- endif %}\n    {%- endif %}\n{%- endfor %}\n{%- if add_generation_prompt %}\n    {{- '<|im_start|>assistant\\n' }}\n    {%- if enable_thinking is defined and enable_thinking is false %}\n        {{- '<think>\\n\\n</think>\\n\\n' }}\n    {%- endif %}\n{%- endif %}",
        "general.quantization_version": 2,
        "general.file_type": 15
      },
      "sha256": "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
    }
  ],
  "source_manifest_hashes": {
    "old50": "05aa12dc2c413fc2819ec2d22a0b39975afa555653e7492caeb92883040491cf",
    "easy100": "5ba6cf84408e63f1d33b8c3358dbf6482eec604621c52da5470e8848d8bc8339"
  },
  "requested_workers": 5,
  "seed": 42,
  "thinking_budget": 3072,
  "max_output_tokens": 5500
}
```
