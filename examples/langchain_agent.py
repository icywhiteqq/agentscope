"""
LangChain Agent Example

Demonstrates how to use AgentScope with LangChain agents.
"""

import os
import time
from datetime import datetime

# LangChain imports
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools import Tool
from langchain.schema import HumanMessage

# AgentScope imports
import agentscope
from agentscope import observe, trace


# Define some tools for the agent
def search_knowledgebase(query: str) -> str:
    """Search the internal knowledge base."""
    # Simulated search
    time.sleep(0.1)
    return f"Found info about: {query}"


def calculate(expression: str) -> str:
    """Calculate a math expression."""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def get_current_time() -> str:
    """Get the current time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# Create LangChain tools
tools = [
    Tool(
        name="search_knowledgebase",
        func=search_knowledgebase,
        description="Search the internal knowledge base for information."
    ),
    Tool(
        name="calculate",
        func=calculate,
        description="Calculate a mathematical expression."
    ),
    Tool(
        name="get_current_time",
        func=get_current_time,
        description="Get the current date and time."
    )
]


@trace
class LangChainAgentWrapper:
    """
    Wrapper for LangChain agents with AgentScope tracing.
    
    This shows how to add observability to existing LangChain agents.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        # Initialize AgentScope
        agentscope.init(
            project="langchain-demo",
            api_key=os.getenv("AGENTSCOPE_API_KEY", "demo")
        )
        
        # Setup LangChain
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self._setup_agent()
    
    def _setup_agent(self):
        """Setup the LangChain agent."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant. Use the tools when needed."),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_functions_agent(
            llm=self.llm,
            tools=tools,
            prompt=prompt
        )
        
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            max_iterations=10
        )
    
    @observe("langchain_agent_run", metadata={"framework": "langchain"})
    def run(self, task: str):
        """
        Run the agent on a task with full observability.
        
        All LangChain internal steps will be traced.
        """
        print(f"\n🤖 Running task: {task}")
        
        with observe("llm_call"):
            response = self.agent_executor.invoke({"input": task})
        
        return response


def main():
    """Run the LangChain example."""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not set. Running in demo mode.")
    
    # Create and run the agent
    wrapper = LangChainAgentWrapper()
    
    # Test tasks
    tasks = [
        "What time is it now?",
        "Calculate 15 * 23 + 7",
        "Tell me about machine learning"
    ]
    
    for task in tasks:
        print("\n" + "=" * 50)
        result = wrapper.run(task)
        print(f"\n📝 Result: {result.get('output', result)}")
        
        # Small delay between tasks
        time.sleep(0.5)
    
    print("\n" + "=" * 50)
    print("✓ LangChain integration demo complete!")
    print("Check the traces directory for detailed traces.")


if __name__ == "__main__":
    main()