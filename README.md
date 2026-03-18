# 🕵️‍♂️ AgentScope

<p align="center">
  <img src="https://img.shields.io/github/stars/agentscope-team/agentscope?style=flat&color=ff6b6b" alt="stars">
  <img src="https://img.shields.io/github/license/agentscope-team/agentscope" alt="license">
  <img src="https://img.shields.io/python-version/agentscope?logo=python" alt="python">
  <img src="https://img.shields.io/badge/langchain-openai-autogen-ready-ff6b6b" alt="frameworks">
</p>

> **Every agent decision, visible.**

AgentScope is an observability platform for AI agents. Make your agent's thinking process, decision paths, and tool calls as transparent as debugging a backend service.

## ✨ Features

- 🧠 **Thought Tracing** — Record every step of agent's reasoning in real-time
- 🔍 **Decision Visualization** — See why the agent chose option A over B
- 📊 **Performance Monitoring** — Latency, token usage, tool call statistics
- 🐛 **Debug Mode** — Like Chrome DevTools for your agents
- 🚨 **Anomaly Detection** — Get alerted when agents go off track
- 🔌 **Framework Agnostic** — Works with LangChain, AutoGen, OpenClaw, CrewAI, and more

## 📖 Documentation

Full documentation available at [docs.agentscope.ai](https://docs.agentscope.ai)

## 🚀 Quick Start

```python
from agentscope import observe, trace

# Wrap your agent with AgentScope
@trace
class MyAgent:
    def run(self, task):
        with observe("analyze_task"):
            # Your agent logic here
            pass
        
        with observe("execute_action"):
            # More logic
            pass

# Initialize the observer
import agentscope
agentscope.init(
    project="my-agent-app",
    api_key="your-api-key"  # Get from agentscope.ai
)

agent = MyAgent()
result = agent.run("Summarize the latest tech news")
```

## 🎯 Use Cases

- **Debugging** — Understand why your agent made a wrong decision
- **Optimization** — Find bottlenecks in agent workflows
- **Compliance** — Audit agent decisions for regulatory requirements
- **Collaboration** — Share agent execution traces with your team

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AgentScope Cloud                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Storage  │  │  UI/Dash │  │  Alerts  │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ HTTPS/WebSocket
                          │
┌─────────────────────────────────────────────────────────┐
│                    Your Agent Code                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ LangChain   │  │  AutoGen    │  │  OpenClaw   │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
│                    ┌──────────────────┐                 │
│                    │  AgentScope SDK  │                 │
│                    └──────────────────┘                 │
└─────────────────────────────────────────────────────────┘
```

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md).

## 📝 License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  Made with ❤️ by developers, for developers
</p>