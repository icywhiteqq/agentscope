"""
AgentScope Core Module

Main entry point for the AgentScope SDK.
"""

import os
import json
from typing import Optional, Dict, Any, Callable
from datetime import datetime
from functools import wraps
import uuid

from .tracing import Trace, Span, SpanType
from .storage import TraceStorage


_initialized: bool = False


def init(project: str, api_key: Optional[str] = None,
         endpoint: Optional[str] = None) -> 'AgentScope':
    """
    Initialize AgentScope.
    
    Example:
        >>> import agentscope
        >>> agentscope.init(project="my-agent")
    """
    return AgentScope.init(project, api_key, endpoint)


class AgentScope:
    """
    Main AgentScope client for agent observability.
    
    Example:
        >>> import agentscope
        >>> agentscope.init(project="my-agent")
        >>> with agentscope.observe("think"):
        >>>     # your agent logic
        >>>     pass
    """
    
    _instance: Optional['AgentScope'] = None
    
    def __init__(self, project: str, api_key: Optional[str] = None, 
                 endpoint: Optional[str] = None):
        self.project = project
        self.api_key = api_key or os.getenv("AGENTSCOPE_API_KEY", "")
        self.endpoint = endpoint or os.getenv("AGENTSCOPE_ENDPOINT", "https://api.agentscope.ai")
        self.storage = TraceStorage()
        self._traces: Dict[str, Trace] = {}
        self._initialized = False
    
    @classmethod
    def get_instance(cls) -> 'AgentScope':
        """Get the singleton instance of AgentScope."""
        if cls._instance is None:
            raise RuntimeError("AgentScope not initialized. Call init() first.")
        return cls._instance
    
    @classmethod
    def init(cls, project: str, api_key: Optional[str] = None,
             endpoint: Optional[str] = None) -> 'AgentScope':
        """
        Initialize AgentScope with your project settings.
        
        Args:
            project: Your project name
            api_key: Your API key from agentscope.ai
            endpoint: Custom API endpoint (optional)
        
        Returns:
            The AgentScope instance
        """
        cls._instance = cls(project, api_key, endpoint)
        cls._initialized = True
        cls._instance._initialized = True  # Also set instance flag
        return cls._instance
    
    def create_trace(self, name: str, metadata: Optional[Dict[str, Any]] = None) -> Trace:
        """Create a new trace for an agent execution."""
        trace = Trace(
            id=str(uuid.uuid4()),
            name=name,
            project=self.project,
            metadata=metadata or {},
            started_at=datetime.utcnow()
        )
        self._traces[trace.id] = trace
        return trace
    
    def get_trace(self, trace_id: str) -> Optional[Trace]:
        """Get a trace by ID."""
        return self._traces.get(trace_id)
    
    def flush(self):
        """Flush all pending traces to storage/backend."""
        for trace in self._traces.values():
            self.storage.save(trace)
        self._traces.clear()


class _ObserveContext:
    """Context manager for observe."""
    
    def __init__(self, name: str, span_type: SpanType, metadata: Optional[Dict[str, Any]], trace: Optional[Trace] = None):
        self.name = name
        self.span_type = span_type
        self.metadata = metadata
        self.trace = trace
        self.span = None
    
    def __enter__(self):
        if AgentScope._initialized:
            instance = AgentScope.get_instance()
            self.trace = instance.create_trace(self.name)
            self.span = Span(name=self.name, trace=self.trace, 
                           span_type=self.span_type, metadata=self.metadata)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.span:
            if exc_type:
                self.span.set_status("error", str(exc_val))
            else:
                self.span.set_status("ok")
            self.span.end()
            # Save trace to storage
            if self.trace:
                instance = AgentScope.get_instance()
                instance._traces[self.trace.id] = self.trace
        return False


def observe(name: str, span_type: SpanType = SpanType.INTERNAL,
            metadata: Optional[Dict[str, Any]] = None):
    """
    Decorator/context manager to observe an agent's execution.
    
    Can be used as a decorator or context manager:
    
    As decorator:
        >>> @observe("think")
        >>> def think():
        >>>     pass
    
    As context manager:
        >>> with observe("execute"):
        >>>     # your code
        >>>     pass
    """
    # Check if used as decorator (has func wrapped) or context manager
    # This is a simplified check - if called with just name, returns context manager
    # If used as decorator, it will be called with a function
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            instance = AgentScope.get_instance()
            if not instance._initialized:
                return func(*args, **kwargs)
            
            trace = instance.create_trace(name)
            
            with Span(name=name, trace=trace, span_type=span_type, metadata=metadata) as span:
                try:
                    result = func(*args, **kwargs)
                    span.set_status("ok")
                    return result
                except Exception as e:
                    span.set_status("error", str(e))
                    raise
        
        return wrapper
    
    # Return a context manager-like object
    return _ObserveContext(name, span_type, metadata)


def trace(cls: type) -> type:
    """
    Decorator to wrap a class (agent) with observability.
    
    Example:
        >>> @trace
        >>> class MyAgent:
        >>>     def run(self, task):
        >>>         pass
    """
    original_init = cls.__init__
    original_run = getattr(cls, 'run', None)
    
    @wraps(original_init)
    def new_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        instance = AgentScope.get_instance()
        if instance._initialized:
            if not hasattr(self, '_trace_id'):
                self._trace_id = str(uuid.uuid4())
            if not hasattr(self, '_trace'):
                self._trace = instance.create_trace(cls.__name__)
    
    def new_run(self, *args, **kwargs):
        instance = AgentScope.get_instance()
        if instance._initialized and hasattr(self, '_trace'):
            with Span(name="agent_run", trace=self._trace, span_type=SpanType.AGENT) as span:
                try:
                    result = original_run(self, *args, **kwargs)
                    span.set_status("ok")
                    return result
                except Exception as e:
                    span.set_status("error", str(e))
                    raise
        elif original_run:
            return original_run(self, *args, **kwargs)
    
    cls.__init__ = new_init
    cls.run = new_run
    return cls