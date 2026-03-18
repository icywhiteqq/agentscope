"""
AgentScope Tracing Module

Data structures for traces and spans.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum
import json
import uuid


class SpanType(Enum):
    """Types of spans in agent execution."""
    AGENT = "agent"
    TOOL = "tool"
    LLM = "llm"
    INTERNAL = "internal"
    EXTERNAL = "external"


class SpanStatus(Enum):
    """Status of a span."""
    OK = "ok"
    ERROR = "error"


@dataclass
class Span:
    """
    A span represents a unit of work in agent execution.
    
    Example:
        >>> with Span(name="llm_call", trace=trace, span_type=SpanType.LLM) as span:
        >>>     # LLM call logic
        >>>     span.set_input({"prompt": "Hello"})
        >>>     span.set_output({"response": "Hi there"})
    """
    id: str
    name: str
    trace: 'Trace'
    span_type: SpanType
    parent_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    status: SpanStatus = SpanStatus.OK
    error_message: Optional[str] = None
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    tags: List[str] = field(default_factory=list)
    
    def __init__(self, name: str, trace: 'Trace', span_type: SpanType,
                 parent_id: Optional[str] = None,
                 metadata: Optional[Dict[str, Any]] = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.trace = trace
        self.span_type = span_type
        self.parent_id = parent_id
        self.metadata = metadata or {}
        self.started_at = datetime.utcnow()
        self.ended_at = None
        self.status = SpanStatus.OK
        self.error_message = None
        self.input_data = None
        self.output_data = None
        self.tags = []
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end()
        return False
    
    def set_input(self, data: Dict[str, Any]):
        """Set input data for this span."""
        self.input_data = data
    
    def set_output(self, data: Dict[str, Any]):
        """Set output data for this span."""
        self.output_data = data
    
    def set_status(self, status: str, message: Optional[str] = None):
        """Set the status of this span."""
        self.status = SpanStatus.OK if status == "ok" else SpanStatus.ERROR
        self.error_message = message
    
    def add_tag(self, tag: str):
        """Add a tag to this span."""
        self.tags.append(tag)
    
    def end(self):
        """End this span."""
        self.ended_at = datetime.utcnow()
    
    @property
    def duration_ms(self) -> Optional[float]:
        """Get duration in milliseconds."""
        if self.started_at and self.ended_at:
            return (self.ended_at - self.started_at).total_seconds() * 1000
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "trace_id": self.trace.id,
            "span_type": self.span_type.value,
            "parent_id": self.parent_id,
            "metadata": self.metadata,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "status": self.status.value,
            "error_message": self.error_message,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "tags": self.tags,
            "duration_ms": self.duration_ms
        }


@dataclass
class Trace:
    """
    A trace represents a complete agent execution flow.
    
    Example:
        >>> trace = Trace(
        >>>     id="trace-123",
        >>>     name="agent_run",
        >>>     project="my-app"
        >>> )
        >>> trace.add_span(span)
    """
    id: str
    name: str
    project: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    started_at: datetime = field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    spans: List[Span] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    
    def __init__(self, id: str, name: str, project: str,
                 metadata: Optional[Dict[str, Any]] = None,
                 started_at: Optional[datetime] = None):
        self.id = id
        self.name = name
        self.project = project
        self.metadata = metadata or {}
        self.started_at = started_at or datetime.utcnow()
        self.ended_at = None
        self.spans = []
        self.tags = []
    
    def add_span(self, span: Span):
        """Add a span to this trace."""
        self.spans.append(span)
    
    def end(self):
        """End this trace."""
        self.ended_at = datetime.utcnow()
        # End all open spans
        for span in self.spans:
            if span.ended_at is None:
                span.end()
    
    def add_tag(self, tag: str):
        """Add a tag to this trace."""
        self.tags.append(tag)
    
    @property
    def duration_ms(self) -> Optional[float]:
        """Get total duration in milliseconds."""
        if self.started_at and self.ended_at:
            return (self.ended_at - self.started_at).total_seconds() * 1000
        return None
    
    @property
    def total_tokens(self) -> int:
        """Calculate total tokens from LLM spans."""
        total = 0
        for span in self.spans:
            if span.span_type == SpanType.LLM:
                if span.output_data and "usage" in span.output_data:
                    usage = span.output_data["usage"]
                    total += usage.get("total_tokens", 0)
        return total
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "project": self.project,
            "metadata": self.metadata,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "spans": [s.to_dict() for s in self.spans],
            "tags": self.tags,
            "duration_ms": self.duration_ms,
            "total_tokens": self.total_tokens
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)