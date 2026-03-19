import streamlit as st
import os
import sys
from pathlib import Path
import time
from datetime import datetime

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from graph.workflow import RepoExplainerWorkflow


st.set_page_config(
    page_title="GitHub Repository Explainer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_session_state():
    if 'history' not in st.session_state:
        st.session_state.history = []
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None
    if 'workflow' not in st.session_state:
        st.session_state.workflow = RepoExplainerWorkflow()


def add_to_history(url, result, detail_level):
    st.session_state.history.insert(0, {
        'url': url,
        'result': result,
        'detail_level': detail_level,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    if len(st.session_state.history) > 10:
        st.session_state.history = st.session_state.history[:10]


def main():
    init_session_state()
    
    st.title("🔍 GitHub Repository Explainer")
    st.markdown("**Analyze any GitHub repository with AI-powered insights**")
    
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        detail_level = st.selectbox(
            "Detail Level",
            ["detailed", "concise"],
            help="Choose the level of detail in the analysis"
        )
        
        force_reclone = st.checkbox(
            "Force Re-clone",
            help="Re-clone the repository even if it's cached"
        )
        
        st.divider()
        
        st.header("📚 History")
        if st.session_state.history:
            for i, item in enumerate(st.session_state.history):
                with st.expander(f"{item['url'].split('/')[-1]} - {item['timestamp']}"):
                    st.caption(f"URL: {item['url']}")
                    st.caption(f"Detail: {item['detail_level']}")
                    if st.button(f"Load", key=f"load_{i}"):
                        st.session_state.current_result = item['result']
                        st.rerun()
        else:
            st.info("No analysis history yet")
        
        st.divider()
        
        st.header("ℹ️ About")
        st.markdown("""
        This tool uses:
        - **LangGraph** for workflow orchestration
        - **Ollama** for local LLM inference
        - **FAISS** for semantic code search
        
        Analyzes:
        - Tech stack
        - Architecture patterns
        - Important files
        - Setup instructions
        - Potential issues
        """)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        github_url = st.text_input(
            "GitHub Repository URL",
            placeholder="https://github.com/username/repository",
            help="Enter the full GitHub repository URL"
        )
    
    with col2:
        st.write("")
        st.write("")
        analyze_button = st.button("🚀 Analyze", type="primary", use_container_width=True)
    
    if analyze_button and github_url:
        if not github_url.strip():
            st.error("Please enter a valid GitHub URL")
            return
        
        progress_container = st.container()
        result_container = st.container()
        
        with progress_container:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                workflow = st.session_state.workflow
                
                status_text.text("🔄 Starting analysis...")
                progress_bar.progress(10)
                
                final_state = None
                progress_steps = {
                    'cloning': 25,
                    'indexing': 50,
                    'analyzing': 75,
                    'explaining': 90,
                    'completed': 100
                }
                
                for state_update in workflow.stream(
                    github_url,
                    force_reclone=force_reclone,
                    detail_level=detail_level
                ):
                    for node_name, state in state_update.items():
                        if state.get('progress'):
                            status_text.text(f"🔄 {state['progress']}")
                        
                        current_status = state.get('status', '')
                        if current_status in progress_steps:
                            progress_bar.progress(progress_steps[current_status])
                        
                        final_state = state
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis complete!")
                time.sleep(0.5)
                
                progress_container.empty()
                
                if final_state and not final_state.get('error'):
                    st.session_state.current_result = final_state
                    add_to_history(github_url, final_state, detail_level)
                    st.rerun()
                elif final_state and final_state.get('error'):
                    st.error(f"Analysis failed: {final_state['error']}")
            
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                progress_container.empty()
    
    if st.session_state.current_result:
        result = st.session_state.current_result
        explanation = result.get('explanation', {})
        repo_info = result.get('repo_info', {})
        
        st.success(f"✅ Analysis complete for **{repo_info.get('full_name', 'Repository')}**")
        
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📚 Tech Stack",
            "🏗️ Architecture",
            "📁 Important Files",
            "🚀 How to Run",
            "⚠️ Potential Issues"
        ])
        
        with tab1:
            st.markdown("### Tech Stack")
            st.markdown(explanation.get('tech_stack', 'No tech stack information available'))
        
        with tab2:
            st.markdown("### Architecture")
            st.markdown(explanation.get('architecture', 'No architecture information available'))
        
        with tab3:
            st.markdown("### Important Files")
            st.markdown(explanation.get('important_files', 'No important files identified'))
        
        with tab4:
            st.markdown("### How to Run")
            st.markdown(explanation.get('how_to_run', 'No setup instructions available'))
        
        with tab5:
            st.markdown("### Potential Issues")
            st.markdown(explanation.get('potential_issues', 'No potential issues identified'))
        
        st.divider()
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            if explanation.get('markdown'):
                st.download_button(
                    label="📥 Download Full Report (Markdown)",
                    data=explanation['markdown'],
                    file_name=f"{repo_info.get('full_name', 'repo').replace('/', '_')}_analysis.md",
                    mime="text/markdown",
                    use_container_width=True
                )
        
        with col2:
            if st.button("🔄 Analyze Another Repository", use_container_width=True):
                st.session_state.current_result = None
                st.rerun()
        
        with st.expander("📊 Analysis Details"):
            index_data = result.get('index_data', {})
            st.metric("Files Analyzed", index_data.get('total_files', 0))
            st.metric("Important Files", index_data.get('important_files', 0))
            
            languages = index_data.get('languages', {})
            if languages:
                st.markdown("**Languages Detected:**")
                for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
                    st.text(f"  • {lang}: {count} files")


if __name__ == "__main__":
    main()
