from typing import TypedDict, Annotated, Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
import yaml
import os
import sys
from pathlib import Path

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agents.cloner import RepositoryCloner
from agents.indexer import CodeIndexer
from agents.analyzer import ArchitectureAnalyzer
from agents.explainer import ExplanationGenerator
from models.llm_provider import get_llm_provider


class GraphState(TypedDict):
    github_url: str
    force_reclone: bool
    detail_level: str
    repo_info: Dict[str, Any]
    repo_path: str
    index_data: Dict[str, Any]
    analysis: Dict[str, Any]
    explanation: Dict[str, Any]
    error: str
    status: str
    progress: str


class RepoExplainerWorkflow:
    def __init__(self, config_path: str = None):
        if config_path is None:
            base_dir = Path(__file__).parent.parent.parent
            config_path = base_dir / "config" / "settings.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        base_dir = Path(__file__).parent.parent.parent
        self.data_dir = str(base_dir / "data")
        self.outputs_dir = str(base_dir / "outputs")
        os.makedirs(self.outputs_dir, exist_ok=True)
        
        self.llm_provider = get_llm_provider(self.config['llm'])
        
        self.cloner = RepositoryCloner(self.config['repo'], self.data_dir)
        self.indexer = CodeIndexer(self.llm_provider, self.config['indexing'], self.data_dir)
        self.analyzer = ArchitectureAnalyzer(self.llm_provider, self.indexer)
        self.explainer = ExplanationGenerator(self.llm_provider, self.indexer)
        
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(GraphState)
        
        workflow.add_node("clone", self._clone_node)
        workflow.add_node("index", self._index_node)
        workflow.add_node("analyze", self._analyze_node)
        workflow.add_node("explain", self._explain_node)
        
        workflow.set_entry_point("clone")
        
        workflow.add_edge("clone", "index")
        workflow.add_edge("index", "analyze")
        workflow.add_edge("analyze", "explain")
        workflow.add_edge("explain", END)
        
        return workflow.compile()
    
    def _clone_node(self, state: GraphState) -> GraphState:
        try:
            state['progress'] = "Cloning repository..."
            state['status'] = "cloning"
            
            result = self.cloner.clone_repository(
                state['github_url'],
                force_reclone=state.get('force_reclone', False)
            )
            
            state['repo_info'] = result['repo_info']
            state['repo_path'] = result['path']
            state['status'] = "cloned"
            
            return state
        
        except Exception as e:
            state['error'] = f"Clone failed: {str(e)}"
            state['status'] = "error"
            return state
    
    def _index_node(self, state: GraphState) -> GraphState:
        if state.get('error'):
            return state
        
        try:
            state['progress'] = "Indexing repository files..."
            state['status'] = "indexing"
            
            result = self.indexer.index_repository(
                state['repo_path'],
                state['repo_info']['full_name'],
                force_reindex=state.get('force_reclone', False)
            )
            
            state['index_data'] = result
            state['status'] = "indexed"
            
            return state
        
        except Exception as e:
            state['error'] = f"Indexing failed: {str(e)}"
            state['status'] = "error"
            return state
    
    def _analyze_node(self, state: GraphState) -> GraphState:
        if state.get('error'):
            return state
        
        try:
            state['progress'] = "Analyzing architecture..."
            state['status'] = "analyzing"
            
            analysis = self.analyzer.analyze_repository(
                state['repo_path'],
                state['index_data']
            )
            
            analysis['important_files'] = state['index_data'].get('important_files_list', [])
            
            state['analysis'] = analysis
            state['status'] = "analyzed"
            
            return state
        
        except Exception as e:
            state['error'] = f"Analysis failed: {str(e)}"
            state['status'] = "error"
            return state
    
    def _explain_node(self, state: GraphState) -> GraphState:
        if state.get('error'):
            return state
        
        try:
            state['progress'] = "Generating explanation..."
            state['status'] = "explaining"
            
            explanation = self.explainer.generate_explanation(
                state['repo_info'],
                state['analysis'],
                detail_level=state.get('detail_level', 'detailed')
            )
            
            state['explanation'] = explanation
            state['status'] = "completed"
            
            if self.config['output'].get('save_to_file', True):
                self._save_output(state)
            
            return state
        
        except Exception as e:
            state['error'] = f"Explanation generation failed: {str(e)}"
            state['status'] = "error"
            return state
    
    def _save_output(self, state: GraphState):
        repo_name = state['repo_info']['full_name'].replace('/', '_')
        output_path = os.path.join(self.outputs_dir, f"{repo_name}_analysis.md")
        
        with open(output_path, 'w') as f:
            f.write(state['explanation']['markdown'])
        
        state['output_path'] = output_path
    
    def run(self, github_url: str, force_reclone: bool = False, detail_level: str = "detailed") -> Dict[str, Any]:
        initial_state = {
            'github_url': github_url,
            'force_reclone': force_reclone,
            'detail_level': detail_level,
            'status': 'initialized',
            'progress': 'Starting...',
        }
        
        final_state = self.graph.invoke(initial_state)
        
        return final_state
    
    def stream(self, github_url: str, force_reclone: bool = False, detail_level: str = "detailed"):
        initial_state = {
            'github_url': github_url,
            'force_reclone': force_reclone,
            'detail_level': detail_level,
            'status': 'initialized',
            'progress': 'Starting...',
        }
        
        for state in self.graph.stream(initial_state):
            yield state
