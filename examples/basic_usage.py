"""Basic usage example for API Pulse."""

import os
from dotenv import load_dotenv
from api_pulse import GitHubClient

# Load environment variables from .env file
load_dotenv()

def main():
    # Get token from environment variable
    token = os.getenv("GITHUB_TOKEN")
    
    if not token:
        print("❌ Error: GITHUB_TOKEN not found in .env file")
        print("Please create a .env file with your GitHub token:")
        print("GITHUB_TOKEN=your_token_here")
        return
    
    # Initialize the client
    print("Initializing GitHub API client...")
    client = GitHubClient(token=token)
    
    try:
        # Test 1: Get a popular repository
        print("\n--- Test 1: Getting repository info ---")
        repo = client.get("repos/octocat/Hello-World")
        print(f"✅ Repository: {repo['name']}")
        print(f"   Description: {repo['description']}")
        print(f"   Stars: {repo['stargazers_count']}")
        print(f"   Forks: {repo['forks_count']}")
        
        # Test 2: Get another repository
        print("\n--- Test 2: Getting Python repository ---")
        repo = client.get("repos/python/cpython")
        print(f"✅ Repository: {repo['name']}")
        print(f"   Stars: {repo['stargazers_count']}")
        
        # Test 3: Show basic metrics
        print("\n--- Metrics ---")
        print(f"Total requests: {client.metrics.total_requests}")
        print(f"Total errors: {client.metrics.total_errors}")
        print(f"Average response time: {client.metrics.avg_response_time_ms:.1f}ms")
        print(f"Rate limit remaining: {client.metrics.rate_limit_remaining}")
        
        print("\n✅ All tests passed!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    finally:
        client.close()


if __name__ == "__main__":
    main()