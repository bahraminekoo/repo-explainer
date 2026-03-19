# Troubleshooting Guide

## Common Issues and Solutions

### 1. Ollama Connection Failed

**Problem**: `Connection refused` or `Ollama not available`

**Solutions**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If using Docker
make down
make up
make logs-ollama

# If running locally
ollama serve
```

### 2. Models Not Found

**Problem**: `Model 'deepseek-coder' not found`

**Solutions**:
```bash
# Pull models manually
make pull-models

# Or directly with Ollama
ollama pull deepseek-coder
ollama pull nomic-embed-text

# In Docker
docker exec ollama ollama pull deepseek-coder
docker exec ollama ollama pull nomic-embed-text
```

### 3. Port Already in Use

**Problem**: `Port 8501 is already allocated`

**Solutions**:
```bash
# Find process using the port
lsof -i :8501
# or
netstat -tulpn | grep 8501

# Kill the process or use different port
make down
# Then edit Makefile to change port 8501 to 8502
```

### 4. Permission Denied Errors

**Problem**: `Permission denied` when accessing files

**Solutions**:
```bash
# Fix ownership
sudo chown -R $USER:$USER data/ outputs/

# Or run with proper permissions
chmod -R 755 data/ outputs/
```

### 5. Out of Memory

**Problem**: System runs out of memory during indexing

**Solutions**:
- Reduce `max_files` in `config/settings.yaml`
- Use `--detail concise` for smaller output
- Increase Docker memory limit in Docker Desktop settings

### 6. Git Clone Fails

**Problem**: `Failed to clone repository`

**Solutions**:
- Check internet connection
- Verify repository URL is correct
- For private repos, set up authentication
- Check repository size (default max: 500MB)

### 7. FAISS Index Errors

**Problem**: `Error loading FAISS index`

**Solutions**:
```bash
# Clear corrupted indexes
rm -rf data/indexes/*

# Force reindex
python src/cli.py <url> --force-reclone
```

### 8. Streamlit Won't Start

**Problem**: Streamlit fails to start

**Solutions**:
```bash
# Check Python version (requires 3.11+)
python --version

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Clear Streamlit cache
rm -rf ~/.streamlit/
```

### 9. Docker Build Fails

**Problem**: Docker build errors

**Solutions**:
```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
make build-force

# Check Docker disk space
docker system df
```

### 10. Slow Performance

**Problem**: Analysis takes too long

**Solutions**:
- Use cached repositories (don't use `--force-reclone`)
- Reduce `max_files` in configuration
- Use `--detail concise`
- Ensure Ollama has sufficient resources
- Check if models are already downloaded

## Environment Variables

If you encounter configuration issues, verify these environment variables:

```bash
# Required for Docker
OLLAMA_HOST=http://ollama:11434

# Required for local
OLLAMA_HOST=http://localhost:11434

# Optional
OLLAMA_MODEL=deepseek-coder
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

## Logs and Debugging

### View Docker Logs
```bash
# All services
make logs

# Specific service
make logs
make logs-ollama
```

### Enable Debug Mode
```bash
# CLI with debug
python src/cli.py <url> --debug

# Check workflow state
# Add print statements in src/graph/workflow.py
```

### Check System Resources
```bash
# Memory usage
docker stats

# Disk usage
df -h
du -sh data/
```

## Getting Help

If issues persist:

1. Check existing GitHub issues
2. Create a new issue with:
   - Error message
   - Steps to reproduce
   - System information (OS, Docker version, Python version)
   - Logs from `make logs` and `make logs-ollama`

## Reset Everything

If all else fails, complete reset:

```bash
# Stop and remove everything
make clean

# Remove all data
rm -rf data/repos/* data/indexes/* outputs/*

# Rebuild and restart
make build
make up
```
