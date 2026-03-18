"""
AgentScope Setup Configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="agentscope",
    version="0.1.0",
    author="AgentScope Team",
    author_email="hello@agentscope.ai",
    description="Observability for AI Agents - Make every agent decision visible",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/agentscope-team/agentscope",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
        "pydantic>=2.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "ruff>=0.1.0",
        ],
        "langchain": [
            "langchain>=0.1.0",
            "langchain-openai>=0.0.2",
        ],
        "autogen": [
            "pyautogen>=0.2.0",
        ],
        "openclaw": [
            "openclaw>=0.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "agentscope=agentscope.cli:main",
        ],
    },
    keywords="ai agents observability monitoring debugging tracing",
)