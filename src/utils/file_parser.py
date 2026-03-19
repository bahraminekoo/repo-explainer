import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import fnmatch


class FileParser:
    def __init__(self, exclude_patterns: List[str], include_extensions: List[str]):
        self.exclude_patterns = exclude_patterns
        self.include_extensions = include_extensions
    
    def should_include_file(self, file_path: str, repo_root: str) -> bool:
        rel_path = os.path.relpath(file_path, repo_root)
        
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(file_path, pattern):
                return False
        
        ext = Path(file_path).suffix
        if ext and ext not in self.include_extensions:
            return False
        
        try:
            file_size = os.path.getsize(file_path)
            if file_size > 1_000_000:
                return False
        except:
            return False
        
        return True
    
    def is_text_file(self, file_path: str) -> bool:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                f.read(1024)
            return True
        except:
            return False
    
    def read_file_content(self, file_path: str) -> Optional[str]:
        if not self.is_text_file(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception as e:
            return None
    
    def get_file_metadata(self, file_path: str, repo_root: str) -> Dict[str, Any]:
        rel_path = os.path.relpath(file_path, repo_root)
        ext = Path(file_path).suffix
        
        metadata = {
            'path': rel_path,
            'full_path': file_path,
            'extension': ext,
            'size': os.path.getsize(file_path),
            'language': self._detect_language(ext),
        }
        
        return metadata
    
    def _detect_language(self, extension: str) -> str:
        language_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.jsx': 'JavaScript',
            '.ts': 'TypeScript',
            '.tsx': 'TypeScript',
            '.java': 'Java',
            '.go': 'Go',
            '.rs': 'Rust',
            '.c': 'C',
            '.cpp': 'C++',
            '.h': 'C/C++',
            '.hpp': 'C++',
            '.cs': 'C#',
            '.rb': 'Ruby',
            '.php': 'PHP',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
            '.scala': 'Scala',
            '.md': 'Markdown',
            '.yaml': 'YAML',
            '.yml': 'YAML',
            '.json': 'JSON',
            '.toml': 'TOML',
            '.xml': 'XML',
            '.sql': 'SQL',
            '.sh': 'Shell',
            '.bash': 'Shell',
            '.dockerfile': 'Docker',
        }
        return language_map.get(extension.lower(), 'Unknown')
    
    def scan_repository(self, repo_path: str, max_files: int = 500) -> List[Dict[str, Any]]:
        files = []
        
        for root, dirs, filenames in os.walk(repo_path):
            dirs[:] = [d for d in dirs if not any(
                fnmatch.fnmatch(os.path.join(root, d), pattern) 
                for pattern in self.exclude_patterns
            )]
            
            for filename in filenames:
                if len(files) >= max_files:
                    break
                
                file_path = os.path.join(root, filename)
                
                if self.should_include_file(file_path, repo_path):
                    metadata = self.get_file_metadata(file_path, repo_path)
                    content = self.read_file_content(file_path)
                    
                    if content:
                        metadata['content'] = content
                        files.append(metadata)
            
            if len(files) >= max_files:
                break
        
        return files
    
    def identify_important_files(self, files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        important_patterns = [
            'README.md',
            'package.json',
            'requirements.txt',
            'setup.py',
            'Cargo.toml',
            'go.mod',
            'pom.xml',
            'build.gradle',
            'Dockerfile',
            'docker-compose.yml',
            'Makefile',
            '.gitignore',
            'tsconfig.json',
            'next.config.js',
            'vite.config.js',
            'webpack.config.js',
            'pyproject.toml',
            'composer.json',
            'Gemfile',
        ]
        
        important_files = []
        for file in files:
            filename = os.path.basename(file['path'])
            if any(fnmatch.fnmatch(filename, pattern) for pattern in important_patterns):
                important_files.append(file)
        
        return important_files
