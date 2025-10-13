from dataclasses import dataclass, field
from typing import List, Optional, Literal, Dict, Any

onBreachPolicyOptions = Literal["fallback", "cancel", "escalate", "continue"]

@dataclass
class BudgetPolicy:
    node_id:str
    max_tokens: Optional[int] = None
    max_cost: Optional[float] = None
    
    fallback_models: List[str] =  field(default_factory=list)
    on_breach : onBreachPolicyOptions = "fallback"

    percentile_95: Optional[float] = None
    latency_window: int = 300 
    cooldown_ms: int = 0
    failure_threshold: int = 3
    half_open_trials: int = 2

    rate_limit: Optional[Dict[str,int]] = None

    backoff: Dict[str, Any] = field(default_factory=lambda:{
        "retries": 0,
        "base_ms": 200,
        "max_ms":5000,
        "jitter":True
    })
