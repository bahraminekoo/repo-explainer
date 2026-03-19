import os
import json
from typing import Dict, Any, List, Optional


class ArchitectureAnalyzer:
    def __init__(self, llm_provider, indexer):
        self.llm_provider = llm_provider
        self.indexer = indexer
    
    def analyze_repository(self, repo_path: str, index_data: Dict[str, Any]) -> Dict[str, Any]:
        files = index_data.get('files', [])
        important_files = index_data.get('important_files_list', [])
        languages = index_data.get('languages', {})
        
        tech_stack = self._identify_tech_stack(important_files, files)
        
        architecture = self._analyze_architecture(files, important_files, tech_stack)
        
        entry_points = self._identify_entry_points(files)
        
        return {
            'tech_stack': tech_stack,
            'architecture': architecture,
            'entry_points': entry_points,
            'languages': languages,
        }
    
    def _identify_tech_stack(self, important_files: List[Dict[str, Any]], all_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        tech_stack = {
            'languages': set(),
            'frameworks': set(),
            'build_tools': set(),
            'databases': set(),
            'deployment': set(),
            'dependencies': {},
        }
        
        for file in important_files:
            filename = os.path.basename(file['path'])
            content = file.get('content', '')
            
            if filename == 'package.json':
                tech_stack = self._parse_package_json(content, tech_stack)
            elif filename == 'requirements.txt':
                tech_stack = self._parse_requirements_txt(content, tech_stack)
            elif filename == 'setup.py':
                tech_stack['languages'].add('Python')
                tech_stack['build_tools'].add('setuptools')
            elif filename == 'Cargo.toml':
                tech_stack['languages'].add('Rust')
                tech_stack['build_tools'].add('Cargo')
            elif filename == 'go.mod':
                tech_stack['languages'].add('Go')
                tech_stack['build_tools'].add('Go Modules')
            elif filename == 'pom.xml':
                tech_stack['languages'].add('Java')
                tech_stack['build_tools'].add('Maven')
            elif filename == 'build.gradle':
                tech_stack['languages'].add('Java/Kotlin')
                tech_stack['build_tools'].add('Gradle')
            elif filename == 'Dockerfile':
                tech_stack['deployment'].add('Docker')
            elif filename == 'docker-compose.yml':
                tech_stack['deployment'].add('Docker Compose')
            elif filename == 'Makefile':
                tech_stack['build_tools'].add('Make')
            elif filename == 'pyproject.toml':
                tech_stack['languages'].add('Python')
                tech_stack['build_tools'].add('Poetry/PDM')
            elif filename == 'composer.json':
                tech_stack['languages'].add('PHP')
                tech_stack['build_tools'].add('Composer')
            elif filename == 'Gemfile':
                tech_stack['languages'].add('Ruby')
                tech_stack['build_tools'].add('Bundler')
        
        for key in ['languages', 'frameworks', 'build_tools', 'databases', 'deployment']:
            tech_stack[key] = list(tech_stack[key])
        
        return tech_stack
    
    def _parse_package_json(self, content: str, tech_stack: Dict[str, Any]) -> Dict[str, Any]:
        try:
            data = json.loads(content)
            tech_stack['languages'].add('JavaScript/TypeScript')
            
            dependencies = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
            
            framework_indicators = {
                'react': 'React',
                'next': 'Next.js',
                'vue': 'Vue.js',
                'nuxt': 'Nuxt.js',
                'angular': 'Angular',
                'svelte': 'Svelte',
                'express': 'Express.js',
                'fastify': 'Fastify',
                'nestjs': 'NestJS',
                'gatsby': 'Gatsby',
                'remix': 'Remix',
            }
            
            for dep, framework in framework_indicators.items():
                if any(dep in key.lower() for key in dependencies.keys()):
                    tech_stack['frameworks'].add(framework)
            
            build_tools = {
                'webpack': 'Webpack',
                'vite': 'Vite',
                'rollup': 'Rollup',
                'esbuild': 'esbuild',
                'parcel': 'Parcel',
                'turbopack': 'Turbopack',
            }
            
            for tool, name in build_tools.items():
                if any(tool in key.lower() for key in dependencies.keys()):
                    tech_stack['build_tools'].add(name)
            
            tech_stack['dependencies']['npm'] = list(dependencies.keys())[:10]
        
        except:
            pass
        
        return tech_stack
    
    def _parse_requirements_txt(self, content: str, tech_stack: Dict[str, Any]) -> Dict[str, Any]:
        tech_stack['languages'].add('Python')
        
        lines = content.split('\n')
        dependencies = []
        
        framework_indicators = {
            'django': 'Django',
            'flask': 'Flask',
            'fastapi': 'FastAPI',
            'tornado': 'Tornado',
            'pyramid': 'Pyramid',
            'streamlit': 'Streamlit',
            'gradio': 'Gradio',
            'tensorflow': 'TensorFlow',
            'pytorch': 'PyTorch',
            'scikit-learn': 'Scikit-learn',
            'pandas': 'Pandas',
            'numpy': 'NumPy',
        }
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                pkg_name = line.split('==')[0].split('>=')[0].split('<=')[0].strip()
                dependencies.append(pkg_name)
                
                for indicator, framework in framework_indicators.items():
                    if indicator in pkg_name.lower():
                        tech_stack['frameworks'].add(framework)
        
        tech_stack['dependencies']['pip'] = dependencies[:10]
        
        return tech_stack
    
    def _analyze_architecture(self, files: List[Dict[str, Any]], important_files: List[Dict[str, Any]], tech_stack: Dict[str, Any]) -> Dict[str, Any]:
        directory_structure = self._analyze_directory_structure(files)
        
        patterns = []
        
        if any('models' in d for d in directory_structure) and any('views' in d for d in directory_structure):
            patterns.append('MVC (Model-View-Controller)')
        
        if any('api' in d or 'routes' in d for d in directory_structure):
            patterns.append('API-based architecture')
        
        if any('microservice' in d or 'services' in d for d in directory_structure):
            patterns.append('Microservices')
        
        if any('component' in d for d in directory_structure):
            patterns.append('Component-based architecture')
        
        if 'docker-compose.yml' in [os.path.basename(f['path']) for f in important_files]:
            patterns.append('Multi-container application')
        
        context = self._get_architecture_context(files, important_files)
        
        llm_analysis = self._get_llm_architecture_analysis(context, tech_stack, patterns)
        
        return {
            'patterns': patterns,
            'directory_structure': directory_structure[:20],
            'description': llm_analysis,
        }
    
    def _analyze_directory_structure(self, files: List[Dict[str, Any]]) -> List[str]:
        directories = set()
        
        for file in files:
            path_parts = file['path'].split(os.sep)
            for i in range(1, len(path_parts)):
                directories.add(os.sep.join(path_parts[:i]))
        
        return sorted(list(directories))
    
    def _get_architecture_context(self, files: List[Dict[str, Any]], important_files: List[Dict[str, Any]]) -> str:
        context_parts = []
        
        for file in important_files[:5]:
            context_parts.append(f"File: {file['path']}")
            content = file.get('content', '')
            if len(content) > 500:
                content = content[:500] + "..."
            context_parts.append(content)
            context_parts.append("---")
        
        return "\n".join(context_parts)
    
    def _get_llm_architecture_analysis(self, context: str, tech_stack: Dict[str, Any], patterns: List[str]) -> str:
        system_prompt = """You are an expert software architect analyzing a codebase.
Provide a concise description of the architecture based on the provided context."""
        
        prompt = f"""Based on the following information, describe the architecture:

Tech Stack:
- Languages: {', '.join(tech_stack.get('languages', []))}
- Frameworks: {', '.join(tech_stack.get('frameworks', []))}

Detected Patterns: {', '.join(patterns) if patterns else 'None detected'}

Key Files:
{context[:2000]}

Provide a 2-3 sentence description of the overall architecture."""
        
        try:
            response = self.llm_provider.generate(prompt, system_prompt)
            return response.strip()
        except Exception as e:
            return "Architecture analysis unavailable"
    
    def _identify_entry_points(self, files: List[Dict[str, Any]]) -> List[str]:
        entry_point_patterns = [
            'main.py',
            'app.py',
            'index.js',
            'index.ts',
            'server.js',
            'server.ts',
            'main.go',
            'main.rs',
            'Main.java',
            '__init__.py',
        ]
        
        entry_points = []
        
        for file in files:
            filename = os.path.basename(file['path'])
            if filename in entry_point_patterns:
                entry_points.append(file['path'])
        
        return entry_points[:10]
