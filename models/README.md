# Original adapter — local recovery

The submitted Qwen2.5-1.5B-Instruct LoRA adapter uses rank 8, alpha 16, dropout 0.05 and adapts q_proj and v_proj. The base model is Apache-2.0 licensed; see its [model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).

The exact original adapter bytes and configuration are verified against manifest.json. The adapter is not distributed in this stage because course and training-data redistribution rights remain unconfirmed. The original assignment archive is only needed for the optional local LoRA mode:

```powershell
python -m src.prepare_adapter --archive "PATH\TO\ASSIGNMENT 2 SUBMISSION.zip"
python -m src.prepare_adapter --verify
```

The deterministic sandbox and base-model mode do not require the adapter. The new synthetic prompts differ from the training prompts; no claim of reproduced historical performance is made.
