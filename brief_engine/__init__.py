"""morning-brief-engine — pluggable sources -> LLM synthesis (DeepSeek-first, Claude fallback) -> markdown/PDF."""
from .engine import run
from .synth import synthesize
from .sources import gather
__all__ = ["run", "synthesize", "gather"]
__version__ = "0.1.0"
