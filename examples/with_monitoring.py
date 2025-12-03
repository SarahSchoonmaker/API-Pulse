"""Example showing detailed monitoring and metrics."""

import os
from dotenv import load_dotenv
from api_pulse import GitHubClient, MetricsCollector
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

# Load environment variables
load_dotenv()

console = Console()


def print_metrics_summary(collector: MetricsCollector):
    """Print a beautiful metrics summary using Rich."""
    
    # Create main stats panel
    stats_text = f"""[cyan]Total Requests:[/cyan] [bold]{collector.total_requests}[/bold]
[cyan]Total Errors:[/cyan] [bold]{collector.total_errors}[/bold]
[cyan]Error Rate:[/cyan] [bold]{collector.error_rate:.2f}%[/bold]

[yellow]Response Times[/yellow]
[cyan]Average:[/cyan] {collector.avg_response_time_ms:.1f}ms

[green]Rate Limit[/green]
[cyan]Remaining:[/cyan] {collector.rate_limit_remaining}/{collector._rate_limit_limit}
[cyan]Percentage:[/cyan] {collector.rate_limit_percentage:.1f}%
"""
    
    panel = Panel(
        stats_text,
        title="[bold blue]API Pulse - Metrics Summary[/bold blue]",
        border_style="blue",
        box=box.ROUNDED
    )
    console.print(panel)
    
    # Create endpoint stats table
    if collector._endpoint_stats:
        table = Table(
            title="Endpoint Statistics",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta"
        )
        
        table.add_column("Endpoint", style="cyan")
        table.add_column("Requests", justify="right", style="green")
        table.add_column("Errors", justify="right", style="red")
        table.add_column("Avg (ms)", justify="right", style="yellow")
        table.add_column("Min (ms)", justify="right")
        table.add_column("Max (ms)", justify="right")
        
        for endpoint, stats in collector._endpoint_stats.items():
            # Shorten long endpoints
            display_endpoint = endpoint if len(endpoint) < 40 else endpoint[:37] + "..."
            
            table.add_row(
                display_endpoint,
                str(stats.total_requests),
                str(stats.total_errors),
                f"{stats.avg_duration_ms:.1f}",
                f"{stats.min_duration_ms:.1f}",
                f"{stats.max_duration_ms:.1f}"
            )
        
        console.print(table)


def main():
    token = os.getenv("GITHUB_TOKEN")
    
    if not token:
        console.print("[red]❌ Error: GITHUB_TOKEN not found in .env file[/red]")
        return
    
    # Initialize with metrics collector
    console.print("\n[bold blue]Starting API Pulse with Monitoring[/bold blue]\n")
    
    collector = MetricsCollector()
    client = GitHubClient(token=token, metrics_collector=collector)
    
    try:
        # Make several requests to generate metrics
        repos_to_check = [
            ("octocat", "Hello-World"),
            ("torvalds", "linux"),
            ("python", "cpython"),
            ("microsoft", "vscode"),
            ("facebook", "react"),
        ]
        
        console.print("[cyan]Fetching repository data...[/cyan]\n")
        
        for owner, repo in repos_to_check:
            try:
                data = client.get(f"repos/{owner}/{repo}")
                console.print(f"✅ [green]{owner}/{repo}[/green]: {data['stargazers_count']:,} stars")
            except Exception as e:
                console.print(f"❌ [red]{owner}/{repo}[/red]: {e}")
        
        # Print beautiful metrics summary
        console.print("\n")
        print_metrics_summary(collector)
        
    except Exception as e:
        console.print(f"\n[red]❌ Error: {e}[/red]")
    
    finally:
        client.close()
        console.print("\n[dim]Session closed[/dim]")


if __name__ == "__main__":
    main()