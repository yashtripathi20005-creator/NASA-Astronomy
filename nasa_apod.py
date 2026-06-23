"""
NASA APOD API Client
Handles all communication with the NASA API.
"""

import requests
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import json


class NASAAPODClient:
    """Client for fetching Astronomy Picture of the Day data from NASA API."""
    
    def __init__(self, api_key: str = "DEMO_KEY"):
        """
        Initialize the NASA APOD client.
        
        Args:
            api_key: NASA API key. "DEMO_KEY" works but has rate limits.
                    Get your own key at: https://api.nasa.gov/
        """
        self.base_url = "https://api.nasa.gov/planetary/apod"
        self.api_key = api_key
        
    def get_apod(self, date: Optional[str] = None, 
                 hd: bool = False) -> Dict[str, Any]:
        """
        Fetch the APOD for a specific date.
        
        Args:
            date: Date in YYYY-MM-DD format. If None, returns today's APOD.
            hd: If True, request HD image URL.
            
        Returns:
            Dictionary containing APOD data with keys:
            - title: Title of the image
            - date: Date of the APOD
            - explanation: Description text
            - url: Image URL (or video URL if video)
            - hdurl: HD image URL (if available)
            - media_type: 'image' or 'video'
            - service_version: API version
            
        Raises:
            requests.exceptions.RequestException: If API call fails
            ValueError: If date format is invalid
        """
        params = {
            "api_key": self.api_key,
            "hd": str(hd).lower()
        }
        
        if date:
            # Validate date format
            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Date must be in YYYY-MM-DD format")
            params["date"] = date
            
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Handle the case where the API returns a list or dictionary
            if isinstance(data, list):
                data = data[0] if data else {}
                
            return data
            
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(
                f"Failed to fetch APOD: {str(e)}"
            )
            
    def get_date_range(self, start_date: str, end_date: str) -> list:
        """
        Fetch APOD for a range of dates.
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            List of APOD data dictionaries
            
        Raises:
            requests.exceptions.RequestException: If API call fails
        """
        params = {
            "api_key": self.api_key,
            "start_date": start_date,
            "end_date": end_date
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data if isinstance(data, list) else [data]
            
        except requests.exceptions.RequestException as e:
            raise requests.exceptions.RequestException(
                f"Failed to fetch APOD range: {str(e)}"
            )
            
    def get_todays_apod(self) -> Dict[str, Any]:
        """Get today's APOD."""
        return self.get_apod()
        
    def get_random_apod(self) -> Dict[str, Any]:
        """Get a random APOD."""
        # NASA doesn't have a random endpoint, so we'll fetch a range and pick one
        # Use a date range of the last 30 days and pick randomly
        import random
        today = datetime.now()
        start_date = today - timedelta(days=365)  # Use last year
        end_date = today
        
        try:
            data = self.get_date_range(
                start_date.strftime("%Y-%m-%d"),
                end_date.strftime("%Y-%m-%d")
            )
            if data:
                return random.choice(data)
            else:
                raise ValueError("No data returned from API")
        except (requests.exceptions.RequestException, ValueError) as e:
            raise requests.exceptions.RequestException(
                f"Failed to fetch random APOD: {str(e)}"
            )


def format_explanation(explanation: str, max_length: int = 500) -> str:
    """
    Format the explanation text for display.
    
    Args:
        explanation: Raw explanation text
        max_length: Maximum number of characters before truncating
        
    Returns:
        Formatted explanation text
    """
    if not explanation:
        return "No description available."
        
    if len(explanation) > max_length:
        # Find the last space before max_length to avoid cutting words
        cutoff = explanation[:max_length].rfind(' ')
        if cutoff == -1:
            cutoff = max_length
        return explanation[:cutoff] + "..."
    
    return explanation


# Example usage
if __name__ == "__main__":
    client = NASAAPODClient()
    try:
        apod = client.get_todays_apod()
        print(f"Title: {apod.get('title')}")
        print(f"Date: {apod.get('date')}")
        print(f"URL: {apod.get('url')}")
        print(f"Media Type: {apod.get('media_type')}")
        print(f"Explanation: {format_explanation(apod.get('explanation', ''), 200)}")
    except Exception as e:
        print(f"Error: {e}")
