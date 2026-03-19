# 🔍 GitHub Repository Explainer

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2.16-green.svg)
![Ollama](https://img.shields.io/badge/Ollama-Local-orange.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)
![FAISS](https://img.shields.io/badge/FAISS-Vector%20Search-purple.svg)

> **AI-powered repository analysis with local LLMs** - An intelligent tool that analyzes any GitHub repository and generates comprehensive explanations including tech stack, architecture, important files, setup instructions, and potential issues.

## ✨ Features

- 🤖 **AI-Powered Analysis**: Uses LangGraph workflow orchestration with local Ollama models
- 🔍 **Semantic Code Search**: FAISS-powered vector search for accurate context retrieval
- 📊 **Comprehensive Reports**: Tech stack, architecture, important files, setup guide, and issue detection
- 🎨 **Dual Interface**: Both CLI and beautiful Streamlit web UI
- 🐳 **Flexible Deployment**: Docker setup (no Docker Compose needed!) or local development
- 🔌 **Smart LLM Support**: Local Ollama with easy API switching for OpenAI/Anthropic/Google
- 💾 **Intelligent Caching**: Reuses cloned repos and indexes for faster re-analysis
- 📝 **Markdown Export**: Download analysis reports in Markdown format

## 🛠️ Tech Stack

- **AI Framework**: LangGraph for workflow orchestration
- **LLM**: Ollama with deepseek-coder and mxbai-embed-large
- **Vector Search**: FAISS for semantic code indexing
- **Web UI**: Streamlit for interactive interface
- **Containerization**: Docker (plain Docker, no Compose dependency)
- **Language**: Python 3.11+

## 🚀 Quick Start

### Option 1: Docker (Recommended)
```bash
# Check Docker setup
make docker-check

# Build and start services
make build
make up

# Access web UI
open http://localhost:8501
```

### Option 2: Local Development
```bash
# Install dependencies
make install-local

# Start Ollama
ollama serve
ollama pull deepseek-coder
ollama pull mxbai-embed-large

# Run application
make run-local
```

## 📸 Demo

![Demo Screenshot](assets/demo.gif)

## 🎯 Example Usage

### Web Interface
1. Open http://localhost:8501
2. Enter a GitHub repository URL (e.g., `https://github.com/pallets/flask`)
3. Choose detail level (concise/detailed)
4. Click "Analyze" and view results

### Command Line
```bash
# Analyze a repository
make run-cli ARGS="https://github.com/pallets/flask"

# View results
cat outputs/flask_analysis.md
```

## 📖 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Detailed setup instructions
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions
- **[examples/example_usage.md](examples/example_usage.md)** - Usage examples

## 🧪 Testing

```bash
# Test basic functionality
make test

# Verify setup
make test-setup

# Check Docker setup
make docker-check
```

## 🏗️ Project Architecture

```
repo-explainer/
├── src/
│   ├── agents/          # Specialized AI agents
│   │   ├── cloner.py    # Repository cloning
│   │   ├── indexer.py   # Code indexing with FAISS
│   │   ├── analyzer.py  # Architecture analysis
│   │   └── explainer.py # Explanation generation
│   ├── graph/
│   │   └── workflow.py  # LangGraph workflow orchestration
│   ├── models/
│   │   └── llm_provider.py  # LLM abstraction layer
│   ├── utils/
│   │   ├── file_parser.py   # File parsing utilities
│   │   └── embeddings.py    # FAISS management
│   ├── app.py           # Streamlit web UI
│   └── cli.py           # Command-line interface
├── config/
│   └── settings.yaml    # Configuration
├── docker/
│   └── Dockerfile       # Container definition
├── Makefile             # Build and deployment commands
└── requirements.txt     # Python dependencies
```

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## 🌟 Key Achievements

- ✅ Local-first development with Ollama integration
- ✅ Modular agent-based architecture
- ✅ Comprehensive error handling and troubleshooting
- ✅ Production-ready with Docker and local deployment options

## 🔗 Topics

`ai` `langgraph` `ollama` `repository-analysis` `python` `docker` `streamlit` `faiss` `code-analysis` `portfolio-project`

---

**Built with ❤️ for the developer community**
