"""Alpha Vantage API usage examples."""

import os
from dotenv import load_dotenv
from api_pulse import AlphaVantageClient, MetricsCollector
from rich.console import Console
from rich.table import Table

load_dotenv()
console = Console()


def main():
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    
    if not api_key:
        console.print("[red]❌ Error: ALPHA_VANTAGE_API_KEY not found in .env file[/red]")
        return
    
    # Initialize client with monitoring
    collector = MetricsCollector()
    client = AlphaVantageClient(api_key=api_key, metrics_collector=collector)
    
    try:
        # Example 1: Get stock quotes
        console.print("\n[bold cyan]--- Stock Quotes ---[/bold cyan]\n")
        
        symbols = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA"]
        
        table = Table(title="Current Stock Prices", show_header=True, header_style="bold magenta")
        table.add_column("Symbol", style="cyan")
        table.add_column("Price", justify="right", style="green")
        table.add_column("Change", justify="right")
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
                console.print(f"[red]❌ Error fetching {symbol}: {e}[/red]")
        
        console.print(table)
        
        # Example 2: Search for symbols
        console.print("\n[bold cyan]--- Symbol Search ---[/bold cyan]\n")
        
        results = client.search_symbols("Microsoft")
        console.print(f"Search results for 'Microsoft':")
        for result in results[:3]:
            console.print(f"  • {result['symbol']}: {result['name']} ({result['type']})")
        
        # Example 3: Forex rate
        console.print("\n[bold cyan]--- Forex Rates ---[/bold cyan]\n")
        
        forex = client.get_forex_rate("USD", "EUR")
        console.print(f"1 {forex['from_currency']} = {forex['exchange_rate']:.4f} {forex['to_currency']}")
        
        # Show metrics
        console.print("\n[bold cyan]--- API Metrics ---[/bold cyan]\n")
        console.print(f"Total requests: {collector.total_requests}")
        console.print(f"Average response time: {collector.avg_response_time_ms:.1f}ms")
        console.print(f"Error rate: {collector.error_rate:.2f}%")
        
    except Exception as e:
        console.print(f"\n[red]❌ Error: {e}[/red]")
    
    finally:
        client.close()


if __name__ == "__main__":
    main()