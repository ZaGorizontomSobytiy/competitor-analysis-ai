"""API client for backend communication."""

import requests
from typing import Dict, List, Optional
from pathlib import Path


class APIClient:
    """HTTP client for Competitor Monitor backend API."""
    
    def __init__(self, base_url: str = 'http://127.0.0.1:5000'):
        """Initialize API client.
        
        Args:
            base_url: Backend API base URL
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = 60
    
    def health_check(self) -> bool:
        """Check if backend API is running.
        
        Returns:
            True if API is healthy, False otherwise
        """
        try:
            response = requests.get(f'{self.base_url}/api/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def analyze_text(self, content: str, model: Optional[str] = None) -> Dict:
        """Analyze text content.
        
        Args:
            content: Text content to analyze
            model: AI model to use (optional)
            
        Returns:
            Analysis result dictionary
            
        Raises:
            Exception: If API request fails
        """
        payload = {'content': content}
        if model:
            payload['model'] = model
        
        response = requests.post(
            f'{self.base_url}/api/analyze/text',
            json=payload,
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
        
        return response.json()
    
    def analyze_image(self, image_path: str, model: Optional[str] = None) -> Dict:
        """Analyze image with extended creative metrics.
        
        Args:
            image_path: Path to image file
            model: AI model to use (optional)
            
        Returns:
            Analysis result dictionary with all scores
            
        Raises:
            Exception: If API request fails
        """
        with open(image_path, 'rb') as f:
            files = {'image': (Path(image_path).name, f, 'image/*')}
            data = {}
            if model:
                data['model'] = model
            
            response = requests.post(
                f'{self.base_url}/api/analyze/image',
                files=files,
                data=data,
                timeout=self.timeout
            )
        
        if response.status_code != 200:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
        
        return response.json()
    
    def parse_url(self, url: str, analyze: bool = False) -> Dict:
        """Parse single URL with optional AI analysis.
        
        Args:
            url: URL to parse
            analyze: Whether to perform AI analysis (default: False)
            
        Returns:
            Parser result dictionary
            
        Raises:
            Exception: If API request fails
        """
        payload = {'url': url}
        if analyze:
            payload['analyze'] = True
        
        response = requests.post(
            f'{self.base_url}/api/parse/url',
            json=payload,
            timeout=120  # Longer timeout for AI analysis
        )
        
        if response.status_code != 200:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
        
        return response.json()
    
    def parse_auto(self) -> Dict:
        """Automatically parse all configured competitors.
        
        Returns:
            Dictionary with array of parser results
            
        Raises:
            Exception: If API request fails
        """
        response = requests.post(
            f'{self.base_url}/api/parse/auto',
            timeout=120  # Longer timeout for multiple URLs
        )
        
        if response.status_code != 200:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
        
        return response.json()
    
    def get_history(self, entry_type: Optional[str] = None, limit: Optional[int] = None) -> Dict:
        """Get analysis history.
        
        Args:
            entry_type: Filter by type (text_analysis, image_analysis, parser)
            limit: Maximum number of entries
            
        Returns:
            Dictionary with history entries
            
        Raises:
            Exception: If API request fails
        """
        params = {}
        if entry_type:
            params['type'] = entry_type
        if limit:
            params['limit'] = limit
        
        response = requests.get(
            f'{self.base_url}/api/history',
            params=params,
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
        
        return response.json()
    
    def delete_history_entry(self, entry_id: str) -> bool:
        """Delete history entry.
        
        Args:
            entry_id: Entry ID to delete
            
        Returns:
            True if deleted, False otherwise
            
        Raises:
            Exception: If API request fails
        """
        response = requests.delete(
            f'{self.base_url}/api/history/{entry_id}',
            timeout=self.timeout
        )
        
        if response.status_code == 200:
            return response.json().get('success', False)
        elif response.status_code == 404:
            return False
        else:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
    
    def get_config(self) -> Dict:
        """Get backend configuration.
        
        Returns:
            Configuration dictionary
            
        Raises:
            Exception: If API request fails
        """
        response = requests.get(
            f'{self.base_url}/api/config',
            timeout=self.timeout
        )
        
        if response.status_code != 200:
            error_data = response.json()
            raise Exception(error_data.get('error', 'Unknown error'))
        
        return response.json()

