"""
Dashboard - Terminal UI for real-time log viewing
"""
import curses
import threading
import time
from datetime import datetime


class Dashboard:
    """Curses-based TUI dashboard for log monitoring"""
    
    def __init__(self, log_buffer, alert_manager):
        """
        Initialize the dashboard
        
        Args:
            log_buffer: LogBuffer instance
            alert_manager: AlertManager instance
        """
        self.log_buffer = log_buffer
        self.alert_manager = alert_manager
        self.running = True
        self.screen = None
        self.input_mode = None  # None, 'search', 'alert', 'time'
        self.input_buffer = ""
        self.scroll_offset = 0
        self.paused = False
        self.show_alert_popup = False
        self.alert_popup_message = ""
        self.alert_popup_time = 0
        self.show_help = False
        self.paused_log_snapshot = []  # Store logs when paused
        
        # Color pairs
        self.COLOR_ERROR = 1
        self.COLOR_WARN = 2
        self.COLOR_INFO = 3
        self.COLOR_HEADER = 4
        self.COLOR_ALERT = 5
        
    def init_colors(self):
        """Initialize color pairs for different log levels"""
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(self.COLOR_ERROR, curses.COLOR_RED, -1)
        curses.init_pair(self.COLOR_WARN, curses.COLOR_YELLOW, -1)
        curses.init_pair(self.COLOR_INFO, curses.COLOR_GREEN, -1)
        curses.init_pair(self.COLOR_HEADER, curses.COLOR_CYAN, -1)
        curses.init_pair(self.COLOR_ALERT, curses.COLOR_WHITE, curses.COLOR_RED)
    
    def get_color_for_level(self, level):
        """Get color pair for a log level"""
        if level == "ERROR":
            return curses.color_pair(self.COLOR_ERROR)
        elif level == "WARN":
            return curses.color_pair(self.COLOR_WARN)
        elif level == "INFO":
            return curses.color_pair(self.COLOR_INFO)
        return curses.A_NORMAL
    
    def run(self, stdscr):
        """Main dashboard loop (called by curses.wrapper)"""
        self.screen = stdscr
        self.init_colors()
        curses.curs_set(0)  # Hide cursor
        stdscr.nodelay(1)  # Non-blocking input
        stdscr.timeout(100)  # Refresh every 100ms
        
        # Enable double buffering to reduce flicker
        if hasattr(curses, 'use_env'):
            curses.use_env(False)
        
        while self.running:
            try:
                self.draw()
                self.handle_input()
                time.sleep(0.05)
            except KeyboardInterrupt:
                self.running = False
            except Exception:
                pass  # Continue on any draw errors
    
    def draw(self):
        """Draw the entire dashboard"""
        # Use erase() instead of clear() to reduce flicker
        self.screen.erase()
        height, width = self.screen.getmaxyx()
        
        # Draw header (top 4 lines)
        header_lines = self.get_header_lines()
        for i, line in enumerate(header_lines[:4]):
            if i < height:
                self.screen.addstr(i, 0, line[:width-1], curses.color_pair(self.COLOR_HEADER))
        
        # Draw separator
        if height > 4:
            self.screen.addstr(4, 0, "─" * (width-1))
        
        # Draw logs (from line 5 onwards)
        log_start = 5
        log_area_height = height - log_start - 2  # Reserve 2 lines for footer
        
        if log_area_height > 0:
            # Get logs based on pause state
            if self.paused:
                # Show snapshot from when pause was triggered
                logs = self.paused_log_snapshot
            else:
                # Get current filtered logs
                logs = self.log_buffer.get_filtered_logs()
            
            # Calculate which logs to show
            if not self.paused:
                # Auto-scroll to bottom
                start_idx = max(0, len(logs) - log_area_height)
            else:
                start_idx = max(0, len(logs) - log_area_height - self.scroll_offset)
            
            end_idx = min(len(logs), start_idx + log_area_height)
            visible_logs = logs[start_idx:end_idx]
            
            # Draw logs
            for i, log in enumerate(visible_logs):
                line_num = log_start + i
                if line_num >= height - 2:
                    break
                
                log_line = self.format_log_line(log, width - 1)
                color = self.get_color_for_level(log['level'])
                
                try:
                    self.screen.addstr(line_num, 0, log_line, color)
                except curses.error:
                    pass  # Ignore if line doesn't fit
        
        # Draw footer (status line)
        footer_line = height - 2
        if footer_line > 0:
            status = self.get_status_line(width)
            try:
                self.screen.addstr(footer_line, 0, status[:width-1], curses.A_REVERSE)
            except curses.error:
                pass
        
        # Draw input line if in input mode
        if self.input_mode:
            input_line = height - 1
            prompt = self.get_input_prompt()
            try:
                self.screen.addstr(input_line, 0, prompt + self.input_buffer)
                curses.curs_set(1)  # Show cursor
            except curses.error:
                pass
        else:
            curses.curs_set(0)  # Hide cursor
        
        # Draw alert popup if active
        if self.show_alert_popup and time.time() - self.alert_popup_time < 3:
            self.draw_alert_popup()
        else:
            self.show_alert_popup = False
        
        # Draw help screen if active
        if self.show_help:
            self.draw_help_screen()
        
        # Use noutrefresh() + doupdate() for smoother rendering
        self.screen.noutrefresh()
        curses.doupdate()
    
    def get_header_lines(self):
        """Generate header lines with filter info"""
        filters = self.log_buffer.get_filter_info()
        total = self.log_buffer.get_count()
        filtered = len(self.log_buffer.get_filtered_logs())
        
        lines = [
            f"╔══════════════════════════════════════════════════════════════╗",
            f"║  LOG MONITORING DASHBOARD  |  Total: {total}  |  Shown: {filtered}",
            f"║  Filter: {filters['level']}  |  Search: '{filters['search'] or 'None'}'  |  Time: {filters['time_window'] or 'All'}",
            f"║  [f]Filter [/]Search [a]Alert [t]Time [c]Clear [p]Pause [q]Quit"
        ]
        return lines
    
    def format_log_line(self, log, max_width):
        """Format a single log entry for display"""
        timestamp = log.get('timestamp', '')[:19]  # Trim microseconds
        level = log.get('level', 'INFO').ljust(5)
        source = log.get('source', 'unknown')
        message = log.get('message', '')
        
        # Truncate if too long
        available = max_width - len(timestamp) - len(level) - 3
        if len(message) > available:
            message = message[:available-3] + "..."
        
        return f"{timestamp} [{level}] {message}"
    
    def get_status_line(self, width):
        """Generate status line"""
        rules = self.alert_manager.get_rules()
        alerts = self.alert_manager.get_recent_alerts()
        
        status = f" Alerts: {len(alerts)} | Rules: {len(rules)} | "
        if self.paused:
            status += "PAUSED | "
        status += "Press 'h' for help "
        
        return status.ljust(width)
    
    def get_input_prompt(self):
        """Get prompt for current input mode"""
        if self.input_mode == 'search':
            return "Search: "
        elif self.input_mode == 'alert':
            return "Alert pattern (regex): "
        elif self.input_mode == 'time':
            return "Time window (seconds): "
        return ""
    
    def draw_alert_popup(self):
        """Draw alert notification popup"""
        height, width = self.screen.getmaxyx()
        
        # Create popup in center
        popup_height = 5
        popup_width = min(60, width - 4)
        start_y = (height - popup_height) // 2
        start_x = (width - popup_width) // 2
        
        # Draw popup box
        for i in range(popup_height):
            try:
                self.screen.addstr(
                    start_y + i, 
                    start_x, 
                    " " * popup_width, 
                    curses.color_pair(self.COLOR_ALERT) | curses.A_BOLD
                )
            except curses.error:
                pass
        
        # Draw message
        title = "⚠ ALERT TRIGGERED ⚠"
        msg_lines = [
            title.center(popup_width),
            "",
            self.alert_popup_message[:popup_width-2].center(popup_width)
        ]
        
        for i, line in enumerate(msg_lines):
            try:
                self.screen.addstr(
                    start_y + i + 1,
                    start_x,
                    line,
                    curses.color_pair(self.COLOR_ALERT) | curses.A_BOLD
                )
            except curses.error:
                pass
    
    def draw_help_screen(self):
        """Draw help overlay"""
        height, width = self.screen.getmaxyx()
        
        help_text = [
            "╔═══════════════════════════════════════════════════════════╗",
            "║                     KEYBOARD CONTROLS                     ║",
            "╠═══════════════════════════════════════════════════════════╣",
            "║  f  - Cycle log level filter (ALL→ERROR→WARN→INFO→ALL)    ║",
            "║  /  - Enter search mode (type keyword, press Enter)       ║",
            "║  a  - Add alert rule (enter regex pattern)                ║",
            "║  t  - Set time window filter (enter seconds)              ║",
            "║  c  - Clear all filters and search terms                  ║",
            "║  p  - Pause/Resume (freezes display, scroll with ↑↓)      ║",
            "║  ↑  - Scroll up (when paused)                             ║",
            "║  ↓  - Scroll down (when paused)                           ║",
            "║  h  - Toggle this help screen                             ║",
            "║  q  - Quit application                                    ║",
            "║ Esc - Cancel input mode                                   ║",
            "╠═══════════════════════════════════════════════════════════╣",
            "║                      LOG LEVEL COLORS                     ║",
            "╠═══════════════════════════════════════════════════════════╣",
            "║  ERROR - Red    |    WARN - Yellow    |    INFO - Green   ║",
            "╠═══════════════════════════════════════════════════════════╣",
            "║                    Press 'h' to close                     ║",
            "╚═══════════════════════════════════════════════════════════╝",
        ]
        
        # Calculate position (center of screen)
        help_height = len(help_text)
        help_width = len(help_text[0])
        start_y = max(0, (height - help_height) // 2)
        start_x = max(0, (width - help_width) // 2)
        
        # Draw help screen
        for i, line in enumerate(help_text):
            y_pos = start_y + i
            if y_pos < height:
                try:
                    # Draw background
                    self.screen.addstr(y_pos, start_x, " " * min(help_width, width - start_x), 
                                     curses.color_pair(self.COLOR_HEADER) | curses.A_BOLD)
                    # Draw text
                    self.screen.addstr(y_pos, start_x, line[:width - start_x], 
                                     curses.color_pair(self.COLOR_HEADER) | curses.A_BOLD)
                except curses.error:
                    pass
    
    def trigger_alert_popup(self, message):
        """Show an alert popup"""
        self.show_alert_popup = True
        self.alert_popup_message = message
        self.alert_popup_time = time.time()
    
    def handle_input(self):
        """Handle keyboard input"""
        try:
            key = self.screen.getch()
            
            if key == -1:  # No input
                return
            
            # Handle input mode
            if self.input_mode:
                self.handle_input_mode(key)
            else:
                self.handle_command_mode(key)
                
        except Exception:
            pass
    
    def handle_input_mode(self, key):
        """Handle input when in input mode"""
        if key == 10 or key == 13:  # Enter
            self.process_input()
            self.input_mode = None
            self.input_buffer = ""
        elif key == 27:  # Escape
            self.input_mode = None
            self.input_buffer = ""
        elif key == curses.KEY_BACKSPACE or key == 127 or key == 8:
            self.input_buffer = self.input_buffer[:-1]
        elif 32 <= key <= 126:  # Printable characters
            self.input_buffer += chr(key)
    
    def handle_command_mode(self, key):
        """Handle input when in command mode"""
        if key == ord('q'):
            self.running = False
        elif key == ord('h'):
            self.show_help = not self.show_help
        elif key == ord('f'):
            self.cycle_level_filter()
        elif key == ord('/'):
            self.input_mode = 'search'
            self.input_buffer = ""
        elif key == ord('a'):
            self.input_mode = 'alert'
            self.input_buffer = ""
        elif key == ord('t'):
            self.input_mode = 'time'
            self.input_buffer = ""
        elif key == ord('c'):
            self.log_buffer.clear_filters()
        elif key == ord('p'):
            self.paused = not self.paused
            if self.paused:
                # Take snapshot of current logs when pausing
                self.paused_log_snapshot = self.log_buffer.get_filtered_logs().copy()
                self.scroll_offset = 0
            else:
                # Clear snapshot when resuming
                self.paused_log_snapshot = []
        elif key == curses.KEY_UP:
            if self.paused:
                self.scroll_offset += 1
        elif key == curses.KEY_DOWN:
            if self.paused:
                self.scroll_offset = max(0, self.scroll_offset - 1)
    
    def cycle_level_filter(self):
        """Cycle through log level filters"""
        current = self.log_buffer.level_filter
        levels = ["ALL", "ERROR", "WARN", "INFO"]
        current_idx = levels.index(current)
        next_idx = (current_idx + 1) % len(levels)
        self.log_buffer.set_level_filter(levels[next_idx])
    
    def process_input(self):
        """Process input based on current mode"""
        if self.input_mode == 'search':
            self.log_buffer.set_search_term(self.input_buffer)
        elif self.input_mode == 'alert':
            if self.alert_manager.add_rule(self.input_buffer):
                self.trigger_alert_popup(f"Alert rule added: {self.input_buffer}")
            else:
                self.trigger_alert_popup("Invalid regex pattern!")
        elif self.input_mode == 'time':
            try:
                seconds = int(self.input_buffer)
                self.log_buffer.set_time_window(seconds)
            except ValueError:
                self.trigger_alert_popup("Invalid number!")
    
    def stop(self):
        """Stop the dashboard"""
        self.running = False