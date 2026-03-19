import os
import re
import shutil
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from git import Repo, GitCommandError
from pathlib import Path


class RepositoryCloner:
    def __init__(self, config: Dict[str, Any], data_dir: str):
        self.config = config
        self.data_dir = data_dir
        self.repos_dir = os.path.join(data_dir, 'repos')
        os.makedirs(self.repos_dir, exist_ok=True)
        
        self.clone_depth = config.get('clone_depth', 1)
        self.max_size_mb = config.get('max_size_mb', 500)
        self.cleanup_after_days = config.get('cleanup_after_days', 7)
    
    def parse_github_url(self, url: str) -> Dict[str, str]:
        patterns = [
            r'https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$',
            r'git@github\.com:([^/]+)/([^/]+?)(?:\.git)?$',
            r'github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$',
        ]
        
        for pattern in patterns:
            match = re.match(pattern, url)
            if match:
                owner, repo = match.groups()
                return {
                    'owner': owner,
                    'repo': repo.replace('.git', ''),
                    'full_name': f"{owner}/{repo.replace('.git', '')}",
                    'clone_url': f"https://github.com/{owner}/{repo.replace('.git', '')}.git"
                }
        
        raise ValueError(f"Invalid GitHub URL: {url}")
    
    def get_repo_directory(self, repo_info: Dict[str, str]) -> str:
        safe_name = repo_info['full_name'].replace('/', '_')
        return os.path.join(self.repos_dir, safe_name)
    
    def clone_repository(self, url: str, force_reclone: bool = False) -> Dict[str, Any]:
        repo_info = self.parse_github_url(url)
        repo_dir = self.get_repo_directory(repo_info)
        
        if os.path.exists(repo_dir):
            if force_reclone:
                shutil.rmtree(repo_dir)
            else:
                return {
                    'status': 'cached',
                    'path': repo_dir,
                    'repo_info': repo_info,
                    'message': 'Using cached repository'
                }
        
        try:
            repo = Repo.clone_from(
                repo_info['clone_url'],
                repo_dir,
                depth=self.clone_depth,
                single_branch=True,
            )
            
            repo_size_mb = self._get_directory_size(repo_dir) / (1024 * 1024)
            
            if repo_size_mb > self.max_size_mb:
                shutil.rmtree(repo_dir)
                raise ValueError(f"Repository size ({repo_size_mb:.2f} MB) exceeds maximum allowed size ({self.max_size_mb} MB)")
            
            return {
                'status': 'cloned',
                'path': repo_dir,
                'repo_info': repo_info,
                'size_mb': repo_size_mb,
                'message': f'Successfully cloned repository ({repo_size_mb:.2f} MB)'
            }
        
        except GitCommandError as e:
            if os.path.exists(repo_dir):
                shutil.rmtree(repo_dir)
            raise Exception(f"Failed to clone repository: {str(e)}")
    
    def _get_directory_size(self, path: str) -> int:
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                file_path = os.path.join(dirpath, filename)
                if os.path.exists(file_path):
                    total_size += os.path.getsize(file_path)
        return total_size
    
    def cleanup_old_repos(self):
        if not os.path.exists(self.repos_dir):
            return
        
        cutoff_date = datetime.now() - timedelta(days=self.cleanup_after_days)
        
        for repo_name in os.listdir(self.repos_dir):
            repo_path = os.path.join(self.repos_dir, repo_name)
            
            if not os.path.isdir(repo_path):
                continue
            
            modified_time = datetime.fromtimestamp(os.path.getmtime(repo_path))
            
            if modified_time < cutoff_date:
                try:
                    shutil.rmtree(repo_path)
                except Exception:
                    pass
    
    def get_repository_info(self, repo_path: str) -> Dict[str, Any]:
        try:
            repo = Repo(repo_path)
            
            return {
                'branch': repo.active_branch.name,
                'commit': repo.head.commit.hexsha[:7],
                'commit_message': repo.head.commit.message.strip(),
                'author': str(repo.head.commit.author),
                'commit_date': repo.head.commit.committed_datetime.isoformat(),
            }
        except Exception as e:
            return {'error': str(e)}
