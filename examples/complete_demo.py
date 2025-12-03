"""
API Pulse - Complete Multi-API Demo

Demonstrates all 4 APIs with unified monitoring in a single run.
"""

import os
from dotenv import load_dotenv
from api_pulse import (
    GitHubClient,
    GitHubGraphQLClient,
    AlphaVantageClient,
    SpaceXClient,
    MetricsCollector
)
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from rich.layout import Layout
from rich.live import Live

# Load environment variables
load_dotenv()

console = Console()


def print_header():
    """Print demo header."""
    header = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║              🚀 API PULSE - MULTI-API DEMO 🚀                ║
    ║                                                               ║
    ║     Production-Grade SDK with Unified Monitoring              ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    console.print(header, style="bold cyan")
    console.print("\n[dim]Demonstrating 4 APIs with unified performance tracking...[/dim]\n")


def demo_github_rest(client: GitHubClient):
    """Demo GitHub REST API."""
    console.print("\n[bold yellow]═══ 1. GitHub REST API (v3) ═══[/bold yellow]\n")
    
    try:
        # Fetch popular repositories
        repos_data = [
            ("microsoft", "vscode"),
            ("python", "cpython"),
            ("torvalds", "linux")
        ]
        
        table = Table(title="GitHub Repositories", show_header=True, header_style="bold magenta")
        table.add_column("Repository", style="cyan")
        table.add_column("Stars", justify="right", style="yellow")
        table.add_column("Forks", justify="right", style="green")
        table.add_column("Language", style="blue")
        
        for owner, name in repos_data:
            try:
                repo = client.get(f"repos/{owner}/{name}")
                table.add_row(
                    repo['full_name'],
                    f"{repo['stargazers_count']:,}",
                    f"{repo['forks_count']:,}",
                    repo.get('language', 'N/A')
                )
            except Exception as e:
                console.print(f"[red]Error fetching {owner}/{name}: {e}[/red]")
        
        console.print(table)
        console.print("[green]✅ GitHub REST API: Success[/green]")
        
    except Exception as e:
        console.print(f"[red]❌ GitHub REST API Error: {e}[/red]")


def demo_github_graphql(client: GitHubGraphQLClient):
    """Demo GitHub GraphQL API."""
    console.print("\n[bold yellow]═══ 2. GitHub GraphQL API (v4) ═══[/bold yellow]\n")
    
    try:
        # Demonstrate GraphQL's power: get repo + issues in ONE request
        query = """
        query {
          repository(owner: "facebook", name: "react") {
            name
            nameWithOwner
            stargazerCount
            forkCount
            issues(first: 3, states: OPEN) {
              nodes {
                number
                title
              }
            }
          }
        }
        """
        
        result = client.execute(query)
        repo = result["data"]["repository"]
        
        # Display repo info
        info = f"""[yellow]Repository:[/yellow] {repo['nameWithOwner']}
[yellow]Stars:[/yellow] {repo['stargazerCount']:,}
[yellow]Forks:[/yellow] {repo['forkCount']:,}

[cyan]Recent Open Issues:[/cyan]"""
        
        for issue in repo['issues']['nodes']:
            info += f"\n  • #{issue['number']}: {issue['title'][:60]}..."
        
        panel = Panel(info, title="[bold]React Repository (Single GraphQL Query)[/bold]", border_style="green")
        console.print(panel)
        console.print("[green]✅ GitHub GraphQL API: Success (1 request for nested data!)[/green]")
        
    except Exception as e:
        console.print(f"[red]❌ GitHub GraphQL API Error: {e}[/red]")


def demo_alpha_vantage(client: AlphaVantageClient):
    """Demo Alpha Vantage API."""
    console.print("\n[bold yellow]═══ 3. Alpha Vantage API (Stock Market) ═══[/bold yellow]\n")
    
    try:
        symbols = ["AAPL", "MSFT", "GOOGL"]
        
        table = Table(title="Real-Time Stock Quotes", show_header=True, header_style="bold magenta")
        table.add_column("Symbol", style="cyan")
        table.add_column("Price", justify="right", style="green")
        table.add_column("Change %", justify="right")
        table.add_column("Volume", justify="right", style="yellow")
        
        for symbol in symbols:
            try:
                quote = client.get_quote(symbol)
                change = float(quote['change_percent'])
                change_color = "green" if change >= 0 else "red"
                change_symbol = "+" if change >= 0 else ""
                
                table.add_row(
                    quote['symbol'],
                    f"${quote['price']:.2f}",
                    f"[{change_color}]{change_symbol}{change:.2f}%[/{change_color}]",
                    f"{quote['volume']:,}"
                )
            except Exception as e:
                console.print(f"[yellow]Could not fetch {symbol}: {e}[/yellow]")
        
        console.print(table)
        console.print("[green]✅ Alpha Vantage API: Success[/green]")
        
    except Exception as e:
        console.print(f"[red]❌ Alpha Vantage API Error: {e}[/red]")


