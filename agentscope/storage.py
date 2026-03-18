"""
AgentScope Storage Module

Storage backends for traces.
"""

import os
import json
from abc import ABC, abstractmethod
from typing import Optional, List
from pathlib import Path
from datetime import datetime

from .tracing import Trace


class StorageBackend(ABC):
    """Abstract base class for storage backends."""
    
    @abstractmethod
    def save(self, trace: Trace) -> bool:
        """Save a trace to storage."""
        pass
    
    @abstractmethod
    def load(self, trace_id: str) -> Optional[Trace]:
        """Load a trace by ID."""
        pass
    
    @abstractmethod
    def list(self, project: str, limit: int = 100) -> List[Trace]:
        """List traces for a project."""
        pass


class LocalStorage(StorageBackend):
    """
    Local file system storage for traces.
    
    Ideal for development and debugging.
    
    Example:
        >>> storage = LocalStorage("./traces")
        >>> storage.save(trace)
    """
    
    def __init__(self, base_path: str = "./traces"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_trace_path(self, trace_id: str) -> Path:
        """Get the file path for a trace."""
        # Organize by date
        date_str = datetime.now().strftime("%Y-%m-%d")
        project_dir = self.base_path / date_str
        project_dir.mkdir(parents=True, exist_ok=True)
        return project_dir / f"{trace_id}.json"
    
    def save(self, trace: Trace) -> bool:
        """Save a trace to local storage."""
        try:
            trace_path = self._get_trace_path(trace.id)
            with open(trace_path, 'w', encoding='utf-8') as f:
                json.dump(trace.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Failed to save trace: {e}")
            return False
    
    def load(self, trace_id: str) -> Optional[Trace]:
        """Load a trace from local storage."""
        # Try all date directories
        for trace_file in self.base_path.rglob(f"{trace_id}.json"):
            try:
                with open(trace_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return self._dict_to_trace(data)
            except Exception as e:
                print(f"Failed to load trace: {e}")
        return None
    
    def list(self, project: str, limit: int = 100) -> List[Trace]:
        """List traces from local storage."""
        traces = []
        # Search in all date directories
        for trace_file in self.base_path.rglob("*.json"):
            try:
                with open(trace_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if data.get("project") == project:
                    traces.append(self._dict_to_trace(data))
            except Exception:
                continue
        
        # Sort by start time, newest first
        traces.sort(key=lambda t: t.started_at, reverse=True)
        return traces[:limit]
    
    def _dict_to_trace(self, data: dict) -> Trace:
        """Convert dictionary back to Trace object."""
        # Simplified - just return a basic trace
        # In real implementation, would reconstruct full object
        trace = Trace(
            id=data["id"],
            name=data["name"],
            project=data["project"],
            metadata=data.get("metadata", {}),
            started_at=datetime.fromisoformat(data["started_at"]) if data.get("started_at") else None
        )
        return trace


class MemoryStorage(StorageBackend):
    """
    In-memory storage for traces.
    
    Useful for testing and short-lived agents.
    """
    
    def __init__(self):
        self._traces: dict = {}
    
    def save(self, trace: Trace) -> bool:
        """Save a trace to memory."""
        self._traces[trace.id] = trace
        return True
    
    def load(self, trace_id: str) -> Optional[Trace]:
        """Load a trace from memory."""
        return self._traces.get(trace_id)
    
    def list(self, project: str, limit: int = 100) -> List[Trace]:
        """List traces from memory."""
        traces = [t for t in self._traces.values() if t.project == project]
        traces.sort(key=lambda t: t.started_at, reverse=True)
        return traces[:limit]


class TraceStorage:
    """
    Main storage class with backend selection.
    
    Example:
        >>> storage = TraceStorage()  # Uses env to decide backend
        >>> storage = TraceStorage(backend="local", path="./traces")
    """
    
    def __init__(self, backend: Optional[str] = None, **kwargs):
        backend = backend or os.getenv("AGENTSCOPE_STORAGE", "memory")
        
        if backend == "local":
            self._backend = LocalStorage(kwargs.get("path", "./traces"))
        else:
            self._backend = MemoryStorage()
    
    def save(self, trace: Trace) -> bool:
        """Save a trace."""
        return self._backend.save(trace)
    
    def load(self, trace_id: str) -> Optional[Trace]:
        """Load a trace by ID."""
        return self._backend.load(trace_id)
    
    def list(self, project: str, limit: int = 100) -> List[Trace]:
        """List traces for a project."""
        return self._backend.list(project, limit)