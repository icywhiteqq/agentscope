"""
AgentScope - Observability for AI Agents

Every agent decision, visible.
"""

__version__ = "0.1.0"

from .core import AgentScope, observe, trace, init
from .tracing import Trace, Span, SpanType
from .storage import TraceStorage

__all__ = [
    "AgentScope",
    "init",
    "observe", 
    "trace",
    "Trace",
    "Span",
    "SpanType",
    "TraceStorage",
]