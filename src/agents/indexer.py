import os
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.file_parser import FileParser
from utils.embeddings import EmbeddingManager


class CodeIndexer:
    def __init__(self, llm_provider, config: Dict[str, Any], data_dir: str):
        self.llm_provider = llm_provider
        self.config = config
        self.data_dir = data_dir
        self.indexes_dir = os.path.join(data_dir, 'indexes')
        os.makedirs(self.indexes_dir, exist_ok=True)
        
        self.file_parser = FileParser(
            exclude_patterns=config.get('exclude_patterns', []),
            include_extensions=config.get('include_extensions', [])
        )
        
        self.embedding_manager = EmbeddingManager(
            llm_provider=llm_provider,
            chunk_size=config.get('chunk_size', 1000),
            chunk_overlap=config.get('chunk_overlap', 200)
        )
        
        self.max_files = config.get('max_files', 500)
    
    def get_index_path(self, repo_name: str) -> str:
        safe_name = repo_name.replace('/', '_')
        return os.path.join(self.indexes_dir, safe_name)
    
    def index_repository(self, repo_path: str, repo_name: str, force_reindex: bool = False) -> Dict[str, Any]:
        index_path = self.get_index_path(repo_name)
        
        if os.path.exists(index_path) and not force_reindex:
            try:
                self.embedding_manager.load_index(index_path)
                return {
                    'status': 'loaded',
                    'message': 'Loaded existing index',
                    'index_path': index_path,
                }
            except Exception as e:
                pass
        
        files = self.file_parser.scan_repository(repo_path, max_files=self.max_files)
        
        if not files:
            raise ValueError("No files found to index")
        
        important_files = self.file_parser.identify_important_files(files)
        
        self.embedding_manager.build_index(files)
        
        self.embedding_manager.save_index(index_path)
        
        languages = {}
        for file in files:
            lang = file.get('language', 'Unknown')
            languages[lang] = languages.get(lang, 0) + 1
        
        return {
            'status': 'indexed',
            'message': f'Indexed {len(files)} files',
            'index_path': index_path,
            'total_files': len(files),
            'important_files': len(important_files),
            'languages': languages,
            'files': files,
            'important_files_list': important_files,
        }
    
    def search_code(self, query: str, k: int = 10) -> List[Dict[str, Any]]:
        results = self.embedding_manager.search(query, k=k)
        
        formatted_results = []
        for doc in results:
            formatted_results.append({
                'content': doc.page_content,
                'metadata': doc.metadata,
            })
        
        return formatted_results
    
    def get_relevant_context(self, query: str, k: int = 10) -> str:
        return self.embedding_manager.get_relevant_context(query, k=k)
