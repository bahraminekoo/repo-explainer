from typing import Dict, Any, List, Optional


class ExplanationGenerator:
    def __init__(self, llm_provider, indexer):
        self.llm_provider = llm_provider
        self.indexer = indexer
    
    def generate_explanation(
        self, 
        repo_info: Dict[str, Any],
        analysis: Dict[str, Any],
        detail_level: str = "detailed"
    ) -> Dict[str, Any]:
        
        tech_stack_section = self._generate_tech_stack_section(analysis['tech_stack'], detail_level)
        
        architecture_section = self._generate_architecture_section(analysis['architecture'], detail_level)
        
        important_files_section = self._generate_important_files_section(
            analysis.get('important_files', []),
            detail_level
        )
        
        how_to_run_section = self._generate_how_to_run_section(
            analysis['tech_stack'],
            analysis.get('important_files', []),
            detail_level
        )
        
        potential_issues_section = self._generate_potential_issues_section(
            analysis['tech_stack'],
            detail_level
        )
        
        markdown_output = self._format_as_markdown(
            repo_info,
            tech_stack_section,
            architecture_section,
            important_files_section,
            how_to_run_section,
            potential_issues_section
        )
        
        return {
            'tech_stack': tech_stack_section,
            'architecture': architecture_section,
            'important_files': important_files_section,
            'how_to_run': how_to_run_section,
            'potential_issues': potential_issues_section,
            'markdown': markdown_output,
        }
    
    def _generate_tech_stack_section(self, tech_stack: Dict[str, Any], detail_level: str) -> str:
        sections = []
        
        if tech_stack.get('languages'):
            sections.append(f"**Languages:** {', '.join(tech_stack['languages'])}")
        
        if tech_stack.get('frameworks'):
            sections.append(f"**Frameworks:** {', '.join(tech_stack['frameworks'])}")
        
        if tech_stack.get('build_tools'):
            sections.append(f"**Build Tools:** {', '.join(tech_stack['build_tools'])}")
        
        if tech_stack.get('databases'):
            sections.append(f"**Databases:** {', '.join(tech_stack['databases'])}")
        
        if tech_stack.get('deployment'):
            sections.append(f"**Deployment:** {', '.join(tech_stack['deployment'])}")
        
        if detail_level == "detailed" and tech_stack.get('dependencies'):
            for pkg_manager, deps in tech_stack['dependencies'].items():
                if deps:
                    sections.append(f"**Key {pkg_manager} dependencies:** {', '.join(deps[:5])}")
        
        return "\n".join(sections)
    
    def _generate_architecture_section(self, architecture: Dict[str, Any], detail_level: str) -> str:
        sections = []
        
        if architecture.get('description'):
            sections.append(architecture['description'])
        
        if architecture.get('patterns'):
            sections.append(f"\n**Architectural Patterns:**")
            for pattern in architecture['patterns']:
                sections.append(f"- {pattern}")
        
        if detail_level == "detailed" and architecture.get('directory_structure'):
            sections.append(f"\n**Key Directories:**")
            for directory in architecture['directory_structure'][:10]:
                sections.append(f"- `{directory}`")
        
        return "\n".join(sections)
    
    def _generate_important_files_section(self, important_files: List[Dict[str, Any]], detail_level: str) -> str:
        if not important_files:
            return "No configuration files detected."
        
        sections = []
        
        file_descriptions = {
            'package.json': 'Node.js project configuration and dependencies',
            'requirements.txt': 'Python dependencies',
            'setup.py': 'Python package setup configuration',
            'Cargo.toml': 'Rust project manifest',
            'go.mod': 'Go module dependencies',
            'pom.xml': 'Maven project configuration',
            'build.gradle': 'Gradle build configuration',
            'Dockerfile': 'Docker container configuration',
            'docker-compose.yml': 'Multi-container Docker application',
            'Makefile': 'Build automation',
            'README.md': 'Project documentation',
            'pyproject.toml': 'Python project metadata',
            'composer.json': 'PHP dependencies',
            'Gemfile': 'Ruby dependencies',
            'tsconfig.json': 'TypeScript configuration',
            'next.config.js': 'Next.js configuration',
            'vite.config.js': 'Vite configuration',
        }
        
        for file in important_files[:15]:
            filename = file['path'].split('/')[-1]
            description = file_descriptions.get(filename, 'Configuration file')
            sections.append(f"- **`{file['path']}`**: {description}")
        
        return "\n".join(sections)
    
    def _generate_how_to_run_section(
        self, 
        tech_stack: Dict[str, Any], 
        important_files: List[Dict[str, Any]],
        detail_level: str
    ) -> str:
        
        system_prompt = """You are an expert developer providing setup instructions.
Generate clear, concise instructions for running the project."""
        
        important_file_names = [f['path'].split('/')[-1] for f in important_files]
        
        context = f"""Tech Stack:
- Languages: {', '.join(tech_stack.get('languages', []))}
- Frameworks: {', '.join(tech_stack.get('frameworks', []))}
- Build Tools: {', '.join(tech_stack.get('build_tools', []))}

Configuration Files: {', '.join(important_file_names[:10])}

Generate step-by-step instructions to set up and run this project. Include:
1. Prerequisites
2. Installation steps
3. How to run the application
4. Common commands

Keep it concise and practical."""
        
        try:
            response = self.llm_provider.generate(context, system_prompt)
            return response.strip()
        except Exception as e:
            return self._generate_fallback_instructions(tech_stack, important_file_names)
    
    def _generate_fallback_instructions(self, tech_stack: Dict[str, Any], file_names: List[str]) -> str:
        instructions = []
        
        languages = tech_stack.get('languages', [])
        
        if 'Python' in languages:
            instructions.append("**Python Project:**")
            instructions.append("```bash")
            if 'requirements.txt' in file_names:
                instructions.append("pip install -r requirements.txt")
            elif 'pyproject.toml' in file_names:
                instructions.append("poetry install")
            instructions.append("python main.py  # or python app.py")
            instructions.append("```")
        
        if any(lang in languages for lang in ['JavaScript/TypeScript', 'JavaScript']):
            instructions.append("**Node.js Project:**")
            instructions.append("```bash")
            instructions.append("npm install")
            instructions.append("npm start  # or npm run dev")
            instructions.append("```")
        
        if 'Docker' in tech_stack.get('deployment', []):
            instructions.append("**Docker:**")
            instructions.append("```bash")
            if 'docker-compose.yml' in file_names:
                instructions.append("docker-compose up")
            else:
                instructions.append("docker build -t app .")
                instructions.append("docker run -p 8080:8080 app")
            instructions.append("```")
        
        return "\n".join(instructions) if instructions else "Please refer to README.md for setup instructions."
    
    def _generate_potential_issues_section(self, tech_stack: Dict[str, Any], detail_level: str) -> str:
        
        system_prompt = """You are an expert developer identifying potential issues.
List common problems developers might encounter with this tech stack."""
        
        context = f"""Tech Stack:
- Languages: {', '.join(tech_stack.get('languages', []))}
- Frameworks: {', '.join(tech_stack.get('frameworks', []))}
- Build Tools: {', '.join(tech_stack.get('build_tools', []))}

List 3-5 potential issues or common problems developers might face when setting up or running this project.
Include dependency conflicts, version requirements, environment setup, etc."""
        
        try:
            response = self.llm_provider.generate(context, system_prompt)
            return response.strip()
        except Exception as e:
            return self._generate_fallback_issues(tech_stack)
    
    def _generate_fallback_issues(self, tech_stack: Dict[str, Any]) -> str:
        issues = []
        
        languages = tech_stack.get('languages', [])
        
        if 'Python' in languages:
            issues.append("- **Python version compatibility**: Ensure you're using the correct Python version")
            issues.append("- **Virtual environment**: Consider using venv or conda to avoid dependency conflicts")
        
        if any(lang in languages for lang in ['JavaScript/TypeScript', 'JavaScript']):
            issues.append("- **Node.js version**: Check package.json for required Node.js version")
            issues.append("- **npm vs yarn**: Ensure you're using the correct package manager")
        
        if tech_stack.get('databases'):
            issues.append("- **Database setup**: Ensure database is running and properly configured")
        
        issues.append("- **Environment variables**: Check for required .env file or environment configuration")
        issues.append("- **Port conflicts**: Default ports might be in use by other applications")
        
        return "\n".join(issues)
    
    def _format_as_markdown(
        self,
        repo_info: Dict[str, Any],
        tech_stack: str,
        architecture: str,
        important_files: str,
        how_to_run: str,
        potential_issues: str
    ) -> str:
        
        repo_name = repo_info.get('full_name', 'Repository')
        
        markdown = f"""# {repo_name} - Repository Analysis

## 📚 Tech Stack

{tech_stack}

## 🏗️ Architecture

{architecture}

## 📁 Important Files

{important_files}

## 🚀 How to Run

{how_to_run}

## ⚠️ Potential Issues

{potential_issues}

---
*Generated by repo-explainer*
"""
        
        return markdown
