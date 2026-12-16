"""Optional real Qwen inference; no broker, market APIs, or secrets."""
from functools import lru_cache
from src.prepare_adapter import local_path

BASE="Qwen/Qwen2.5-1.5B-Instruct"

@lru_cache(maxsize=1)
def load_backend(use_adapter=False):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    adapter=local_path() if use_adapter else None
    device="cuda" if torch.cuda.is_available() else "cpu"
    dtype=torch.float16 if device=="cuda" else torch.float32
    tokenizer=AutoTokenizer.from_pretrained(BASE)
    model=AutoModelForCausalLM.from_pretrained(BASE,dtype=dtype).to(device)
    if adapter:
        from peft import PeftModel
        model=PeftModel.from_pretrained(model,str(adapter))
    model.eval()
    def respond(messages):
        prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
        inputs=tokenizer(prompt,return_tensors="pt").to(device)
        with torch.inference_mode():
            outputs=model.generate(**inputs,max_new_tokens=160,do_sample=False,
                pad_token_id=tokenizer.eos_token_id)
        return tokenizer.decode(outputs[0,inputs["input_ids"].shape[1]:],skip_special_tokens=True)
    return respond
