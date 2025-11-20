#!/usr/bin/env python3
"""
Main Application - Week 3 Log Monitoring Dashboard
Integrates log parsing, watching, buffering, alerts, and TUI dashboard
"""
import sys
import curses
import threading
import time
import argparse
from buffer import LogBuffer
from alerts import AlertManager
from dashboard import Dashboard
from watcher import LogWatcher


class LogMonitorApp:
    """Main application coordinator"""
    
    def __init__(self, log_files, buffer_size=1000):
        """
        Initialize the application
        
        Args:
            log_files: List of log file paths to monitor
            buffer_size: Maximum logs to keep in memory
        """
        self.log_buffer = LogBuffer(max_size=buffer_size)
        self.alert_manager = AlertManager(alert_log_file="alerts.log")
        self.dashboard = Dashboard(self.log_buffer, self.alert_manager)
        self.watcher = LogWatcher(self.on_new_log)
        
        # Add files to watcher
        for filepath in log_files:
            self.watcher.add_file(filepath)
        
        self.alert_check_thread = None
        self.alert_check_running = False
    
    def on_new_log(self, log_entry):
        """
        Callback when a new log is detected
        
        Args:
            log_entry: Parsed log dict
        """
        # Add to buffer
        self.log_buffer.add_log(log_entry)
        
        # Check for alerts
        matches = self.alert_manager.check_log(log_entry)
        if matches:
            alert_msg = f"Pattern matched: {matches[0]}"
            self.dashboard.trigger_alert_popup(alert_msg)
    
    def start_alert_checker(self):
        """Start background thread to periodically check for alerts"""
        self.alert_check_running = True
        
        def check_loop():
            while self.alert_check_running:
                # This thread is for any periodic alert checks
                # Currently alerts are checked immediately in on_new_log
                time.sleep(1)
        
        self.alert_check_thread = threading.Thread(target=check_loop, daemon=True)
        self.alert_check_thread.start()
    
    def run(self):
        """Run the application"""
        try:
            # Read initial logs from files
            print("Loading initial logs...")
            self.watcher.read_initial_logs(num_lines=100)
            
            # Start watching files
            print("Starting log watchers...")
            self.watcher.start()
            
            # Start alert checker
            self.start_alert_checker()
            
            # Run dashboard (blocking)
            print("Starting dashboard...")
            time.sleep(0.5)  # Brief delay to let watchers initialize
            curses.wrapper(self.dashboard.run)
            
        except KeyboardInterrupt:
            pass
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("\nShutting down...")
        self.alert_check_running = False
        self.watcher.stop()
        print("Done.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Real-time Log Monitoring Dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s app.log                    # Monitor single file
  %(prog)s app.log error.log          # Monitor multiple files
  %(prog)s /var/log/syslog            # Monitor system log
  %(prog)s --buffer 5000 app.log      # Custom buffer size

Dashboard Controls:
  f       - Cycle log level filter (ALL → ERROR → WARN → INFO)
  /       - Enter search mode
  a       - Add alert rule (regex pattern)
  t       - Set time window filter
  c       - Clear all filters
  p       - Pause/resume scrolling
  q       - Quit
  ↑/↓     - Scroll (when paused)
        """
    )
    
    parser.add_argument(
        'files',
        nargs='+',
        help='Log files to monitor'
    )
    
    parser.add_argument(
        '--buffer',
        type=int,
        default=1000,
        help='Maximum number of logs to keep in memory (default: 1000)'
    )
    
    args = parser.parse_args()
    
    # Validate files
    print(f"Monitoring {len(args.files)} file(s):")
    for filepath in args.files:
        print(f"  - {filepath}")
    
    # Create and run app
    app = LogMonitorApp(args.files, buffer_size=args.buffer)
    app.run()


if __name__ == "__main__":
    main()