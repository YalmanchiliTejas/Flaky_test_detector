from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Dict, Optional, Mapping, Any

try:
    from dotenv import load_dotenv  # type: ignore
except Exception:
    load_dotenv = None

try:
    import yaml  # type: ignore
except Exception:
    yaml = None
# In-memory pricing table: USD per 1K tokens
# Shape: {"model": {"input": float, "output": float}}
_PRICING: Dict[str, Dict[str, float]] = {}

def _normalize_and_merge(data: Mapping[str, Mapping[str, Any]]) -> None:
    for model, spec in data.items():
        if not isinstance(spec, Mapping):
            raise ValueError(f"Invalid pricing spec for '{model}': expected mapping")
        try:
            per_in = float(spec["input"])
            per_out = float(spec["output"])
        except Exception as e:
            raise ValueError(f"Pricing for '{model}' must include numeric 'input' and 'output'") from e
        _PRICING[model] = {"input": per_in, "output": per_out}

def register_pricing(model: str, per_1k_input_usd: float, per_1k_output_usd: float) -> None:
    """Programmatically register/override a model's pricing."""
    _PRICING[model] = {"input": float(per_1k_input_usd), "output": float(per_1k_output_usd)}
    

def load_pricing_from_env(dotenv_path: Optional[str] = None, *, override: bool = False) -> None:
    """
    Load pricing from environment. Sources (highest → lowest precedence):
      1) Per-model overrides:  AGENTCTL_PRICE_<MODEL>_INPUT / _OUTPUT  (floats)
      2) AGENTCTL_PRICING_JSON  (JSON mapping of {model: {input, output}})
      3) AGENTCTL_PRICING_FILE  (path to .json or .yml/.yaml)
      4) Existing _PRICING values already in memory (if override=False)

    Notes:
      - Uses python-dotenv if available to load .env (and dotenv_path if provided).
      - Units are USD per 1K tokens.
    """
    # 0) Load .env if possible
    if load_dotenv:
        if dotenv_path:
            load_dotenv(dotenv_path, override=override)
        else:
            # Load default .env if present without clobbering existing env unless override=True
            load_dotenv(override=override)

    merged: Dict[str, Dict[str, float]] = {} if override else dict(_PRICING)

    # 3) File source
    file_path = os.getenv("AGENTCTL_PRICING_FILE")
    if file_path:
        p = Path(file_path)
        if not p.exists():
            raise FileNotFoundError(f"AGENTCTL_PRICING_FILE not found: {p}")
        text = p.read_text(encoding="utf-8")
        if p.suffix.lower() in (".yml", ".yaml"):
            if yaml is None:
                raise RuntimeError("PyYAML not installed, but AGENTCTL_PRICING_FILE is YAML.")
            data = yaml.safe_load(text) or {}
        else:
            data = json.loads(text or "{}")
        if not isinstance(data, Mapping):
            raise ValueError("AGENTCTL_PRICING_FILE must parse to a mapping")
        _normalize_into(merged, data)

    # 2) JSON string source
    json_str = os.getenv("AGENTCTL_PRICING_JSON")
    if json_str:
        data = json.loads(json_str)
        if not isinstance(data, Mapping):
            raise ValueError("AGENTCTL_PRICING_JSON must be a JSON object mapping")
        _normalize_into(merged, data)

    # 1) Per-model env overrides
    # Format: AGENTCTL_PRICE_<MODEL>_INPUT / AGENTCTL_PRICE_<MODEL>_OUTPUT
    # Example: AGENTCTL_PRICE_GPT_4O_MINI_INPUT=0.15
    for k, v in os.environ.items():
        if not k.startswith("AGENTCTL_PRICE_"):
            continue
        parts = k.split("_")
        if len(parts) < 4:
            continue
        # MODEL can contain underscores; last part is INPUT/OUTPUT
        direction = parts[-1].lower()
        if direction not in ("input", "output"):
            continue
        model = "_".join(parts[2:-1]).lower()
        try:
            price = float(v)
        except Exception:
            raise ValueError(f"Invalid float in {k}={v!r}")
        merged.setdefault(model, {})
        merged[model][direction] = price

    # Final validation and commit
    for m, spec in merged.items():
        if "input" not in spec or "output" not in spec:
            raise ValueError(f"Pricing for '{m}' missing 'input' or 'output'")
        spec["input"] = float(spec["input"])
        spec["output"] = float(spec["output"])

    _PRICING.clear()
    _PRICING.update(merged)

def _normalize_into(target: Dict[str, Dict[str, float]], data: Mapping[str, Mapping[str, Any]]) -> None:
    for model, spec in data.items():
        if not isinstance(spec, Mapping):
            raise ValueError(f"Invalid pricing spec for '{model}' in source")
        try:
            per_in = float(spec["input"])
            per_out = float(spec["output"])
        except Exception as e:
            raise ValueError(f"Pricing for '{model}' must include numeric 'input' and 'output'") from e
        target[model] = {"input": per_in, "output": per_out}

def estimate_cost_usd(model: str, tokens_in: int, tokens_out: int) -> Optional[float]:
    """
    Cost = (tokens_in/1000)*input + (tokens_out/1000)*output
    Returns None if the model is unknown (so callers can decide how to proceed).
    """
    m = _PRICING.get(model) or _PRICING.get(model.lower())
    if not m:
        return None
    return (tokens_in / 1000.0) * m["input"] + (tokens_out / 1000.0) * m["output"]

def dump_pricing() -> Dict[str, Dict[str, float]]:
    """Returns a shallow copy of the current pricing map (for debugging)."""
    return dict(_PRICING)