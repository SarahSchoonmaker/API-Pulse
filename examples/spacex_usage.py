"""SpaceX GraphQL API usage examples."""

from api_pulse import SpaceXClient, MetricsCollector
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box


console = Console()


def main():
    console.print("\n[bold blue]🚀 SpaceX API Demo[/bold blue]\n")
    
    # Initialize client with monitoring (no API key needed!)
    collector = MetricsCollector()
    client = SpaceXClient(metrics_collector=collector)
    
    try:
        # Example 1: Latest launch
        console.print("[bold cyan]--- Latest Launch ---[/bold cyan]\n")
        
        try:
            latest = client.get_latest_launch()
            
            if latest:
                success = "✅ Success" if latest.get('launch_success') else "❌ Failed"
                rocket_name = latest.get('rocket', {}).get('rocket_name', 'Unknown') if latest.get('rocket') else 'Unknown'
                site_name = latest.get('launch_site', {}).get('site_name_long', 'Unknown') if latest.get('launch_site') else 'Unknown'
                
                launch_info = f"""[yellow]Mission:[/yellow] {latest.get('mission_name', 'Unknown')}
[yellow]Date:[/yellow] {latest.get('launch_date_utc', 'Unknown')}
[yellow]Status:[/yellow] {success}
[yellow]Rocket:[/yellow] {rocket_name}
[yellow]Launch Site:[/yellow] {site_name}

[cyan]Details:[/cyan] {latest.get('details', 'No details available') or 'No details available'}
"""
                
                panel = Panel(launch_info, title="[bold]Latest SpaceX Launch[/bold]", border_style="green")
                console.print(panel)
            else:
                console.print("[yellow]No latest launch data available[/yellow]\n")
        except Exception as e:
            console.print(f"[yellow]Could not fetch latest launch: {e}[/yellow]\n")
        
        # Example 2: Upcoming launches
        console.print("\n[bold cyan]--- Upcoming Launches ---[/bold cyan]\n")
        
        try:
            upcoming = client.get_upcoming_launches(limit=5)
            
            if upcoming and len(upcoming) > 0:
                table = Table(show_header=True, header_style="bold magenta", box=box.ROUNDED)
                table.add_column("Mission", style="cyan")
                table.add_column("Date", style="yellow")
                table.add_column("Rocket", style="green")
                table.add_column("Launch Site")
                
                for launch in upcoming:
                    date = launch.get('launch_date_utc', 'TBD')[:10] if launch.get('launch_date_utc') else "TBD"
                    rocket = launch.get('rocket', {})
                    site = launch.get('launch_site', {})
                    
                    table.add_row(
                        launch.get('mission_name', 'Unknown'),
                        date,
                        rocket.get('rocket_name', 'Unknown') if rocket else 'Unknown',
                        (site.get('site_name_long', 'Unknown')[:30] + "...") if site else 'Unknown'
                    )
                
                console.print(table)
            else:
                console.print("[yellow]No upcoming launches scheduled[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Could not fetch upcoming launches: {e}[/yellow]")
        
        # Example 3: Past launches (recent)
        console.print("\n[bold cyan]--- Recent Past Launches ---[/bold cyan]\n")
        
        try:
            past = client.get_past_launches(limit=10)
            
            if past and len(past) > 0:
                console.print("Last 10 missions:")
                for launch in past[:10]:
                    success_icon = "✅" if launch.get('launch_success') else "❌"
                    date = launch.get('launch_date_utc', 'Unknown')[:10] if launch.get('launch_date_utc') else 'Unknown'
                    rocket = launch.get('rocket', {})
                    rocket_name = rocket.get('rocket_name', 'Unknown') if rocket else 'Unknown'
                    console.print(f"{success_icon} {date} - [cyan]{launch.get('mission_name', 'Unknown')}[/cyan] ({rocket_name})")
            else:
                console.print("[yellow]No past launches available[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Could not fetch past launches: {e}[/yellow]")
        
        # Example 4: Rockets
        console.print("\n[bold cyan]--- SpaceX Rockets ---[/bold cyan]\n")
        
        try:
            rockets = client.get_rockets()
            
            if rockets and len(rockets) > 0:
                table = Table(title="SpaceX Rocket Fleet", show_header=True, header_style="bold magenta", box=box.ROUNDED)
                table.add_column("Rocket", style="cyan")
                table.add_column("Status", justify="center")
                table.add_column("Success Rate", justify="right", style="green")
                table.add_column("Cost/Launch", justify="right", style="yellow")
                table.add_column("First Flight")
                
                for rocket in rockets:
                    status = "🟢 Active" if rocket.get('active') else "🔴 Retired"
                    cost = f"${rocket['cost_per_launch']:,}" if rocket.get('cost_per_launch') else "N/A"
                    success = f"{rocket['success_rate_pct']}%" if rocket.get('success_rate_pct') else "N/A"
                    
                    table.add_row(
                        rocket.get('name', 'Unknown'),
                        status,
                        success,
                        cost,
                        rocket.get('first_flight', 'Unknown')
                    )
                
                console.print(table)
            else:
                console.print("[yellow]No rockets available[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Could not fetch rockets: {e}[/yellow]")
        
        # Example 5: Company info
        console.print("\n[bold cyan]--- SpaceX Company Info ---[/bold cyan]\n")
        
        try:
            company = client.get_company_info()
            
            if company:
                hq = company.get('headquarters', {})
                
                company_info = f"""[yellow]Name:[/yellow] {company.get('name', 'Unknown')}
[yellow]Founder:[/yellow] {company.get('founder', 'Unknown')}
[yellow]Founded:[/yellow] {company.get('founded', 'Unknown')}
[yellow]Employees:[/yellow] {company.get('employees', 0):,}
[yellow]Valuation:[/yellow] ${company.get('valuation', 0):,}
[yellow]Headquarters:[/yellow] {hq.get('city', 'Unknown') if hq else 'Unknown'}, {hq.get('state', 'Unknown') if hq else 'Unknown'}

[yellow]CEO:[/yellow] {company.get('ceo', 'Unknown')}
[yellow]CTO:[/yellow] {company.get('cto', 'Unknown')}
[yellow]COO:[/yellow] {company.get('coo', 'Unknown')}

[yellow]Vehicles:[/yellow] {company.get('vehicles', 0)}
[yellow]Launch Sites:[/yellow] {company.get('launch_sites', 0)}
"""
                
                panel = Panel(company_info, title="[bold]SpaceX[/bold]", border_style="blue")
                console.print(panel)
            else:
                console.print("[yellow]Company info not available[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Could not fetch company info: {e}[/yellow]")
        
        # Example 6: Launch pads
        console.print("\n[bold cyan]--- Launch Pads ---[/bold cyan]\n")
        
        try:
            pads = client.get_launch_pads()
            
            if pads and len(pads) > 0:
                for pad in pads:
                    status_color = "green" if pad.get('status') == 'active' else "red"
                    location = pad.get('location', {})
                    console.print(f"[{status_color}]●[/{status_color}] [cyan]{pad.get('name', 'Unknown')}[/cyan] - {location.get('name', 'Unknown') if location else 'Unknown'}")
                    console.print(f"   Launches: {pad.get('successful_launches', 0)}/{pad.get('attempted_launches', 0)} successful")
            else:
                console.print("[yellow]No launch pads available[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Could not fetch launch pads: {e}[/yellow]")
        
        # Show metrics
        console.print("\n[bold cyan]--- API Performance Metrics ---[/bold cyan]\n")
        
        metrics_text = f"""[cyan]Total Requests:[/cyan] {collector.total_requests}
[cyan]Average Response Time:[/cyan] {collector.avg_response_time_ms:.1f}ms
[cyan]Error Rate:[/cyan] {collector.error_rate:.2f}%
[cyan]Total Errors:[/cyan] {collector.total_errors}
"""
        
        panel = Panel(metrics_text, title="[bold]Monitoring Dashboard[/bold]", border_style="yellow")
        console.print(panel)
        
        console.print("\n[green]✅ SpaceX GraphQL API demo complete![/green]")
        console.print("[dim]All data from a single GraphQL endpoint - no API key required![/dim]\n")
        
    except Exception as e:
        console.print(f"\n[red]❌ Error: {e}[/red]")
        import traceback
        traceback.print_exc()
    
    finally:
        client.close()


if __name__ == "__main__":
    main()