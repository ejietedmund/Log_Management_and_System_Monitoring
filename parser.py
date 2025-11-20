"""
Log Parser - Week 1 component for parsing log lines
"""
import re
from datetime import datetime


def parse_log_line(line, source="unknown"):
    """
    Parse a raw log line into structured format
    
    Supports multiple common log formats:
    - [LEVEL] message
    - timestamp [LEVEL] message
    - timestamp LEVEL: message
    
    Args:
        line: Raw log line string
        source: Source identifier (filename, etc.)
        
    Returns:
        Dict with keys {timestamp, level, message, source}
    """
    line = line.strip()
    if not line:
        return None
    
    # Default values
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    level = "INFO"
    message = line
    
    # Pattern 1: [YYYY-MM-DD HH:MM:SS] [LEVEL] message
    pattern1 = r'\[(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]\s*\[(\w+)\]\s*(.+)'
    match = re.match(pattern1, line)
    if match:
        timestamp = match.group(1)
        level = match.group(2).upper()
        message = match.group(3)
        return {
            'timestamp': timestamp,
            'level': level,
            'message': message,
            'source': source
        }
    
    # Pattern 2: YYYY-MM-DD HH:MM:SS LEVEL: message
    pattern2 = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(\w+):\s*(.+)'
    match = re.match(pattern2, line)
    if match:
        timestamp = match.group(1)
        level = match.group(2).upper()
        message = match.group(3)
        return {
            'timestamp': timestamp,
            'level': level,
            'message': message,
            'source': source
        }
    
    # Pattern 3: [LEVEL] message (no timestamp)
    pattern3 = r'\[(\w+)\]\s*(.+)'
    match = re.match(pattern3, line)
    if match:
        level = match.group(1).upper()
        message = match.group(2)
        return {
            'timestamp': timestamp,
            'level': level,
            'message': message,
            'source': source
        }
    
    # Pattern 4: LEVEL: message
    pattern4 = r'(\w+):\s*(.+)'
    match = re.match(pattern4, line)
    if match:
        potential_level = match.group(1).upper()
        if potential_level in ['ERROR', 'WARN', 'WARNING', 'INFO', 'DEBUG']:
            level = 'WARN' if potential_level == 'WARNING' else potential_level
            message = match.group(2)
            return {
                'timestamp': timestamp,
                'level': level,
                'message': message,
                'source': source
            }
    
    # Default: treat entire line as INFO message
    return {
        'timestamp': timestamp,
        'level': level,
        'message': message,
        'source': source
    }