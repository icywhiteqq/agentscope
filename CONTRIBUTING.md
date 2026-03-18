# Contributing to AgentScope

Thanks for your interest in contributing!

## Development Setup

```bash
# Clone the repository
git clone https://github.com/agentscope-team/agentscope.git
cd agentscope

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/
```

## Code Style

We use ruff for linting and black for formatting:

```bash
ruff check .
black .
```

## Submitting a PR

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

---

<p align="center">
  Thank you for contributing! 🕵️‍♂️
</p>