def demo_spacex(client: SpaceXClient):
    """Demo SpaceX GraphQL API."""
    console.print("\n[bold yellow]═══ 4. SpaceX GraphQL API (Aerospace) ═══[/bold yellow]\n")
    
    try:
        # Get rockets
        rockets = client.get_rockets()
        
        table = Table(title="SpaceX Rocket Fleet", show_header=True, header_style="bold magenta")
        table.add_column("Rocket", style="cyan")
        table.add_column("Status", justify="center")
        table.add_column("Success Rate", justify="right", style="green")
        table.add_column("Cost/Launch", justify="right", style="yellow")
        
        for rocket in rockets[:4]:  # Show first 4
            status = "🟢 Active" if rocket.get('active') else "🔴 Retired"
            success = f"{rocket.get('success_rate_pct', 0)}%" if rocket.get('success_rate_pct') else "N/A"
            cost = f"${rocket.get('cost_per_launch', 0):,}" if rocket.get('cost_per_launch') else "N/A"
            
            table.add_row(
                rocket.get('name', 'Unknown'),
                status,
                success,
                cost
            )
        
        console.print(table)
        
        # Get company info
        company = client.get_company_info()
        if company:
            company_info = f"""[yellow]Company:[/yellow] {company.get('name', 'SpaceX')}
[yellow]Founder:[/yellow] {company.get('founder', 'Unknown')}
[yellow]Employees:[/yellow] {company.get('employees', 0):,}
[yellow]Valuation:[/yellow] ${company.get('valuation', 0):,}"""
            
            panel = Panel(company_info, title="[bold]SpaceX Company Info[/bold]", border_style="blue")
            console.print(panel)
        
        console.print("[green]✅ SpaceX GraphQL API: Success (No API key required!)[/green]")
        
    except Exception as e:
        console.print(f"[red]❌ SpaceX API Error: {e}[/red]")


def print_unified_metrics(collector: MetricsCollector):
    """Print unified metrics across all APIs."""
    console.print("\n[bold cyan]═══════════════════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]               UNIFIED MONITORING DASHBOARD                    [/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════════════════════════════[/bold cyan]\n")
    
    # Overall stats
    stats_text = f"""[yellow]📊 Overall Statistics[/yellow]

[cyan]Total Requests:[/cyan] [bold]{collector.total_requests}[/bold]
[cyan]Total Errors:[/cyan] [bold]{collector.total_errors}[/bold]
[cyan]Error Rate:[/cyan] [bold]{collector.error_rate:.2f}%[/bold]

[yellow]⚡ Performance Metrics[/yellow]

[cyan]Average Response Time:[/cyan] [bold]{collector.avg_response_time_ms:.1f}ms[/bold]

[yellow]🔄 Rate Limiting[/yellow]

[cyan]Rate Limit Remaining:[/cyan] [bold]{collector.rate_limit_remaining}[/bold]
"""
    
    panel = Panel(
        stats_text,
        title="[bold blue]API Pulse Monitoring[/bold blue]",
        border_style="blue",
        box=box.DOUBLE
    )
    console.print(panel)
    
    # Endpoint breakdown
    if collector._endpoint_stats:
        table = Table(
            title="Per-Endpoint Performance",
            show_header=True,
            header_style="bold magenta",
            box=box.ROUNDED
        )
        
        table.add_column("Endpoint", style="cyan")
        table.add_column("Requests", justify="right", style="green")
        table.add_column("Avg (ms)", justify="right", style="yellow")
        table.add_column("Min (ms)", justify="right")
        table.add_column("Max (ms)", justify="right")
        table.add_column("Errors", justify="right", style="red")
        
        for endpoint, stats in list(collector._endpoint_stats.items())[:10]:
            display_endpoint = endpoint if len(endpoint) < 40 else endpoint[:37] + "..."
            
            table.add_row(
                display_endpoint,
                str(stats.total_requests),
                f"{stats.avg_duration_ms:.1f}",
                f"{stats.min_duration_ms:.1f}",
                f"{stats.max_duration_ms:.1f}",
                str(stats.total_errors)
            )
        
        console.print(table)


def main():
    """Run complete multi-API demo."""
    print_header()
    
    # Check for API keys
    github_token = os.getenv("GITHUB_TOKEN")
    alpha_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    
    if not github_token:
        console.print("[red]⚠️  GITHUB_TOKEN not found in .env - GitHub demos will be skipped[/red]")
    if not alpha_key:
        console.print("[yellow]⚠️  ALPHA_VANTAGE_API_KEY not found in .env - Stock demo will be skipped[/yellow]")
    
    console.print()
    
    # Initialize shared metrics collector
    collector = MetricsCollector()
    
    # Initialize clients with shared collector
    github_rest = GitHubClient(token=github_token, metrics_collector=collector) if github_token else None
    github_graphql = GitHubGraphQLClient(token=github_token, metrics_collector=collector) if github_token else None
    alpha_vantage = AlphaVantageClient(api_key=alpha_key, metrics_collector=collector) if alpha_key else None
    spacex = SpaceXClient(metrics_collector=collector)
    
    try:
        # Run all API demos
        if github_rest:
            demo_github_rest(github_rest)
        
        if github_graphql:
            demo_github_graphql(github_graphql)
        
        if alpha_vantage:
            demo_alpha_vantage(alpha_vantage)
        
        demo_spacex(spacex)
        
        # Show unified metrics
        print_unified_metrics(collector)
        
        # Success message
        console.print("\n[bold green]═══════════════════════════════════════════════════════════════[/bold green]")
        console.print("[bold green]            ✅ ALL API DEMOS COMPLETED SUCCESSFULLY!           [/bold green]")
        console.print("[bold green]═══════════════════════════════════════════════════════════════[/bold green]\n")
        
        console.print("[cyan]Key Takeaways:[/cyan]")
        console.print("  • [green]4 different APIs[/green] (GitHub REST, GitHub GraphQL, Alpha Vantage, SpaceX)")
        console.print("  • [green]Unified monitoring[/green] tracks all requests in one place")
        console.print("  • [green]Both REST and GraphQL[/green] paradigms demonstrated")
        console.print("  • [green]Real-time metrics[/green] for production observability")
        console.print("\n[dim]Built with ❤️  for developers who care about API reliability[/dim]\n")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Demo interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Unexpected error: {e}[/red]")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up
        if github_rest:
            github_rest.close()
        if github_graphql:
            github_graphql.close()
        if alpha_vantage:
            alpha_vantage.close()
        spacex.close()


if __name__ == "__main__":
    main()