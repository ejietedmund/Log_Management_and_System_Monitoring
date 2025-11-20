"""
AlertManager - Handles pattern-based alerting for logs
"""
import re
import threading
from datetime import datetime


class AlertManager:
    """Manages alert rules and triggers alerts when patterns match"""
    
    def __init__(self, alert_log_file="alerts.log"):
        """
        Initialize the alert manager
        
        Args:
            alert_log_file: Path to file where alerts are logged
        """
        self.alert_log_file = alert_log_file
        self.rules = []  # List of (pattern_str, compiled_regex) tuples
        self.lock = threading.Lock()
        self.recent_alerts = []  # Store recent alerts for display
        self.max_recent = 10
        
    def add_rule(self, pattern_str):
        """
        Add a new alert rule
        
        Args:
            pattern_str: Regex pattern string to match against log messages
            
        Returns:
            True if rule added successfully, False if invalid regex
        """
        try:
            compiled = re.compile(pattern_str, re.IGNORECASE)
            with self.lock:
                self.rules.append((pattern_str, compiled))
            return True
        except re.error:
            return False
    
    def remove_rule(self, index):
        """Remove a rule by index"""
        with self.lock:
            if 0 <= index < len(self.rules):
                del self.rules[index]
                return True
        return False
    
    def check_log(self, log_entry):
        """
        Check if a log entry matches any alert rules
        
        Args:
            log_entry: Dict with keys {timestamp, level, message, source}
            
        Returns:
            List of matched pattern strings (empty if no matches)
        """
        matches = []
        message = log_entry.get('message', '')
        
        with self.lock:
            for pattern_str, compiled_regex in self.rules:
                if compiled_regex.search(message):
                    matches.append(pattern_str)
                    self._log_alert(log_entry, pattern_str)
        
        return matches
    
    def _log_alert(self, log_entry, pattern):
        """Write alert to log file and store in recent alerts"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        alert_msg = f"[{timestamp}] ALERT: Pattern '{pattern}' matched\n"
        alert_msg += f"  Log: [{log_entry['level']}] {log_entry['message']}\n"
        alert_msg += f"  Source: {log_entry.get('source', 'unknown')}\n"
        
        # Write to file
        try:
            with open(self.alert_log_file, 'a') as f:
                f.write(alert_msg + "\n")
        except Exception:
            pass  # Fail silently
        
        # Store in recent alerts
        with self.lock:
            self.recent_alerts.append({
                'timestamp': timestamp,
                'pattern': pattern,
                'log': log_entry
            })
            if len(self.recent_alerts) > self.max_recent:
                self.recent_alerts.pop(0)
    
    def get_rules(self):
        """Get list of all rule pattern strings"""
        with self.lock:
            return [pattern for pattern, _ in self.rules]
    
    def get_recent_alerts(self):
        """Get list of recent alerts"""
        with self.lock:
            return list(self.recent_alerts)
    
    def clear_recent_alerts(self):
        """Clear the recent alerts list"""
        with self.lock:
            self.recent_alerts.clear()