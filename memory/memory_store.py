"""
Memory Management Module
Maintains persistent state to prevent alert spam
Implements simple similarity matching for duplicates
"""

import json
from datetime import datetime
from pathlib import Path


class MemoryStore:
    """Persistent memory for tracking seen articles"""
    
    def __init__(self, state_file: str = "memory/state.json"):
        """
        Initialize memory store
        
        Args:
            state_file: Path to JSON state file
        """
        self.state_file = state_file
        self._ensure_file_exists()
        self.state = self._load_state()
    
    def _ensure_file_exists(self):
        """Create state file and directory if they don't exist"""
        path = Path(self.state_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        if not path.exists():
            initial_state = {
                "seen_titles": [],
                "last_updated": None,
                "total_processed": 0
            }
            with open(self.state_file, 'w') as f:
                json.dump(initial_state, f, indent=2)
    
    def _load_state(self) -> dict:
        """Load state from JSON file"""
        try:
            with open(self.state_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading state: {e}")
            return {
                "seen_titles": [],
                "last_updated": None,
                "total_processed": 0
            }
    
    def _save_state(self):
        """Persist state to JSON file"""
        try:
            self.state['last_updated'] = datetime.now().isoformat()
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def is_duplicate(self, title: str) -> bool:
        """
        Check if article title has been seen before
        Uses simple lowercase matching for similarity
        
        Args:
            title: Article title to check
            
        Returns:
            True if duplicate, False otherwise
        """
        normalized_title = title.lower().strip()
        seen_titles_lower = [t.lower().strip() for t in self.state['seen_titles']]
        
        if normalized_title in seen_titles_lower:
            return True
        
        for seen_title in seen_titles_lower:
            if len(normalized_title) > 20 and normalized_title in seen_title:
                return True
            if len(seen_title) > 20 and seen_title in normalized_title:
                return True
        
        return False
    
    def add_title(self, title: str):
        """
        Add a new title to memory
        
        Args:
            title: Article title to remember
        """
        if title not in self.state['seen_titles']:
            self.state['seen_titles'].append(title)
            self.state['total_processed'] = self.state.get('total_processed', 0) + 1
            
            if len(self.state['seen_titles']) > 200:
                self.state['seen_titles'] = self.state['seen_titles'][-200:]
            
            self._save_state()
    
    def get_stats(self) -> dict:
        """
        Get memory statistics
        
        Returns:
            Dictionary with memory stats
        """
        return {
            'total_seen': len(self.state['seen_titles']),
            'total_processed': self.state.get('total_processed', 0),
            'last_updated': self.state.get('last_updated')
        }
    
    def clear_memory(self):
        """Reset memory state"""
        self.state = {
            "seen_titles": [],
            "last_updated": None,
            "total_processed": 0
        }
        self._save_state()