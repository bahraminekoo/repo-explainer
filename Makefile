.PHONY: help build build-force up down logs shell cli clean restart pull-models install-local run-local run-cli test-setup test docker-check

help:
	@echo "GitHub Repository Explainer - Make Commands"
	@echo ""
	@echo "Docker Commands:"
	@echo "  make build         Build Docker images"
	@echo "  make build-force   Force rebuild (no cache)"
	@echo "  make up            Start all services"
	@echo "  make down          Stop all services"
	@echo "  make logs          View logs"
	@echo "  make shell         Access app container shell"
	@echo "  make cli           Run CLI in container (usage: make cli ARGS='<url>')"
	@echo "  make clean         Remove containers and volumes"
	@echo "  make restart       Restart all services"
	@echo "  make pull-models   Pull required Ollama models"
	@echo ""
	@echo "Local Development Commands:"
	@echo "  make install-local Install Python dependencies"
	@echo "  make run-local     Run Streamlit web UI locally"
	@echo "  make run-cli       Run CLI locally (usage: make run-cli ARGS='<url>')"
	@echo "  make test-setup    Test local setup"
	@echo "  make test          Run basic functionality tests"
	@echo "  make docker-check  Check Docker setup"
	@echo ""

build:
	@echo "Building Docker images..."
	@docker build -t repo-explainer-app -f docker/Dockerfile .
	@docker pull ollama/ollama:latest
	@echo "✅ Images built successfully"

build-force:
	@echo "Force rebuilding Docker images (no cache)..."
	@docker build --no-cache -t repo-explainer-app -f docker/Dockerfile .
	@docker pull ollama/ollama:latest
	@echo "✅ Images built successfully (no cache)"

up:
	@echo "Starting services with Docker (no Docker Compose needed)..."
	@echo "Creating network..."
	@docker network create repo-explainer-network 2>/dev/null || true
	@echo "Starting Ollama service..."
	@docker run -d --name ollama \
		--network repo-explainer-network \
		--network-alias ollama \
		-p 11434:11434 \
		-v ollama_data:/root/.ollama \
		--restart unless-stopped \
		ollama/ollama:latest 2>/dev/null || echo "Ollama container already running"
	@echo "Waiting for Ollama to start..."
	@sleep 5
	@echo "Verifying Ollama is healthy..."
	@docker exec ollama curl -s http://localhost:11434/api/tags > /dev/null || echo "⚠️  Ollama not ready yet"
	@echo "Starting application service..."
	@docker run -d --name repo-explainer-app \
		--network repo-explainer-network \
		-p 8501:8501 \
		-v $(PWD)/data:/app/data \
		-v $(PWD)/outputs:/app/outputs \
		-v $(PWD)/config:/app/config \
		-e OLLAMA_HOST=http://ollama:11434 \
		-e OLLAMA_MODEL=deepseek-coder \
		-e OLLAMA_EMBEDDING_MODEL=nomic-embed-text \
		-e STREAMLIT_SERVER_PORT=8501 \
		-e STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
		--restart unless-stopped \
		repo-explainer-app 2>/dev/null || echo "App container already running"
	@echo "Waiting for services to be healthy..."
	@sleep 5
	@echo "Verifying app can connect to Ollama..."
	@docker exec repo-explainer-app curl -s http://ollama:11434/api/tags > /dev/null && echo "✅ App can connect to Ollama" || echo "⚠️  App cannot connect to Ollama yet"
	@echo "Pulling Ollama models..."
	@make pull-models
	@echo ""
	@echo "✅ Services are running!"
	@echo "Web UI: http://localhost:8501"
	@echo "Ollama API: http://localhost:11434"
	@echo ""
	@echo "To verify connectivity: ./debug_docker.sh"
	@echo "To view logs: make logs"
	@echo "To stop: make down"

down:
	@echo "Stopping services..."
	@docker stop repo-explainer-app ollama 2>/dev/null || true
	@docker rm repo-explainer-app ollama 2>/dev/null || true
	@echo "✅ Services stopped"

logs:
	@echo "=== Application Logs ==="
	@docker logs -f repo-explainer-app 2>/dev/null || echo "App container not running. Start with: make up"

