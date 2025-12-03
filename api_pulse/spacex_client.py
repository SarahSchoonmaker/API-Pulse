"""SpaceX GraphQL API client with built-in monitoring."""

from typing import Optional, Dict, Any, List
import httpx
from datetime import datetime

from .exceptions import APIError
from .monitoring.metrics import MetricsCollector


class SpaceXClient:
    """
    SpaceX GraphQL API client with built-in monitoring.
    
    Access SpaceX data including launches, rockets, crew, and missions.
    No API key required!
    
    Args:
        base_url: GraphQL endpoint (default: SpaceX production API)
        timeout: Request timeout in seconds (default: 30)
        metrics_collector: Optional metrics collector for monitoring
    
    Example:
        >>> client = SpaceXClient()
        >>> latest = client.get_latest_launch()
        >>> print(f"Latest launch: {latest['mission_name']}")
    """
    
    def __init__(
        self,
        base_url: str = "https://spacex-production.up.railway.app/",
        timeout: float = 30.0,
        metrics_collector: Optional[MetricsCollector] = None,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout
        self.metrics = metrics_collector or MetricsCollector()
        
        self._client = httpx.Client(
            timeout=timeout,
            headers={"User-Agent": "API-Pulse/0.1.0"},
        )
    
    def execute(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a GraphQL query.
        
        Args:
            query: GraphQL query string
            variables: Optional variables for the query
        
        Returns:
            GraphQL response data
        """
        start_time = datetime.now()
        
        payload: Dict[str, Any] = {"query": query}
        if variables:
            payload["variables"] = variables
        
        try:
            response = self._client.post(self.base_url, json=payload)
            
            duration_ms = (datetime.now() - start_time).total_seconds() * 1000
            self.metrics.record_request(
                endpoint="/graphql",
                method="POST",
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
            
            if response.status_code >= 400:
                raise APIError(f"HTTP {response.status_code}: {response.text}")
            
            result = response.json()
            
            if "errors" in result:
                error_messages = [err.get("message", str(err)) for err in result["errors"]]
                self.metrics.record_error(endpoint="/graphql", error_type="GraphQLError")
                raise APIError(f"GraphQL errors: {'; '.join(error_messages)}")
            
            return result
            
        except httpx.HTTPError as e:
            self.metrics.record_error(endpoint="/graphql", error_type=type(e).__name__)
            raise APIError(f"Request failed: {e}") from e
    
    def get_latest_launch(self) -> Dict[str, Any]:
        """
        Get the latest SpaceX launch.
        
        Returns:
            Dict with latest launch data
        
        Example:
            >>> launch = client.get_latest_launch()
            >>> print(f"{launch['mission_name']} - {launch['launch_date_utc']}")
        """
        query = """
        query {
          launchLatest {
            id
            mission_name
            launch_date_utc
            launch_success
            details
            links {
              mission_patch
              article_link
              video_link
            }
            rocket {
              rocket_name
              rocket_type
            }
            launch_site {
              site_name
              site_name_long
            }
          }
        }
        """
        
        result = self.execute(query)
        return result["data"]["launchLatest"]
    
    def get_upcoming_launches(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get upcoming SpaceX launches.
        
        Args:
            limit: Maximum number of launches to return
        
        Returns:
            List of upcoming launch data
        
        Example:
            >>> launches = client.get_upcoming_launches(limit=5)
            >>> for launch in launches:
            ...     print(f"Upcoming: {launch['mission_name']}")
        """
        query = """
        query GetUpcoming($limit: Int!) {
          launchesUpcoming(limit: $limit) {
            id
            mission_name
            launch_date_utc
            details
            rocket {
              rocket_name
            }
            launch_site {
              site_name_long
            }
          }
        }
        """
        
        result = self.execute(query, variables={"limit": limit})
        return result["data"]["launchesUpcoming"]
    
    def get_past_launches(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get past SpaceX launches.
        
        Args:
            limit: Maximum number of launches to return
        
        Returns:
            List of past launch data
        
        Example:
            >>> launches = client.get_past_launches(limit=5)
            >>> for launch in launches:
            ...     success = "✅" if launch['launch_success'] else "❌"
            ...     print(f"{success} {launch['mission_name']}")
        """
        query = """
        query GetPast($limit: Int!) {
          launchesPast(limit: $limit) {
            id
            mission_name
            launch_date_utc
            launch_success
            details
            rocket {
              rocket_name
              rocket_type
            }
            launch_site {
              site_name
            }
            links {
              article_link
              video_link
            }
          }
        }
        """
        
        result = self.execute(query, variables={"limit": limit})
        return result["data"]["launchesPast"]
    
    def get_rockets(self) -> List[Dict[str, Any]]:
        """
        Get all SpaceX rockets.
        
        Returns:
            List of rocket data
        
        Example:
            >>> rockets = client.get_rockets()
            >>> for rocket in rockets:
            ...     print(f"{rocket['name']}: {rocket['description'][:50]}...")
        """
        query = """
        query {
          rockets {
            id
            name
            type
            active
            stages
            boosters
            cost_per_launch
            success_rate_pct
            first_flight
            country
            company
            height {
              meters
            }
            diameter {
              meters
            }
            mass {
              kg
            }
            description
          }
        }
        """
        
        result = self.execute(query)
        return result["data"]["rockets"]
    
    def get_rocket_by_name(self, name: str) -> Dict[str, Any]:
        """
        Get a specific rocket by name.
        
        Args:
            name: Rocket name (e.g., "Falcon 9", "Starship")
        
        Returns:
            Rocket data
        
        Example:
            >>> falcon = client.get_rocket_by_name("Falcon 9")
            >>> print(f"Success rate: {falcon['success_rate_pct']}%")
        """
        query = """
        query GetRocket($name: String!) {
          rocket(id: $name) {
            id
            name
            type
            active
            stages
            cost_per_launch
            success_rate_pct
            first_flight
            description
            height {
              meters
            }
            mass {
              kg
            }
            engines {
              number
              type
              version
            }
          }
        }
        """
        
        result = self.execute(query, variables={"name": name})
        return result["data"]["rocket"]
    
    def get_company_info(self) -> Dict[str, Any]:
        """
        Get SpaceX company information.
        
        Returns:
            Company data including valuation, employees, etc.
        
        Example:
            >>> info = client.get_company_info()
            >>> print(f"Founded: {info['founded']}")
            >>> print(f"Employees: {info['employees']:,}")
        """
        query = """
        query {
          company {
            name
            founder
            founded
            employees
            vehicles
            launch_sites
            test_sites
            ceo
            cto
            coo
            cto_propulsion
            valuation
            headquarters {
              address
              city
              state
            }
            summary
          }
        }
        """
        
        result = self.execute(query)
        return result["data"]["company"]
    
    def get_launch_pads(self) -> List[Dict[str, Any]]:
        """
        Get all SpaceX launch pads.
        
        Returns:
            List of launch pad data
        
        Example:
            >>> pads = client.get_launch_pads()
            >>> for pad in pads:
            ...     status = "Active" if pad['status'] == "active" else "Inactive"
            ...     print(f"{pad['name']}: {status}")
        """
        query = """
        query {
          launchpads {
            id
            name
            status
            location {
              name
              region
            }
            vehicles_launched
            attempted_launches
            successful_launches
            details
          }
        }
        """
        
        result = self.execute(query)
        return result["data"]["launchpads"]
    
    def search_launches(self, mission_name: str) -> List[Dict[str, Any]]:
        """
        Search for launches by mission name.
        
        Args:
            mission_name: Mission name to search for
        
        Returns:
            List of matching launches
        
        Example:
            >>> results = client.search_launches("Starlink")
            >>> print(f"Found {len(results)} Starlink missions")
        """
        query = """
        query SearchLaunches($missionName: String!) {
          launches(find: { mission_name: $missionName }) {
            id
            mission_name
            launch_date_utc
            launch_success
            rocket {
              rocket_name
            }
          }
        }
        """
        
        result = self.execute(query, variables={"missionName": mission_name})
        return result["data"]["launches"]
    
    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()
    
    def __enter__(self) -> "SpaceXClient":
        """Context manager entry."""
        return self
    
    def __exit__(self, *args: Any) -> None:
        """Context manager exit."""
        self.close()