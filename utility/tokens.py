import math
from typing import Any, Optional

##NEED TO FIND A BETTER WAY TO COUNT THE TOKENS SO THAT IT IS MODEL Accurate

def _tiktoken_len(text: str, model_hint: Optional[str]) -> int:
    try:
        import tiktoken
        enc_name = "o200k_base" if (model_hint and "gpt-4o" in model_hint) else "cl100k_base"
        enc = tiktoken.get_encoding(enc_name)
        return len(enc.encode(text))
    except Exception:
        return max(1, math.ceil(len(text) / 4))

def estimate_input_tokens(kwargs: dict) -> int:
    txt = kwargs.get("prompt") or kwargs.get("input") or kwargs.get("messages") or ""
    model = kwargs.get("model") or kwargs.get("model_name") or ""
    if isinstance(txt, list):
        txt = " ".join(
            (m.get("role", "") + " " + m.get("content", "")) if isinstance(m, dict) else str(m)
            for m in txt
        )
    return _tiktoken_len(str(txt), str(model))

def estimate_output_tokens(result: Any) -> int:
    text = getattr(result, "text", None) or getattr(result, "content", None) or ""
    model = getattr(result, "model", None)
    return _tiktoken_len(str(text), str(model) if model else None)