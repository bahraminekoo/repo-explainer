#!/usr/bin/env python3
"""
Basic functionality tests for repo-explainer
Run this to verify your setup is working correctly
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all required packages can be imported"""
    print("Testing imports...")
    try:
        import yaml
        import git
        import streamlit
        import langchain
        import langgraph
        import faiss
        from rich.console import Console
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("\nTesting configuration...")
    try:
        import yaml
        config_path = Path(__file__).parent / "config" / "settings.yaml"
        with open(config_path) as f:
            config = yaml.safe_load(f)
        
        assert 'llm' in config
        assert 'indexing' in config
        assert 'output' in config
        
        print(f"✅ Configuration loaded successfully")
        print(f"   Provider: {config['llm']['provider']}")
        print(f"   Model: {config['llm']['model']}")
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_url_parsing():
    """Test GitHub URL parsing"""
    print("\nTesting URL parsing...")
    try:
        from src.agents.cloner import RepositoryCloner
        import tempfile
        
        with tempfile.TemporaryDirectory() as temp_dir:
            config = {'clone_depth': 1, 'max_size_mb': 500, 'cleanup_after_days': 7}
            cloner = RepositoryCloner(config, temp_dir)
            
            test_urls = [
                ('https://github.com/user/repo', 'user/repo'),
                ('https://github.com/user/repo.git', 'user/repo'),
                ('git@github.com:user/repo.git', 'user/repo'),
            ]
            
            for url, expected in test_urls:
                result = cloner.parse_github_url(url)
                assert result['full_name'] == expected, f"Expected {expected}, got {result['full_name']}"
                print(f"   ✅ {url} -> {result['full_name']}")
        
        print("✅ URL parsing tests passed")
        return True
    except Exception as e:
        print(f"❌ URL parsing test failed: {e}")
        return False

def test_file_parser():
    """Test file parser"""
    print("\nTesting file parser...")
    try:
        from src.utils.file_parser import FileParser
        
        parser = FileParser(
            exclude_patterns=['node_modules/**', '.git/**'],
            include_extensions=['.py', '.js', '.md']
        )
        
        assert parser._detect_language('.py') == 'Python'
        assert parser._detect_language('.js') == 'JavaScript'
        assert parser._detect_language('.md') == 'Markdown'
        
        print("✅ File parser tests passed")
        return True
    except Exception as e:
        print(f"❌ File parser test failed: {e}")
        return False

def test_ollama_connection():
    """Test Ollama connection"""
    print("\nTesting Ollama connection...")
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [m['name'] for m in data.get('models', [])]
            print(f"✅ Ollama is running")
            print(f"   Available models: {', '.join(models) if models else 'None'}")
            
            if 'deepseek-coder' not in str(models):
                print("   ⚠️  deepseek-coder model not found. Run: ollama pull deepseek-coder")
            if 'nomic-embed-text' not in str(models):
                print("   ⚠️  nomic-embed-text model not found. Run: ollama pull nomic-embed-text")
            
            return True
        else:
            print(f"❌ Ollama returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")
        print("   Make sure Ollama is running: ollama serve")
        return False

def main():
    print("=" * 60)
    print("  GitHub Repository Explainer - Basic Tests")
    print("=" * 60)
    print()
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("URL Parsing", test_url_parsing()))
    results.append(("File Parser", test_file_parser()))
    results.append(("Ollama Connection", test_ollama_connection()))
    
    print()
    print("=" * 60)
    print("  Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status:10} {name}")
    
    print()
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("🎉 All tests passed! Your setup is ready.")
        print()
        print("Next steps:")
        print("  1. Run the web UI: make run-local")
        print("  2. Or use CLI: python src/cli.py https://github.com/pallets/flask")
        return 0
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print()
        print("Common fixes:")
        print("  - Install dependencies: make install-local")
        print("  - Start Ollama: ollama serve")
        print("  - Pull models: ollama pull deepseek-coder && ollama pull nomic-embed-text")
        return 1

if __name__ == '__main__':
    sys.exit(main())
