#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from graph.workflow import RepoExplainerWorkflow


console = Console()


def print_banner():
    banner = """
    ╔═══════════════════════════════════════╗
    ║     GitHub Repository Explainer      ║
    ║         Powered by LangGraph          ║
    ╚═══════════════════════════════════════╝
    """
    console.print(banner, style="bold cyan")


def print_result(state):
    if state.get('error'):
        console.print(f"\n[bold red]Error:[/bold red] {state['error']}")
        return
    
    explanation = state.get('explanation', {})
    repo_info = state.get('repo_info', {})
    
    console.print(f"\n[bold green]✓ Analysis Complete![/bold green]")
    console.print(f"Repository: [bold]{repo_info.get('full_name', 'Unknown')}[/bold]\n")
    
    if explanation.get('markdown'):
        md = Markdown(explanation['markdown'])
        console.print(Panel(md, title="Repository Analysis", border_style="green"))
    
    if state.get('output_path'):
        console.print(f"\n[bold cyan]Output saved to:[/bold cyan] {state['output_path']}")


def main():
    parser = argparse.ArgumentParser(
        description='Explain any GitHub repository using AI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://github.com/user/repo
  %(prog)s https://github.com/user/repo --detail concise
  %(prog)s https://github.com/user/repo --force-reclone
  %(prog)s https://github.com/user/repo --output analysis.md
        """
    )
    
    parser.add_argument(
        'url',
        help='GitHub repository URL (e.g., https://github.com/user/repo)'
    )
    
    parser.add_argument(
        '--detail',
        choices=['concise', 'detailed'],
        default='detailed',
        help='Level of detail in the explanation (default: detailed)'
    )
    
    parser.add_argument(
        '--model',
        help='Override the default LLM model'
    )
    
    parser.add_argument(
        '--output',
        help='Output file path (default: outputs/repo_analysis.md)'
    )
    
    parser.add_argument(
        '--force-reclone',
        action='store_true',
        help='Force re-cloning the repository even if cached'
    )
    
    parser.add_argument(
        '--config',
        help='Path to custom configuration file'
    )
    
    parser.add_argument(
        '--no-banner',
        action='store_true',
        help='Suppress the banner'
    )
    
    args = parser.parse_args()
    
    if not args.no_banner:
        print_banner()
    
    try:
        workflow = RepoExplainerWorkflow(config_path=args.config)
        
        console.print(f"\n[bold]Analyzing:[/bold] {args.url}")
        console.print(f"[bold]Detail Level:[/bold] {args.detail}\n")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Starting...", total=None)
            
            final_state = None
            for state_update in workflow.stream(
                args.url,
                force_reclone=args.force_reclone,
                detail_level=args.detail
            ):
                for node_name, state in state_update.items():
                    if state.get('progress'):
                        progress.update(task, description=state['progress'])
                    final_state = state
        
        if final_state:
            print_result(final_state)
            
            if args.output and final_state.get('explanation', {}).get('markdown'):
                with open(args.output, 'w') as f:
                    f.write(final_state['explanation']['markdown'])
                console.print(f"[bold cyan]Custom output saved to:[/bold cyan] {args.output}")
        
        sys.exit(0 if not final_state.get('error') else 1)
    
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(130)
    
    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        if '--debug' in sys.argv:
            raise
        sys.exit(1)


if __name__ == '__main__':
    main()