logs-ollama:
	@echo "=== Ollama Logs ==="
	@docker logs -f ollama 2>/dev/null || echo "Ollama container not running. Start with: make up"

shell:
	@docker exec -it repo-explainer-app /bin/bash

cli:
	@docker exec repo-explainer-app python src/cli.py $(ARGS)

clean:
	@echo "Cleaning up containers, volumes, and data..."
	@docker stop repo-explainer-app ollama 2>/dev/null || true
	@docker rm repo-explainer-app ollama 2>/dev/null || true
	@docker network rm repo-explainer-network 2>/dev/null || true
	@docker volume rm ollama_data 2>/dev/null || true
	rm -rf data/repos/* data/indexes/* outputs/*
	@echo "✅ Cleanup complete"

restart:
	@make down
	@sleep 2
	@make up

pull-models:
	@echo "Pulling deepseek-coder model (this may take a few minutes)..."
	@docker exec ollama ollama pull deepseek-coder 2>/dev/null || echo "⚠️  Ollama not ready yet, models will be pulled on first use"
	@echo "Pulling nomic-embed-text model..."
	@docker exec ollama ollama pull nomic-embed-text 2>/dev/null || echo "⚠️  Ollama not ready yet, models will be pulled on first use"
	@echo "✅ Models ready (or will be pulled on first use)"

install-local:
	@echo "Installing dependencies locally..."
	@if [ ! -d "venv" ]; then \
		echo "Creating virtual environment..."; \
		python3 -m venv venv; \
	fi
	@echo "Installing requirements..."
	@. venv/bin/activate && pip install -r requirements.txt || ( \
		echo "❌ Standard installation failed, trying alternative..."; \
		echo "Installing with --no-deps flag..."; \
		. venv/bin/activate && pip install --no-deps --force-reinstall -r requirements.txt || ( \
			echo "❌ Alternative failed, installing key packages individually..."; \
			. venv/bin/activate && pip install streamlit langchain langchain-core langgraph faiss-cpu gitpython pyyaml python-dotenv tiktoken numpy sentence-transformers rich; \
		) \
	)
	@echo "✅ Dependencies installed"
	@echo ""
	@echo "To activate venv: source venv/bin/activate"

run-local:
	@echo "Starting Streamlit app locally..."
	@if [ ! -d "venv" ]; then \
		echo "❌ Virtual environment not found. Run 'make install-local' first."; \
		exit 1; \
	fi
	@echo "Make sure Ollama is running: ollama serve"
	@echo "Make sure models are pulled: ollama pull deepseek-coder && ollama pull nomic-embed-text"
	@echo ""
	@. venv/bin/activate && streamlit run src/app.py

run-cli:
	@if [ ! -d "venv" ]; then \
		echo "❌ Virtual environment not found. Run 'make install-local' first."; \
		exit 1; \
	fi
	@. venv/bin/activate && python src/cli.py $(ARGS)

test-setup:
	@echo "Testing local setup..."
	@echo ""
	@echo "1. Checking Python version..."
	@python3 --version
	@echo ""
	@echo "2. Checking Ollama..."
	@curl -s http://localhost:11434/api/tags > /dev/null 2>&1 && echo "✅ Ollama is running" || echo "❌ Ollama is not running. Start with: ollama serve"
	@echo ""
	@echo "3. Checking virtual environment..."
	@if [ -d "venv" ]; then echo "✅ Virtual environment exists"; else echo "❌ Virtual environment not found. Run: make install-local"; fi
	@echo ""
	@echo "4. Testing configuration..."
	@if [ -d "venv" ]; then \
		. venv/bin/activate && python -c "import yaml; config = yaml.safe_load(open('config/settings.yaml')); print('✅ Configuration loaded successfully')"; \
	fi

test:
	@if [ ! -d "venv" ]; then \
		echo "❌ Virtual environment not found. Run 'make install-local' first."; \
		exit 1; \
	fi
	@echo "Running basic functionality tests..."
	@. venv/bin/activate && python test_basic.py

docker-check:
	@echo "Checking Docker setup..."
	@./check_docker.sh
