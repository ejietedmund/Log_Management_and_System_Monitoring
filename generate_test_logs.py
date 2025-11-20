#!/usr/bin/env python3
"""
Test Log Generator - Creates sample log files for testing
"""
import random
import time
from datetime import datetime
import sys


LOG_MESSAGES = {
    'ERROR': [
        "Database connection failed",
        "Failed to authenticate user",
        "Out of memory exception",
        "File not found: /etc/config.yml",
        "Critical: Service unavailable",
        "Unhandled exception in module",
        "Connection timeout after 30s",
        "Invalid input parameter",
    ],
    'WARN': [
        "High memory usage: 85%",
        "Deprecated API call detected",
        "Slow query detected (2.5s)",
        "Cache miss rate above threshold",
        "Retry attempt 3 of 5",
        "Configuration missing, using defaults",
        "SSL certificate expires in 7 days",
        "Queue size approaching limit",
    ],
    'INFO': [
        "User logged in successfully",
        "Request processed in 125ms",
        "Cache hit ratio: 87%",
        "Backup completed successfully",
        "Service started on port 8080",
        "Configuration loaded from file",
        "Health check passed",
        "Scheduled task completed",
    ]
}


def generate_log_line(level=None):
    """Generate a random log line"""
    if level is None:
        level = random.choices(
            ['INFO', 'WARN', 'ERROR'],
            weights=[70, 20, 10]
        )[0]
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    message = random.choice(LOG_MESSAGES[level])
    
    # Use format 1: [timestamp] [level] message
    return f"[{timestamp}] [{level}] {message}\n"


def generate_logs_continuous(filename, interval=1.0, burst=False):
    """
    Generate logs continuously
    
    Args:
        filename: Output file path
        interval: Seconds between log entries (or bursts)
        burst: If True, occasionally write multiple logs at once
    """
    print(f"Generating logs to {filename}")
    print(f"Interval: {interval}s, Burst mode: {burst}")
    print("Press Ctrl+C to stop\n")
    
    count = 0
    try:
        with open(filename, 'a') as f:
            while True:
                # Decide how many logs to write
                if burst and random.random() < 0.3:
                    num_logs = random.randint(3, 10)
                    print(f"Writing burst of {num_logs} logs...")
                else:
                    num_logs = 1
                
                # Write logs
                for _ in range(num_logs):
                    line = generate_log_line()
                    f.write(line)
                    f.flush()
                    count += 1
                    
                    if count % 10 == 0:
                        print(f"Generated {count} logs...")
                
                time.sleep(interval)
                
    except KeyboardInterrupt:
        print(f"\nStopped. Generated {count} total logs.")


def generate_initial_logs(filename, num_lines=100):
    """
    Generate initial log file with N lines
    
    Args:
        filename: Output file path
        num_lines: Number of log lines to generate
    """
    print(f"Generating {num_lines} initial logs to {filename}...")
    
    with open(filename, 'w') as f:
        for i in range(num_lines):
            line = generate_log_line()
            f.write(line)
            
            if (i + 1) % 20 == 0:
                print(f"  {i + 1}/{num_lines} lines written")
    
    print(f"Done! Created {filename}")


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Generate initial file:    python generate_test_logs.py init <filename> [num_lines]")
        print("  Continuous generation:    python generate_test_logs.py continuous <filename> [interval]")
        print("  Burst mode:               python generate_test_logs.py burst <filename> [interval]")
        print()
        print("Examples:")
        print("  python generate_test_logs.py init app.log 200")
        print("  python generate_test_logs.py continuous app.log 0.5")
        print("  python generate_test_logs.py burst app.log 2")
        sys.exit(1)
    
    mode = sys.argv[1]
    
    if mode == 'init':
        filename = sys.argv[2] if len(sys.argv) > 2 else 'test.log'
        num_lines = int(sys.argv[3]) if len(sys.argv) > 3 else 100
        generate_initial_logs(filename, num_lines)
    
    elif mode == 'continuous':
        filename = sys.argv[2] if len(sys.argv) > 2 else 'test.log'
        interval = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        generate_logs_continuous(filename, interval, burst=False)
    
    elif mode == 'burst':
        filename = sys.argv[2] if len(sys.argv) > 2 else 'test.log'
        interval = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
        generate_logs_continuous(filename, interval, burst=True)
    
    else:
        print(f"Unknown mode: {mode}")
        sys.exit(1)


if __name__ == "__main__":
    main()