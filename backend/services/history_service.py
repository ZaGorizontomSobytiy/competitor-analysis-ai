"""History management service."""

import json
import os
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime


class HistoryService:
    """Service for managing analysis history."""
    
    def __init__(self, history_file: str = 'data/history.json', max_items: int = 1000):
        """Initialize history service.
        
        Args:
            history_file: Path to history JSON file
            max_items: Maximum number of history items to keep
        """
        self.history_file = Path(history_file)
        self.max_items = max_items
        
        # Ensure data directory exists
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize history file if it doesn't exist
        if not self.history_file.exists():
            self._save_history([])
    
    def add_entry(self, entry_type: str, data: dict) -> dict:
        """Add new entry to history.
        
        Args:
            entry_type: Type of entry ('text_analysis', 'image_analysis', 'parser')
            data: Entry data
            
        Returns:
            Created entry with ID and timestamp
        """
        history = self._load_history()
        
        # Create entry with metadata
        entry = {
            'id': self._generate_id(),
            'type': entry_type,
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        
        # Add to history
        history.insert(0, entry)  # Add to beginning
        
        # Trim if exceeds max items
        if len(history) > self.max_items:
            history = history[:self.max_items]
        
        self._save_history(history)
        
        return entry
    
    def get_all(self, entry_type: Optional[str] = None, limit: Optional[int] = None) -> List[Dict]:
        """Get all history entries.
        
        Args:
            entry_type: Filter by entry type (None for all types)
            limit: Maximum number of entries to return
            
        Returns:
            List of history entries
        """
        history = self._load_history()
        
        # Filter by type if specified
        if entry_type:
            history = [entry for entry in history if entry.get('type') == entry_type]
        
        # Limit results if specified
        if limit:
            history = history[:limit]
        
        return history
    
    def get_by_id(self, entry_id: str) -> Optional[Dict]:
        """Get history entry by ID.
        
        Args:
            entry_id: Entry ID
            
        Returns:
            History entry or None if not found
        """
        history = self._load_history()
        
        for entry in history:
            if entry.get('id') == entry_id:
                return entry
        
        return None
    
    def delete_by_id(self, entry_id: str) -> bool:
        """Delete history entry by ID.
        
        Args:
            entry_id: Entry ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        history = self._load_history()
        
        # Find and remove entry
        for i, entry in enumerate(history):
            if entry.get('id') == entry_id:
                history.pop(i)
                self._save_history(history)
                return True
        
        return False
    
    def clear_all(self):
        """Clear all history."""
        self._save_history([])
    
    def _load_history(self) -> List[Dict]:
        """Load history from file.
        
        Returns:
            List of history entries
        """
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_history(self, history: List[Dict]):
        """Save history to file.
        
        Args:
            history: List of history entries to save
        """
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    
    def _generate_id(self) -> str:
        """Generate unique ID for entry.
        
        Returns:
            Unique ID string
        """
        return f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

