最后修改：2026-12-09 22:56（Asia/Shanghai）

# demo

真实CPU回答与最小模拟后端执行。没有接入真实HA或硬件；后端执行成功与是否符合用户需求分开判断。

```json
{
  "case": {
    "command": "deactivate the shed fan",
    "expected": {
      "service": "fan.turn_off",
      "device": "fan.shed",
      "assistant": "deactivating shed fan as requested"
    },
    "source_file": "home_assistant_train.jsonl",
    "source_line": 3369,
    "id": "T087",
    "family": "synthetic"
  },
  "request": {
    "prompt": "<|im_start|>system\nYou are a home assistant. Convert the request into one JSON object with exactly service, device, assistant. service is the Home Assistant service and device is its entity ID. assistant is one short, natural English acknowledgement describing the same action. Do not repeat any information. No explanations, status reports, markdown, or emoji.<|im_end|>\n<|im_start|>user\ndeactivate the shed fan<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n",
    "n_predict": 128,
    "temperature": 0,
    "top_k": 1,
    "top_p": 1,
    "seed": 1209,
    "cache_prompt": false,
    "stream": false,
    "stop": [
      "<|im_end|>"
    ]
  },
  "response": {
    "index": 0,
    "content": "{\"service\":\"fan.turn_off\",\"device\":\"fan.shed\",\"assistant\":\"deactivating Shed\"}",
    "tokens": [],
    "id_slot": 0,
    "stop": true,
    "model": "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\sft_q4.gguf",
    "tokens_predicted": 21,
    "tokens_evaluated": 86,
    "generation_settings": {
      "seed": 1209,
      "temperature": 0.0,
      "dynatemp_range": 0.0,
      "dynatemp_exponent": 1.0,
      "top_k": 1,
      "top_p": 1.0,
      "min_p": 0.05000000074505806,
      "top_n_sigma": -1.0,
      "xtc_probability": 0.0,
      "xtc_threshold": 0.10000000149011612,
      "typical_p": 1.0,
      "repeat_last_n": 64,
      "repeat_penalty": 1.0,
      "presence_penalty": 0.0,
      "frequency_penalty": 0.0,
      "dry_multiplier": 0.0,
      "dry_base": 1.75,
      "dry_allowed_length": 2,
      "dry_penalty_last_n": 64,
      "dry_sequence_breakers": [
        "\n",
        ":",
        "\"",
        "*"
      ],
      "mirostat": 0,
      "mirostat_tau": 5.0,
      "mirostat_eta": 0.10000000149011612,
      "adaptive_target": -1.0,
      "adaptive_decay": 0.8999999761581421,
      "stop": [
        "<|im_end|>"
      ],
      "max_tokens": 128,
      "n_predict": 128,
      "n_keep": 0,
      "n_discard": 0,
      "ignore_eos": false,
      "stream": false,
      "logit_bias": [],
      "n_probs": 0,
      "min_keep": 0,
      "grammar": "",
      "grammar_lazy": false,
      "grammar_triggers": [],
      "preserved_tokens": [],
      "chat_format": "Content-only",
      "reasoning_format": "deepseek",
      "reasoning_in_content": false,
      "generation_prompt": "",
      "samplers": [
        "penalties",
        "dry",
        "top_n_sigma",
        "top_k",
        "typ_p",
        "top_p",
        "min_p",
        "xtc",
        "temperature"
      ],
      "speculative.types": "none",
      "timings_per_token": false,
      "post_sampling_probs": false,
      "backend_sampling": false,
      "lora": []
    },
    "prompt": "<|im_start|>system\nYou are a home assistant. Convert the request into one JSON object with exactly service, device, assistant. service is the Home Assistant service and device is its entity ID. assistant is one short, natural English acknowledgement describing the same action. Do not repeat any information. No explanations, status reports, markdown, or emoji.<|im_end|>\n<|im_start|>user\ndeactivate the shed fan<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n",
    "has_new_line": false,
    "truncated": false,
    "stop_type": "eos",
    "stopping_word": "",
    "tokens_cached": 106,
    "timings": {
      "cache_n": 0,
      "prompt_n": 86,
      "prompt_ms": 324.645,
      "prompt_per_token_ms": 3.774941860465116,
      "prompt_per_second": 264.9047421029124,
      "predicted_n": 21,
      "predicted_ms": 322.046,
      "predicted_per_token_ms": 16.1023,
      "predicted_per_second": 62.10292939517957
    }
  },
  "seconds": 0.6527107000001706,
  "grade": {
    "valid_json": true,
    "schema_ok": true,
    "action_correct": true,
    "reply_nonempty": true,
    "parsed": {
      "service": "fan.turn_off",
      "device": "fan.shed",
      "assistant": "deactivating Shed"
    }
  },
  "execution": {
    "executed": true,
    "service": "fan.turn_off",
    "device": "fan.shed",
    "before": {
      "fan.shed": "on"
    },
    "after": {
      "fan.shed": "off"
    },
    "reason": "已执行模型原始命令；初始状态设为该动作的反向状态，便于观察变化"
  }
}
```
