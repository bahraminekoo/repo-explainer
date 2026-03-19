# 🚀 Quick Start Guide

Get up and running with GitHub Repository Explainer in minutes!

## Choose Your Setup Method

- **[Local Setup](#local-setup-recommended)** - Best for development and testing
- **[Docker Setup](#docker-setup)** - Best for production and isolated environments

---

## Local Setup (Recommended)

### Prerequisites

- Python 3.11 or higher
- Git
- Ollama (we'll install this)

### Step 1: Install Ollama

```bash
# Linux
curl -fsSL https://ollama.com/install.sh | sh

# macOS
brew install ollama

# Or download from: https://ollama.com/download
```

### Step 2: Start Ollama Service

Open a **new terminal** and keep it running:

```bash
ollama serve
```

### Step 3: Pull Required Models

In **another terminal**:

```bash
ollama pull deepseek-coder
ollama pull nomic-embed-text
```

This will download ~4GB of models. Wait for completion.

### Step 4: Install Python Dependencies

```bash
cd /home/hossein/CascadeProjects/repo-explainer

# Option A: Use Make (recommended)
make install-local

# Option B: Manual setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 5: Test Your Setup

```bash
make test-setup
```

You should see all green checkmarks ✅

### Step 6: Run the Application

#### Web UI (Streamlit)

```bash
# Option A: Use Make
make run-local

# Option B: Manual
source venv/bin/activate
streamlit run src/app.py
```

Then open: **http://localhost:8501**

#### CLI

```bash
# Option A: Use Make
make run-cli ARGS="https://github.com/pallets/flask"

# Option B: Manual
source venv/bin/activate
python src/cli.py https://github.com/pallets/flask
```

### Quick Test

Try analyzing a small repository:

```bash
source venv/bin/activate
python src/cli.py https://github.com/psf/requests --detail concise
```

Output will be saved to `outputs/psf_requests_analysis.md`

---

## Docker Setup

### Prerequisites

- **Docker only** (Docker Compose NOT required!)
- 8GB+ RAM recommended

### Step 1: Check Docker Setup

```bash
cd /home/hossein/CascadeProjects/repo-explainer

# Verify Docker is ready
make docker-check
```

### Step 2: Build and Start Services

```bash
# Build images
make build

# Start all services (app + Ollama) - uses plain Docker commands!
make up
```

This will:
- Create Docker network
- Start Ollama service
- Start the application
- Pull required models automatically
- **No Docker Compose needed!**

### Step 3: Access the Application

- **Web UI**: http://localhost:8501
- **Ollama API**: http://localhost:11434

### Step 4: Use CLI in Docker

```bash
make cli ARGS="https://github.com/pallets/flask"
```

### Docker Commands

```bash
make logs      # View app logs
make logs-ollama  # View Ollama logs
make down      # Stop services
make restart   # Restart everything
make shell     # Access container shell
make clean     # Remove everything
```

---

## Usage Examples

### Web UI Workflow

1. Open http://localhost:8501
2. Enter GitHub URL: `https://github.com/fastapi/fastapi`
3. Select detail level: **detailed** or **concise**
4. Click **Analyze**
5. View results in organized tabs
6. Download Markdown report

### CLI Examples

```bash
# Basic analysis
python src/cli.py https://github.com/django/django

# Concise output
python src/cli.py https://github.com/streamlit/streamlit --detail concise

# Custom output file
python src/cli.py https://github.com/pallets/flask --output my_analysis.md

# Force re-clone (ignore cache)
python src/cli.py https://github.com/fastapi/fastapi --force-reclone
```

### Batch Analysis Script

```bash
#!/bin/bash
source venv/bin/activate

repos=(
    "https://github.com/pallets/flask"
    "https://github.com/django/django"
    "https://github.com/fastapi/fastapi"
)

for repo in "${repos[@]}"; do
    echo "Analyzing $repo..."
    python src/cli.py "$repo" --detail concise
done
```

---

## Troubleshooting

### Issue: "Ollama not available"

**Check if Ollama is running:**
```bash
curl http://localhost:11434/api/tags
```

**If not running:**
```bash
ollama serve
```

### Issue: "Model not found"

**Pull the models:**
```bash
ollama pull deepseek-coder
ollama pull nomic-embed-text
```

### Issue: "Port 8501 already in use"

**Find and kill the process:**
```bash
lsof -i :8501
kill -9 <PID>
```

**Or use a different port:**
```bash
streamlit run src/app.py --server.port 8502
```

### Issue: Import errors

**Ensure venv is activated:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Docker errors

**Good news**: This project doesn't need Docker Compose!

**Just run**:
```bash
make docker-check  # Verify Docker is working
make build         # Build images
make up            # Start services
```

If you get permission errors:
```bash
sudo usermod -aG docker $USER
# Then log out and log back in
```

---

## Recommended Repositories to Try

Start with these well-structured repositories:

- **Python Web**: `https://github.com/pallets/flask`
- **JavaScript**: `https://github.com/facebook/react`
- **TypeScript**: `https://github.com/microsoft/vscode`
- **Go**: `https://github.com/kubernetes/kubernetes`
- **Rust**: `https://github.com/denoland/deno`
- **Full-stack**: `https://github.com/vercel/next.js`
- **AI/ML**: `https://github.com/huggingface/transformers`

---

## Next Steps

1. ✅ Verify setup with `make test-setup`
2. ✅ Test with a small repository first
3. ✅ Explore both Web UI and CLI
4. ✅ Try different detail levels
5. ✅ Check `outputs/` directory for saved reports
6. ✅ Read `TROUBLESHOOTING.md` for advanced issues
7. ✅ Check `examples/example_usage.md` for more examples

---

## Quick Reference

### Make Commands

```bash
# Local Development
make install-local    # Install dependencies
make run-local        # Run web UI
make run-cli          # Run CLI
make test-setup       # Test setup

# Docker
make build           # Build images
make up              # Start services
make down            # Stop services
make logs            # View logs
make clean           # Remove everything
```

### File Locations

- **Configuration**: `config/settings.yaml`
- **Outputs**: `outputs/`
- **Cached repos**: `data/repos/`
- **Indexes**: `data/indexes/`

---

## Getting Help

- Check `TROUBLESHOOTING.md` for common issues
- Review `README.md` for detailed documentation
- Open an issue on GitHub if problems persist

**Happy analyzing! 🎉**
