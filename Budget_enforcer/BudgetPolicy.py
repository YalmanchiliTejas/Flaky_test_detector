from dataclasses import dataclass, field
from typing import List, Optional, Literal

onBreachPolicyOptions = Literal["fallback", "cancel", "escalate"]

@dataclass
class BudgetPolicy:
    node_id:str
    max_tokens: Optional[int] = None
    max_cost: Optional[float] = None
    percentile_95: Optional[float] = None
    fallback_models: List[str] =  field(default_factory=list)
    on_breach : onBreachPolicyOptions = "fallback"
    latency_window: int = 300  #