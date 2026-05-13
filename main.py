"""
main.py
-------
CLI entry point for the Multi-Agent Research System (MARS).

Supports two modes:
  1. Interactive: run without arguments → prompted for a query.
  2. Argument:    pass the query directly via --query or -q.

Examples:
  python main.py
  python main.py --query "What are the latest breakthroughs in fusion energy?"
  python main.py -q "Impact of AI on the global job market in 2024"
"""

import argparse
import sys

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from crew import ResearchCrew
from utils.logger import get_logger

console = Console()
logger = get_logger(__name__)


BANNER = """
[bold cyan]
╔══════════════════════════════════════════════════════╗
║   🔬  Multi-Agent Research System  (MARS)  v1.0      ║
║   Researcher Agent  +  Writer Agent  →  MD Report    ║
╚══════════════════════════════════════════════════════╝
[/bold cyan]
"""

EXAMPLE_QUERIES = [
    "What are the latest breakthroughs in fusion energy?",
    "How is generative AI changing the software development industry?",
    "What is the current state of quantum computing and its commercial applications?",
    "Analyse the impact of remote work on urban real estate markets post-2020.",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="MARS — Multi-Agent Research System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py\n"
            '  python main.py --query "What is quantum computing?"\n'
            '  python main.py -q "Impact of AI on jobs" --no-banner'
        ),
    )
    parser.add_argument(
        "--query", "-q",
        type=str,
        default=None,
        help="Research query to investigate (skip interactive prompt).",
    )
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Suppress the startup banner (useful for scripting).",
    )
    return parser.parse_args()


def get_query_interactively() -> str:
    """Show example queries and prompt the user for input."""
    console.print("[bold]Example queries:[/]")
    for i, q in enumerate(EXAMPLE_QUERIES, 1):
        console.print(f"  [dim]{i}.[/] {q}")
    console.print()

    query = Prompt.ask("[bold cyan]Enter your research query[/]").strip()
    if not query:
        console.print("[red]Query cannot be empty. Exiting.[/]")
        sys.exit(1)
    return query


def main() -> None:
    args = parse_args()

    if not args.no_banner:
        console.print(BANNER)

    # ── Resolve the query ───────────────────────────────────────────
    query = args.query.strip() if args.query else get_query_interactively()

    console.print(
        Panel(
            f"[bold]Query:[/] {query}",
            title="🔬 Research Brief",
            border_style="cyan",
        )
    )

    # ── Run the pipeline ────────────────────────────────────────────
    try:
        crew = ResearchCrew()
        report = crew.run(query)
    except EnvironmentError as exc:
        # Config validation failure — guide the user to fix it
        console.print(f"\n[bold red]Configuration Error:[/] {exc}")
        console.print(
            "\n[yellow]Fix:[/] Copy [bold].env.example[/] to [bold].env[/] "
            "and set your OPENAI_API_KEY."
        )
        sys.exit(1)
    except RuntimeError as exc:
        console.print(f"\n[bold red]Pipeline Error:[/] {exc}")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Run cancelled by user.[/]")
        sys.exit(0)

    # ── Print a preview ─────────────────────────────────────────────
    preview = report[:800] + "\n\n[…report continues in output file…]" \
        if len(report) > 800 else report

    console.print(
        Panel(
            preview,
            title="📄 Report Preview",
            border_style="green",
        )
    )
    console.print(
        "\n✅ [bold green]Done![/] Full report saved to the [bold]output/[/] directory.\n"
    )


if __name__ == "__main__":
    main()
