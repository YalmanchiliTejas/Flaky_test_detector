from .BudgetPolicy import BudgetPolicy
from utility.costs import compute_cost
from utility.tokens import estimate_input_tokens, estimate_output_tokens

import time


def next_in_chain(policy:BudgetPolicy, current_model, in_tokens, out_tokens, cost_so_far):
    
    total_tokens_so_far = in_tokens + out_tokens
    reminder_cost = None
    if policy.max_cost:
        remainder_cost = max(0.0, policy.max_cost - cost_so_far)
    remainder_tokens = None
    if policy.max_tokens:
        remainder_tokens = max(0.0, policy.max_tokens - total_tokens_so_far )

    for model in policy.fallback_models:
        if model == current_model:
            continue
        
        estimate_cost = compute_cost(model, in_tokens, out_tokens)
        if remainder_cost is not None and estimate_cost > remainder_cost:
            continue
        if remainder_tokens is not None and total_tokens_so_far > remainder_tokens and policy.on_breach == "cancel":
            continue
        return model

def enforce(policy:BudgetPolicy):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            model = kwargs.get("model")
            t0 = time.perf_counter()

            result = fn(*args, **kwargs)
            dt_ms = (time.perf_counter - t0) * 1000

            usage = getattr(result,"usage", None) or {}
            in_tokens = usage.get("prompt_tokens") or estimate_input_tokens(kwargs)
            out_tokens = usage.get("completion_tokens") or estimate_output_tokens(result)
            total_tokens = in_tokens + out_tokens
        

            #calculate the cost
            cost = compute_cost(model, in_tokens, out_tokens)
            decision = "continue"
            if (policy.max_tokens and total_tokens > policy.max_tokens) or (policy.max_cost and cost > policy.max_cost):
                decision = policy.on_breach
            
            if decision in ("escalate", "fallback"):
                next_model = next_in_chain(model, policy.fallback_models or [])
                if next_model:
                    kwargs["model"] = next_model
                    return fn(*args, **kwargs)
                decision = "cancel"
            
            if decision == "cancel":
                return RuntimeError("Budget breach")
            return result




