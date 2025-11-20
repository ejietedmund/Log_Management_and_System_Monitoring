"""
Log Watcher - Week 2 component for real-time file monitoring
"""
import os
import time
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from parser import parse_log_line


class LogFileHandler(FileSystemEventHandler):
    """Handler for file system events on log files"""
    
    def __init__(self, filepath, callback):
        """
        Initialize handler
        
        Args:
            filepath: Path to log file
            callback: Function to call with parsed log entries
        """
        self.filepath = filepath
        self.callback = callback
        self.file_position = 0
        
        # Read existing file content
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                f.seek(0, 2)  # Seek to end
                self.file_position = f.tell()
    
    def on_modified(self, event):
        """Called when file is modified"""
        if event.src_path.endswith(os.path.basename(self.filepath)):
            self.read_new_lines()
    
    def read_new_lines(self):
        """Read new lines from the log file"""
        try:
            with open(self.filepath, 'r') as f:
                f.seek(self.file_position)
                new_lines = f.readlines()
                self.file_position = f.tell()
                
                for line in new_lines:
                    parsed = parse_log_line(line, source=os.path.basename(self.filepath))
                    if parsed:
                        self.callback(parsed)
        except Exception:
            pass  # File might be temporarily unavailable


class LogWatcher:
    """Watches multiple log files for changes"""
    
    def __init__(self, log_callback):
        """
        Initialize log watcher
        
        Args:
            log_callback: Function to call with parsed log entries
        """
        self.log_callback = log_callback
        self.observers = []
        self.watched_files = []
        self.running = False
    
    def add_file(self, filepath):
        """
        Add a file to watch
        
        Args:
            filepath: Path to log file to monitor
        """
        if filepath in self.watched_files:
            return
        
        self.watched_files.append(filepath)
        
        # Create directory observer
        directory = os.path.dirname(filepath) or '.'
        handler = LogFileHandler(filepath, self.log_callback)
        
        observer = Observer()
        observer.schedule(handler, directory, recursive=False)
        self.observers.append(observer)
        
        if self.running:
            observer.start()
    
    def start(self):
        """Start watching all files"""
        self.running = True
        for observer in self.observers:
            observer.start()
    
    def stop(self):
        """Stop watching all files"""
        self.running = False
        for observer in self.observers:
            observer.stop()
            observer.join()
    
    def read_initial_logs(self, num_lines=100):
        """
        Read the last N lines from each watched file
        
        Args:
            num_lines: Number of lines to read from end of each file
        """
        for filepath in self.watched_files:
            try:
                with open(filepath, 'r') as f:
                    # Read last N lines
                    lines = f.readlines()
                    start_idx = max(0, len(lines) - num_lines)
                    
                    for line in lines[start_idx:]:
                        parsed = parse_log_line(line, source=os.path.basename(filepath))
                        if parsed:
                            self.log_callback(parsed)
            except Exception:
                pass  # File might not exist yet