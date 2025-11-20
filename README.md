# Log Management & System Monitoring Dashboard

A real-time terminal UI (TUI) dashboard for monitoring, filtering, and alerting on log files.

## 📁 Project Structure

```
.
├── main.py                  # Main application entry point
├── dashboard.py             # TUI dashboard using curses
├── buffer.py                # Log buffer with filtering
├── alerts.py                # Alert management system
├── watcher.py               # Real-time file monitoring (Week 2)
├── parser.py                # Log parsing (Week 1)
├── generate_test_logs.py    # Test log generator
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required:**
- `watchdog` - File system monitoring library
- Python 3.7+ with `curses` (included in standard library on Linux/Mac)

### 2. Generate Test Logs

Create initial test log file:
```bash
python generate_test_logs.py init app.log 200
```

Start continuous log generation (in a separate terminal):
```bash
python generate_test_logs.py continuous app.log 0.5
```

Or use burst mode for testing alerts:
```bash
python generate_test_logs.py burst app.log 2
```

## 🎯 Running the Dashboard

### Basic Usage

Monitor a single file:
```bash
python main.py app.log
```

Monitor multiple files:
```bash
python main.py app.log error.log system.log
```

Custom buffer size:
```bash
python main.py --buffer 5000 app.log
```

### Full Example Workflow

```bash
# Terminal 1: Generate test logs
python generate_test_logs.py init app.log 100
python generate_test_logs.py continuous app.log 1

# Terminal 2: Run dashboard
python main.py app.log
```

## ⌨️ Dashboard Controls

| Key | Action |
|-----|--------|
| `f` | Cycle log level filter (ALL → ERROR → WARN → INFO → ALL) |
| `/` | Enter search mode (type keyword, press Enter) |
| `a` | Add alert rule (enter regex pattern, press Enter) |
| `t` | Set time window filter (enter seconds, press Enter) |
| `c` | Clear all filters and search terms |
| `p` | Pause/resume auto-scrolling |
| `↑/↓` | Scroll up/down (when paused) |
| `q` | Quit application |
| `Esc` | Cancel input mode |

## 🎨 Features

### 1. **Color-Coded Logs**
- 🔴 **ERROR** - Red
- 🟡 **WARN** - Yellow
- 🟢 **INFO** - Green

### 2. **Real-Time Monitoring**
- Automatically tails log files using `watchdog`
- Displays new entries as they're written
- Auto-scrolls like `tail -f`

### 3. **Filtering & Search**
- **Level Filter**: Show only ERROR, WARN, or INFO logs
- **Keyword Search**: Case-insensitive text search
- **Time Window**: Show only logs from last N seconds
- **Combined Filters**: All filters work together

### 4. **Alert System**
- Define regex patterns for alerts
- Visual popup when pattern matches
- Logs alerts to `alerts.log` with timestamps
- Recent alerts displayed in status bar

### 5. **Interactive Dashboard**
- Header shows active filters and stats
- Footer displays alert count and status
- Pause scrolling to review logs
- Scroll through history when paused

## 📋 Example Use Cases

### Filter Critical Errors
1. Press `f` until filter shows "ERROR"
2. Only error logs displayed

### Search for Specific User
1. Press `/`
2. Type `user123`
3. Press Enter
4. Only logs mentioning "user123" shown

### Alert on Database Errors
1. Press `a`
2. Type `database.*failed|connection.*timeout`
3. Press Enter
4. Red popup appears when pattern matches

### View Last 5 Minutes
1. Press `t`
2. Type `300` (seconds)
3. Press Enter
4. Only shows logs from last 5 minutes

### Combined Filtering
1. Press `f` to filter ERROR
2. Press `/` and search for "API"
3. Press `t` and enter `600`
4. Result: Only ERROR logs containing "API" from last 10 minutes

## 🔧 Testing the Dashboard

### Test Scenario 1: Basic Monitoring
```bash
# Generate initial logs
python generate_test_logs.py init test.log 50

# In another terminal, start continuous generation
python generate_test_logs.py continuous test.log 0.5

# Run dashboard
python main.py test.log
```

Watch logs appear in real-time with color coding.

### Test Scenario 2: Filtering
1. Run dashboard with test logs
2. Press `f` multiple times to cycle filters
3. Press `/`, type "memory", press Enter
4. Observe filtered results

### Test Scenario 3: Alerts
1. Press `a`
2. Enter pattern: `failed|error|critical`
3. Press Enter
4. Wait for matching logs - red popup appears
5. Check `alerts.log` for logged alerts

### Test Scenario 4: Multiple Files
```bash
# Create multiple log files
python generate_test_logs.py init app.log 100
python generate_test_logs.py init errors.log 50

# Monitor both
python main.py app.log errors.log

# In separate terminals, generate logs for both
python generate_test_logs.py continuous app.log 1
python generate_test_logs.py continuous errors.log 2
```

## 📊 Log Format Support

The parser supports multiple common formats:

```
[2025-01-15 10:30:45] [ERROR] Database connection failed
2025-01-15 10:30:45 ERROR: User authentication failed
[ERROR] Critical system error
ERROR: Something went wrong
```

## 🔍 Alert Log Output

When alerts trigger, they're written to `alerts.log`:

```
[2025-01-15 10:35:22] ALERT: Pattern 'database.*failed' matched
  Log: [ERROR] Database connection failed after 3 retries
  Source: app.log

[2025-01-15 10:37:18] ALERT: Pattern 'memory' matched
  Log: [WARN] High memory usage: 95%
  Source: system.log
```

## 🎁 Optional Enhancements

The codebase includes foundation for these features (implement as needed):

### Export Filtered Logs
Add to `dashboard.py`:
```python
elif key == ord('e'):
    logs = self.log_buffer.get_filtered_logs()
    with open('filtered_export.log', 'w') as f:
        for log in logs:
            f.write(f"{log['timestamp']} [{log['level']}] {log['message']}\n")
```

### Pause/Resume (Already Implemented!)
Press `p` to pause auto-scrolling, use arrow keys to scroll.

### Color Themes
Modify `init_colors()` in `dashboard.py` to change color scheme.

## 🐛 Troubleshooting

**Issue**: Dashboard not showing colors
- **Solution**: Ensure terminal supports colors (most Linux terminals do)

**Issue**: Logs not appearing
- **Solution**: Check file permissions, ensure files exist

**Issue**: `curses` errors on Windows
- **Solution**: Use WSL or Linux environment (curses has limited Windows support)

**Issue**: High CPU usage
- **Solution**: Reduce log generation speed or increase refresh interval

## 📝 System Requirements

- **OS**: Linux, macOS, or WSL on Windows
- **Python**: 3.7 or higher
- **Terminal**: Color support recommended
- **Dependencies**: watchdog library

## 🎓 Capstone Project Integration

This Week 3 deliverable builds on:
- **Week 1**: Log parser (`parser.py`)
- **Week 2**: Real-time watcher (`watcher.py`)
- **Week 3**: Dashboard, filtering, alerts (new components)

All components work together through `main.py` which:
1. Initializes log buffer and alert manager
2. Sets up file watchers for specified logs
3. Launches the TUI dashboard
4. Coordinates real-time log flow from watchers → buffer → dashboard

## 🚀 Next Steps

To extend this project:
1. Add log aggregation from remote servers
2. Implement log rotation handling
3. Add metrics/statistics dashboard
4. Create web-based dashboard alternative
5. Add database persistence
6. Implement log compression

