"""
Simple Agent Example

Demonstrates how to use AgentScope with a basic agent.
"""

import time
import agentscope
from agentscope import observe, trace, AgentScope


@trace
class SimpleAgent:
    """A simple agent that demonstrates tracing."""
    
    def __init__(self, name: str = "Assistant"):
        self.name = name
    
    def run(self, task: str):
        """Run the agent on a task."""
        print(f"[{self.name}] Processing: {task}")
        
        # Step 1: Understand the task
        with observe("understand_task"):
            time.sleep(0.1)  # Simulate thinking
            understanding = self._understand(task)
        
        # Step 2: Execute
        with observe("execute"):
            time.sleep(0.1)  # Simulate execution
            result = self._execute(understanding)
        
        return result
    
    def _understand(self, task: str):
        """Understand the task."""
        # In real implementation, would use LLM
        return {"task": task, "type": "general"}
    
    def _execute(self, understanding: dict):
        """Execute the task."""
        # In real implementation, would use tools
        return {"status": "success", "result": f"Done: {understanding['task']}"}


def main():
    # Initialize AgentScope with local storage
    import os
    os.environ["AGENTSCOPE_STORAGE"] = "local"
    
    agentscope.init(
        project="demo-agent",
        api_key="demo-key"  # Replace with real key
    )
    
    print("=" * 50)
    print("AgentScope Demo - Simple Agent")
    print("=" * 50)
    
    # Create and run agent
    agent = SimpleAgent("DemoBot")
    result = agent.run("What's the weather like?")
    
    print(f"\nResult: {result}")
    
    # Flush traces to storage
    instance = AgentScope.get_instance()
    instance.flush()
    
    print("\n✓ Trace saved! Check the traces directory.")
    
    # List traces
    storage = instance.storage
    traces = storage.list("demo-agent")
    print(f"\nTotal traces: {len(traces)}")


if __name__ == "__main__":
    main()