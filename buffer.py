"""
LogBuffer - Manages log storage, filtering, and search functionality
"""
from collections import deque
from datetime import datetime, timedelta
import threading


class LogBuffer:
    """Thread-safe circular buffer for storing and filtering logs"""
    
    def __init__(self, max_size=1000):
        """
        Initialize the log buffer
        
        Args:
            max_size: Maximum number of logs to keep in memory
        """
        self.max_size = max_size
        self.logs = deque(maxlen=max_size)
        self.lock = threading.Lock()
        
        # Filter state
        self.level_filter = "ALL"  # ALL, ERROR, WARN, INFO
        self.search_term = ""
        self.time_window = None  # Seconds (None = no time filter)
        
    def add_log(self, log_entry):
        """
        Add a log entry to the buffer
        
        Args:
            log_entry: Dict with keys {timestamp, level, message, source}
        """
        with self.lock:
            self.logs.append(log_entry)
    
    def get_filtered_logs(self):
        """
        Get logs matching current filters
        
        Returns:
            List of filtered log entries
        """
        with self.lock:
            filtered = list(self.logs)
            
            # Apply level filter
            if self.level_filter != "ALL":
                filtered = [log for log in filtered if log['level'] == self.level_filter]
            
            # Apply search filter (case-insensitive)
            if self.search_term:
                search_lower = self.search_term.lower()
                filtered = [
                    log for log in filtered 
                    if search_lower in log['message'].lower() or 
                       search_lower in log.get('source', '').lower()
                ]
            
            # Apply time window filter
            if self.time_window:
                cutoff_time = datetime.now() - timedelta(seconds=self.time_window)
                filtered = [
                    log for log in filtered
                    if self._parse_timestamp(log['timestamp']) >= cutoff_time
                ]
            
            return filtered
    
    def _parse_timestamp(self, timestamp_str):
        """Parse timestamp string to datetime object"""
        try:
            # Support multiple timestamp formats
            for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"]:
                try:
                    return datetime.strptime(timestamp_str.split('.')[0], fmt)
                except ValueError:
                    continue
            return datetime.now()
        except Exception:
            return datetime.now()
    
    def set_level_filter(self, level):
        """Set the log level filter"""
        with self.lock:
            self.level_filter = level
    
    def set_search_term(self, term):
        """Set the search term"""
        with self.lock:
            self.search_term = term
    
    def set_time_window(self, seconds):
        """Set time window filter in seconds"""
        with self.lock:
            self.time_window = seconds
    
    def clear_filters(self):
        """Reset all filters to default"""
        with self.lock:
            self.level_filter = "ALL"
            self.search_term = ""
            self.time_window = None
    
    def get_filter_info(self):
        """Get current filter settings as a dict"""
        with self.lock:
            return {
                'level': self.level_filter,
                'search': self.search_term,
                'time_window': self.time_window
            }
    
    def get_count(self):
        """Get total number of logs in buffer"""
        with self.lock:
            return len(self.logs)