# Example Usage

## CLI Examples

### Basic Analysis

```bash
python src/cli.py https://github.com/streamlit/streamlit
```

### Concise Output

```bash
python src/cli.py https://github.com/fastapi/fastapi --detail concise
```

### Force Re-clone

```bash
python src/cli.py https://github.com/django/django --force-reclone
```

### Custom Output File

```bash
python src/cli.py https://github.com/pallets/flask --output flask_analysis.md
```

### Using Docker

```bash
make cli ARGS="https://github.com/psf/requests"
```

## Web UI Examples

1. Start the web interface:
   ```bash
   make up
   # or
   streamlit run src/app.py
   ```

2. Open http://localhost:8501

3. Enter repository URLs like:
   - https://github.com/openai/whisper
   - https://github.com/vercel/next.js
   - https://github.com/golang/go
   - https://github.com/rust-lang/rust

## Python API Usage

```python
from src.graph.workflow import RepoExplainerWorkflow

# Initialize workflow
workflow = RepoExplainerWorkflow()

# Analyze a repository
result = workflow.run(
    github_url="https://github.com/user/repo",
    detail_level="detailed",
    force_reclone=False
)

# Access results
if not result.get('error'):
    explanation = result['explanation']
    print(explanation['markdown'])
```

## Streaming Results

```python
from src.graph.workflow import RepoExplainerWorkflow

workflow = RepoExplainerWorkflow()

for state_update in workflow.stream("https://github.com/user/repo"):
    for node_name, state in state_update.items():
        print(f"Node: {node_name}, Status: {state.get('status')}")
        if state.get('progress'):
            print(f"Progress: {state['progress']}")
```

## Sample Repositories to Try

- **Python Web**: https://github.com/pallets/flask
- **JavaScript Framework**: https://github.com/facebook/react
- **Go Project**: https://github.com/kubernetes/kubernetes
- **Rust Project**: https://github.com/denoland/deno
- **Full-stack**: https://github.com/vercel/next.js
- **AI/ML**: https://github.com/huggingface/transformers
