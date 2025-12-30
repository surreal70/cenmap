#!/usr/bin/env python3
"""
NMAP Terminal GUI - Zenmap Alternative

A curses-based terminal interface for nmap, providing a user-friendly 
alternative to Zenmap that runs entirely in the terminal.

Author: Engineered by Andreas Huemmer [andreas.huemmer@adminsend.de]
Copyright: (c) 2025 Andreas Huemmer
Version: 0.2.0
License: MIT

Changelog:
- 0.2.0 (2025-01-01): Added progress indicator, enhanced UI, applied development standards
- 0.1.0 (2024-12-30): Initial release with basic nmap GUI functionality
"""

import curses
import threading
import time
import subprocess
import json
import re
from typing import Dict, List, Optional, Tuple

__version__ = "0.2.0"
__author__ = "Andreas Huemmer"
__email__ = "andreas.huemmer@adminsend.de"
__license__ = "MIT"

class NmapGUI:
    def __init__(self):
        self.stdscr = None
        self.height = 0
        self.width = 0
        self.current_scan = None
        self.scan_results = []
        self.scan_history = []
        self.current_menu = 0
        self.scroll_pos = 0
        self.target = ""
        self.scan_type = "Quick scan"
        self.scan_options = {
            "Quick scan": "-T4 -F",
            "Intense scan": "-T4 -A -v",
            "Intense scan plus UDP": "-sS -sU -T4 -A -v",
            "Intense scan, all TCP ports": "-p 1-65535 -T4 -A -v",
            "Ping scan": "-sn",
            "TCP SYN scan": "-sS",
            "TCP connect scan": "-sT",
            "UDP scan": "-sU",
            "OS detection": "-O",
            "Service version detection": "-sV"
        }
        self.running_scan = False
        self.scan_output = []
        self.scan_start_time = None
        self.scan_progress = 0
        self.estimated_hosts = 0
        self.scanned_hosts = 0
        self.current_host = ""
        
    def init_colors(self):
        """Initialize color pairs for the interface"""
        curses.start_color()
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLUE)    # Header
        curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_WHITE)   # Selected
        curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)   # Success
        curses.init_pair(4, curses.COLOR_RED, curses.COLOR_BLACK)     # Error
        curses.init_pair(5, curses.COLOR_YELLOW, curses.COLOR_BLACK)  # Warning
        curses.init_pair(6, curses.COLOR_CYAN, curses.COLOR_BLACK)    # Info
        
    def draw_header(self):
        """Draw the application header"""
        title = "NMAP Terminal GUI - Zenmap Alternative"
        if len(title) > self.width:
            title = title[:self.width-1]
        self.stdscr.attron(curses.color_pair(1))
        self.stdscr.addstr(0, 0, title.center(self.width)[:self.width])
        self.stdscr.attroff(curses.color_pair(1))
        
    def draw_menu(self):
        """Draw the main menu"""
        menu_items = [
            "1. New Scan",
            "2. View Results", 
            "3. Scan History",
            "4. Help",
            "5. Quit"
        ]
        
        start_y = 3
        for i, item in enumerate(menu_items):
            if i == self.current_menu:
                self.stdscr.attron(curses.color_pair(2))
            self.stdscr.addstr(start_y + i, 2, item)
            if i == self.current_menu:
                self.stdscr.attroff(curses.color_pair(2))
                
    def draw_scan_form(self):
        """Draw the scan configuration form"""
        self.stdscr.clear()
        self.draw_header()
        
        # Title
        self.stdscr.addstr(2, 2, "Configure Scan", curses.A_BOLD)
        
        # Target input
        target_display = f"Target: {self.target}"
        self.stdscr.addstr(4, 2, target_display[:self.width-4])
        self.stdscr.addstr(5, 2, "Enter target (IP, hostname, or range):"[:self.width-4])
        
        # Scan type selection
        scan_type_display = f"Scan Type: {self.scan_type}"
        self.stdscr.addstr(7, 2, scan_type_display[:self.width-4])
        self.stdscr.addstr(8, 2, "Available scan types:"[:self.width-4])
        
        y_pos = 9
        for i, scan_name in enumerate(self.scan_options.keys()):
            if y_pos + i < self.height - 5:  # Leave space for instructions
                prefix = "-> " if scan_name == self.scan_type else "   "
                display_text = f"{prefix}{scan_name}"
                self.stdscr.addstr(y_pos + i, 4, display_text[:self.width-6])
            
        # Instructions
        instructions = [
            "",
            "Instructions:",
            "- Enter target, then press TAB to select scan type",
            "- Use UP/DOWN arrows to select scan type",
            "- Press ENTER to start scan",
            "- Press ESC to return to main menu"
        ]
        
        start_y = y_pos + len(self.scan_options) + 1
        for i, instruction in enumerate(instructions):
            if start_y + i < self.height - 1:
                self.stdscr.addstr(start_y + i, 2, instruction[:self.width-4])
            
    def draw_scan_results(self):
        """Draw scan results"""
        self.stdscr.clear()
        self.draw_header()
        
        if self.running_scan:
            # Calculate elapsed time
            elapsed = time.time() - self.scan_start_time if self.scan_start_time else 0
            elapsed_str = f"{int(elapsed//60):02d}:{int(elapsed%60):02d}"
            
            # Ensure minimum progress based on elapsed time (more conservative fallback)
            if elapsed > 0:
                # Adjust time-based progress based on scan complexity
                scan_complexity = 1.0
                if "intense" in self.scan_type.lower():
                    scan_complexity = 3.0  # Intense scans take longer
                elif "udp" in self.scan_type.lower():
                    scan_complexity = 4.0  # UDP scans are slowest
                elif "all tcp ports" in self.scan_type.lower():
                    scan_complexity = 5.0  # Full port scans take longest
                
                # Conservative time-based progress
                expected_duration = 60 * scan_complexity  # Base duration in seconds
                time_progress = min(elapsed / expected_duration, 0.85)
                
                # Only use time-based progress if it's higher than current progress
                # and current progress hasn't moved in a while
                if time_progress > self.scan_progress:
                    self.scan_progress = min(time_progress, 0.85)
            
            # Show scan status with progress
            status_line = f"Scan in progress... (Elapsed: {elapsed_str})"
            self.stdscr.addstr(2, 2, status_line[:self.width-4], curses.color_pair(5))
            
            # Draw progress bar
            progress_width = min(50, self.width - 6)
            self.draw_progress_bar(4, 2, progress_width, self.scan_progress)
            
            # Show progress details
            progress_info = f"Progress: {int(self.scan_progress * 100)}% | Hosts: {self.scanned_hosts}"
            if self.estimated_hosts > 1:
                progress_info += f"/{self.estimated_hosts}"
            self.stdscr.addstr(6, 2, progress_info[:self.width-4])
            
            # Show current host being scanned
            if self.current_host:
                current_display = f"Current: {self.current_host}"
                self.stdscr.addstr(7, 2, current_display[:self.width-4], curses.color_pair(6))
            
            # Show real-time output (reduced space due to progress info)
            start_y = 9
            max_lines = self.height - 12
            
            display_lines = self.scan_output[-max_lines:] if len(self.scan_output) > max_lines else self.scan_output
            
            for i, line in enumerate(display_lines):
                if start_y + i < self.height - 2:
                    # Truncate long lines
                    display_line = line[:self.width-4] if len(line) > self.width-4 else line
                    try:
                        self.stdscr.addstr(start_y + i, 2, display_line)
                    except curses.error:
                        pass  # Ignore drawing errors
                    
            self.stdscr.addstr(self.height - 2, 2, "Press 'q' to stop scan, ESC to return to menu"[:self.width-4])
            
        elif self.scan_results and hasattr(self, '_scan_just_finished') and self._scan_just_finished:
            # Show completion message
            self.stdscr.addstr(2, 2, "Scan completed! Results ready.", curses.color_pair(3))
            self.stdscr.addstr(4, 2, "Press any key to view formatted results...")
            self.stdscr.addstr(5, 2, "Press 'r' to toggle between formatted and raw output")
            self.stdscr.addstr(6, 2, "Press ESC to return to main menu")
            
            # Show a preview of what was found
            if len(self.scan_output) > 2:
                preview_lines = [line for line in self.scan_output if 
                               "open" in line.lower() or "host is up" in line.lower() or 
                               "nmap scan report" in line.lower()][:3]
                if preview_lines:
                    self.stdscr.addstr(8, 2, "Preview:")
                    for i, line in enumerate(preview_lines):
                        if 8 + i + 1 < self.height - 4:
                            self.stdscr.addstr(8 + i + 1, 4, line[:self.width-6], curses.color_pair(6))
            
        elif self.scan_results:
            result_type = "Formatted Results" if not hasattr(self, '_showing_raw') else "Raw Output"
            self.stdscr.addstr(2, 2, f"Scan Results ({result_type}):", curses.A_BOLD)
            
            # Display results
            start_y = 4
            max_lines = self.height - 8
            
            for i, line in enumerate(self.scan_results[self.scroll_pos:self.scroll_pos + max_lines]):
                if start_y + i < self.height - 2:
                    display_line = line[:self.width-4] if len(line) > self.width-4 else line
                    
                    # Color coding for different types of information
                    if line.startswith("Host:"):
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(6))  # Cyan
                    elif "open ports:" in line.lower() or line.strip().startswith(">>>"):
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(3))  # Green
                    elif "/tcp" in line and "open" in line:
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(3))  # Green
                    elif "/udp" in line and "open" in line:
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(3))  # Green
                    elif "discovered open port" in line.lower():
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(3))  # Green
                    elif line.startswith("=") or line.startswith("-"):
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.A_BOLD)
                    elif "up" in line.lower() or "completed" in line.lower():
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(3))  # Green
                    elif "failed" in line.lower() or "error" in line.lower() or "down" in line.lower():
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.color_pair(4))  # Red
                    elif line.strip().startswith("PORT") and "STATE" in line and "SERVICE" in line:
                        self.stdscr.addstr(start_y + i, 2, display_line, curses.A_BOLD)  # Header
                    else:
                        self.stdscr.addstr(start_y + i, 2, display_line)
                    
            # Scroll indicators with boundary information
            if self.scroll_pos > 0:
                self.stdscr.addstr(3, self.width - 15, "↑ More above ↑", curses.color_pair(6))
            else:
                self.stdscr.addstr(3, self.width - 15, "  (Top of list)  ", curses.color_pair(5))
                
            max_scroll = max(0, len(self.scan_results) - (self.height - 8))
            if self.scroll_pos < max_scroll:
                self.stdscr.addstr(self.height - 3, self.width - 15, "↓ More below ↓", curses.color_pair(6))
            else:
                self.stdscr.addstr(self.height - 3, self.width - 15, " (End of list) ", curses.color_pair(5))
                
            instructions = "UP/DOWN: scroll, R: toggle raw/formatted, ESC: menu"
            self.stdscr.addstr(self.height - 2, 2, instructions[:self.width-4])
        else:
            self.stdscr.addstr(2, 2, "No scan results available")
            self.stdscr.addstr(4, 2, "Press ESC to return to menu")
            
    def draw_help(self):
        """Draw help screen"""
        self.stdscr.clear()
        self.draw_header()
        
        help_text = [
            f"NMAP Terminal GUI Help (v{__version__})",
            "",
            "Navigation:",
            "- Use UP/DOWN arrow keys to navigate menus",
            "- Press ENTER to select menu items",
            "- Press ESC to go back to previous screen",
            "",
            "Scan Types:",
            "- Quick scan: Fast scan of common ports",
            "- Intense scan: Comprehensive scan with OS detection",
            "- Ping scan: Check if hosts are alive",
            "- TCP SYN scan: Stealth TCP scan",
            "- UDP scan: Scan UDP ports",
            "",
            "Target Examples:",
            "- Single IP: 192.168.1.1",
            "- IP range: 192.168.1.1-254", 
            "- Subnet: 192.168.1.0/24",
            "- Hostname: example.com",
            "",
            f"Author: {__author__}",
            f"License: {__license__}",
            "",
            "Press ESC to return to main menu"
        ]
        
        for i, line in enumerate(help_text):
            if i + 2 < self.height - 1:
                display_line = line[:self.width-4] if len(line) > self.width-4 else line
                if line.endswith(":"):
                    self.stdscr.addstr(i + 2, 2, display_line, curses.A_BOLD)
                else:
                    self.stdscr.addstr(i + 2, 2, display_line)
                    
    def draw_progress_bar(self, y: int, x: int, width: int, progress: float, label: str = ""):
        """Draw a progress bar at the specified position"""
        if width < 10 or y >= self.height - 1 or x >= self.width - 10:
            return
            
        # Ensure progress is between 0 and 1
        progress = max(0.0, min(1.0, progress))
        
        # Calculate filled portion
        bar_width = width - 2  # Account for brackets
        filled_width = int(bar_width * progress)
        
        try:
            # Draw progress bar background
            bar_bg = "[" + " " * bar_width + "]"
            self.stdscr.addstr(y, x, bar_bg[:self.width - x - 1])
            
            # Draw filled portion
            if filled_width > 0:
                filled_str = "=" * filled_width
                self.stdscr.addstr(y, x + 1, filled_str, curses.color_pair(3))
                
            # Add percentage in the center
            percentage = f"{int(progress * 100)}%"
            if len(percentage) <= bar_width:
                percent_x = x + 1 + (bar_width - len(percentage)) // 2
                if percent_x + len(percentage) < self.width:
                    self.stdscr.addstr(y, percent_x, percentage, curses.A_BOLD)
                    
            # Add label below if provided and there's space
            if label and y + 1 < self.height - 1:
                label_display = label[:self.width - x - 2]
                self.stdscr.addstr(y + 1, x, label_display)
        except curses.error:
            # Ignore curses errors for drawing outside bounds
            pass
    def get_input(self, prompt: str, y: int, x: int) -> str:
        """Get user input with a prompt"""
        self.stdscr.addstr(y, x, prompt)
        self.stdscr.refresh()
        
        curses.echo()
        curses.curs_set(1)
        
        input_str = self.stdscr.getstr(y, x + len(prompt)).decode('utf-8')
        
        curses.noecho()
        curses.curs_set(0)
        
        return input_str
        
    def run_nmap_scan(self, target: str, options: str):
        """Run nmap scan in a separate thread"""
        self.running_scan = True
        self.scan_output = []
        self.scan_start_time = time.time()
        self.scan_progress = 0.0
        self.scanned_hosts = 0
        self.current_host = ""
        
        # Estimate number of hosts based on target
        self.estimated_hosts = self.estimate_host_count(target)
        
        try:
            # Build nmap command with verbose output for better progress tracking
            cmd = f"nmap -v {options} {target}"
            
            # Initialize scan start time here, right before starting
            self.scan_start_time = time.time()
            
            # Add to history
            self.scan_history.append({
                'target': target,
                'options': options,
                'command': cmd,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            })
            
            # Run nmap with unbuffered output
            process = subprocess.Popen(
                cmd.split(),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=0  # Unbuffered
            )
            
            self.scan_output.append(f"Running: {cmd}")
            self.scan_output.append("-" * 50)
            
            # Read output line by line and track progress
            line_count = 0
            last_progress_update = time.time()
            
            while True:
                line = process.stdout.readline()
                if not line:
                    if process.poll() is not None:
                        break
                    continue
                    
                line = line.strip()
                if line:
                    self.scan_output.append(line)
                    self.update_scan_progress(line)
                    line_count += 1
                    
                    # Conservative fallback progress update every 5 seconds or every 50 lines
                    current_time = time.time()
                    if (current_time - last_progress_update > 5.0) or (line_count % 50 == 0):
                        # Only apply minimal fallback progress if no significant progress detected
                        if self.scan_progress < 0.1:
                            elapsed = current_time - self.scan_start_time
                            minimal_progress = min(elapsed / 300.0, 0.05)  # Very conservative
                            self.scan_progress = max(self.scan_progress, minimal_progress)
                        last_progress_update = current_time
                    
            process.wait()
            
            if process.returncode == 0:
                self.scan_output.append("-" * 50)
                self.scan_output.append("Scan completed successfully!")
                
                # Count discovered ports for summary
                port_count = 0
                host_count = 0
                
                # Count from raw output
                for line in self.scan_output:
                    if ("open" in line.lower() and ("/tcp" in line or "/udp" in line)) or "discovered open port" in line.lower():
                        port_count += 1
                    if "nmap scan report for" in line.lower():
                        host_count += 1
                
                if port_count > 0:
                    self.scan_output.append(f"Found {port_count} open port(s) across {host_count} host(s)")
                else:
                    self.scan_output.append(f"Scanned {host_count} host(s) - no open ports found")
                    
                self.scan_output.append("Press any key to view formatted results...")
                
                # Parse results immediately after scan completion
                self.scan_results = self.parse_scan_results(self.scan_output.copy())
                self.scan_progress = 1.0
            else:
                self.scan_output.append("-" * 50)
                self.scan_output.append(f"Scan failed with return code: {process.returncode}")
                self.scan_results = self.scan_output.copy()
                
        except Exception as e:
            self.scan_output.append(f"Error running scan: {str(e)}")
            self.scan_results = self.scan_output.copy()
            
        finally:
            self.running_scan = False
            self._scan_just_finished = True  # Flag to indicate scan completion
            
    def estimate_host_count(self, target: str) -> int:
        """Estimate the number of hosts to be scanned"""
        try:
            # Simple estimation based on target format
            if "/" in target:  # CIDR notation
                parts = target.split("/")
                if len(parts) == 2:
                    prefix_len = int(parts[1])
                    return min(2**(32 - prefix_len), 1000)  # Cap at 1000 for display
            elif "-" in target:  # Range notation
                # Count approximate range
                return min(256, 1000)  # Simple estimation
            else:
                return 1  # Single host
        except:
            return 1
            
    def update_scan_progress(self, line: str):
        """Update scan progress based on nmap output"""
        line_lower = line.lower()
        old_progress = self.scan_progress
        
        # Track current host being scanned
        if "nmap scan report for" in line_lower:
            self.scanned_hosts += 1
            self.current_host = line.replace("Nmap scan report for ", "").replace("nmap scan report for ", "")
            if self.estimated_hosts > 0:
                # Host-based progress should be primary for multi-host scans
                host_progress = min(self.scanned_hosts / self.estimated_hosts, 0.95)
                self.scan_progress = max(self.scan_progress, host_progress)
        
        # Track scanning phases with more specific patterns - be more conservative
        elif "initiating" in line_lower:
            if any(scan_type in line_lower for scan_type in ["ping", "arp"]):
                self.scan_progress = max(self.scan_progress, 0.05)
            elif any(scan_type in line_lower for scan_type in ["syn", "connect", "tcp"]):
                self.scan_progress = max(self.scan_progress, 0.15)
            elif any(scan_type in line_lower for scan_type in ["service", "version"]):
                self.scan_progress = max(self.scan_progress, 0.40)
            elif "os detection" in line_lower:
                self.scan_progress = max(self.scan_progress, 0.60)
                
        # Track completion phases - more conservative increments
        elif "completed" in line_lower:
            if any(scan_type in line_lower for scan_type in ["ping", "arp"]):
                self.scan_progress = max(self.scan_progress, 0.10)
            elif any(scan_type in line_lower for scan_type in ["syn", "connect", "tcp"]):
                self.scan_progress = max(self.scan_progress, 0.35)
            elif any(scan_type in line_lower for scan_type in ["service", "version"]):
                self.scan_progress = max(self.scan_progress, 0.70)
            elif "os detection" in line_lower:
                self.scan_progress = max(self.scan_progress, 0.85)
                
        # Additional progress indicators - smaller increments
        elif "discovered open port" in line_lower:
            # Very small incremental progress for port discoveries
            self.scan_progress = min(self.scan_progress + 0.005, 0.9)
        elif "host is up" in line_lower:
            self.scan_progress = max(self.scan_progress, 0.08)
        elif "scanned in" in line_lower:  # Final timing report
            self.scan_progress = max(self.scan_progress, 0.95)
        elif any(keyword in line_lower for keyword in ["scanning", "timing"]):
            # Very small progress for general activity
            self.scan_progress = min(self.scan_progress + 0.002, 0.9)
            
        # Ensure progress never decreases and caps at 95% until completion
        self.scan_progress = min(max(self.scan_progress, old_progress), 0.95)
            
    def parse_scan_results(self, raw_output: List[str]) -> List[str]:
        """Parse and format nmap scan results for better display"""
        formatted_results = []
        
        # Add scan summary header
        formatted_results.append("=" * 60)
        formatted_results.append("SCAN RESULTS SUMMARY")
        formatted_results.append("=" * 60)
        formatted_results.append("")
        
        # Extract key information
        all_hosts_info = []
        current_host = None
        host_status = ""
        open_ports = []
        in_port_section = False
        
        for i, line in enumerate(raw_output):
            line = line.strip()
            if not line:
                continue
                
            # Detect host scan report lines
            if "Nmap scan report for" in line:
                # Save previous host's information (only if it has open ports or is up)
                if current_host and not ('[host down]' in current_host):
                    host_info = {
                        'host': current_host,
                        'status': host_status,
                        'ports': open_ports.copy(),
                        'is_down': False
                    }
                    all_hosts_info.append(host_info)
                    open_ports = []
                
                # Extract new host information
                current_host = line.replace("Nmap scan report for ", "")
                host_status = ""
                in_port_section = False
                
                # Skip hosts marked as down - don't process them further
                if '[host down]' in current_host:
                    current_host = None  # Reset to ignore this host
                
            # Detect host status lines
            elif current_host and "Host is up" in line:
                host_status = line
                
            # Detect "All ports closed/filtered" lines
            elif current_host and ("All " in line and "scanned ports" in line and 
                                 ("closed" in line or "filtered" in line or "ignored" in line)):
                host_status += f" | {line}"
                
            # Detect port table headers
            elif current_host and line.startswith("PORT") and "STATE" in line and "SERVICE" in line:
                in_port_section = True
                
            # Detect "Not shown" lines (summary of closed/filtered ports)
            elif current_host and line.startswith("Not shown:"):
                # This is informational, add to status
                if host_status:
                    host_status += f" | {line}"
                else:
                    host_status = line
                    
            # Detect final scan statistics (check this before port parsing)
            elif "Nmap done:" in line:
                # Save final host's information (only if it has open ports or is up)
                if current_host and not ('[host down]' in current_host):
                    host_info = {
                        'host': current_host,
                        'status': host_status,
                        'ports': open_ports.copy(),
                        'is_down': False
                    }
                    all_hosts_info.append(host_info)
                
                # Extract scan statistics
                formatted_results.append("-" * 40)
                formatted_results.append("SCAN STATISTICS")
                formatted_results.append("-" * 40)
                formatted_results.append(line)
                break
                    
            # Parse individual port lines in port section
            elif current_host and in_port_section and line and not line.startswith("Not shown:"):
                # Check if this looks like a port line: "80/tcp  open  http"
                parts = line.split()
                if len(parts) >= 2 and ('/' in parts[0]) and parts[0][0].isdigit():
                    port_proto = parts[0]  # e.g., "80/tcp"
                    state = parts[1]       # e.g., "open"
                    service = parts[2] if len(parts) > 2 else "unknown"
                    
                    # Include all states (open, closed, filtered) for completeness
                    if state.lower() == "open":
                        open_ports.append(f"{port_proto} - {service} ({state})")
                    elif state.lower() in ["closed", "filtered"]:
                        # Only show first few closed/filtered ports to avoid clutter
                        closed_filtered_count = sum(1 for p in open_ports if "closed" in p or "filtered" in p)
                        if closed_filtered_count < 3:  # Limit to first 3
                            open_ports.append(f"{port_proto} - {service} ({state})")
                else:
                    # Not a port line, exit port section
                    in_port_section = False
                    
            # Parse "Discovered open port" lines from verbose output
            elif "discovered open port" in line.lower():
                import re
                port_match = re.search(r'(\d+/\w+)', line)
                host_match = re.search(r'on ([\d\.]+)', line)
                if port_match:
                    port = port_match.group(1)
                    host = host_match.group(1) if host_match else "unknown"
                    # This is discovery info, we'll get detailed info later
                    # Just note it for now
                    pass
                
        # Handle case where scan ends without "Nmap done:" line
        if current_host and not any("Nmap done:" in line for line in raw_output) and not ('[host down]' in current_host):
            host_info = {
                'host': current_host,
                'status': host_status,
                'ports': open_ports.copy(),
                'is_down': False
            }
            all_hosts_info.append(host_info)
                
        # Now format all collected host information
        if all_hosts_info:
            # Calculate summary statistics (only for hosts that are up)
            hosts_up = len(all_hosts_info)  # All hosts in the list are up
            total_open_ports = sum(len([p for p in host['ports'] if 'open' in p]) for host in all_hosts_info)
            hosts_with_open_ports = sum(1 for host in all_hosts_info if any('open' in p for p in host['ports']))
            
            # Add summary for multiple hosts
            if len(all_hosts_info) > 1:
                formatted_results.append("SUMMARY:")
                formatted_results.append(f"  Hosts with open ports: {hosts_with_open_ports}")
                formatted_results.append(f"  Total hosts up: {hosts_up}")
                formatted_results.append(f"  Total open ports found: {total_open_ports}")
                formatted_results.append("")
                formatted_results.append("DETAILED RESULTS:")
                formatted_results.append("")
            
            # Format each host's information (only show hosts with open ports or interesting status)
            for host_info in all_hosts_info:
                # Only show hosts that have open ports or are worth displaying
                has_open_ports = any('open' in p for p in host_info['ports'])
                
                formatted_results.append(f"Host: {host_info['host']}")
                
                if host_info['status']:
                    formatted_results.append(f"  Status: {host_info['status']}")
                    
                if host_info['ports']:
                    # Separate open ports from others
                    open_ports_list = [p for p in host_info['ports'] if 'open' in p]
                    other_ports_list = [p for p in host_info['ports'] if 'open' not in p]
                    
                    if open_ports_list:
                        formatted_results.append("  Open ports:")
                        for port in open_ports_list:
                            formatted_results.append(f"    {port}")
                    
                    # Only show other ports if there are open ports too (for context)
                    if other_ports_list and open_ports_list:
                        formatted_results.append("  Other ports (sample):")
                        for port in other_ports_list[:3]:  # Show max 3
                            formatted_results.append(f"    {port}")
                        if len(other_ports_list) > 3:
                            formatted_results.append(f"    ... and {len(other_ports_list) - 3} more")
                            
                    if not open_ports_list:
                        formatted_results.append("  No open ports found")
                else:
                    formatted_results.append("  No ports scanned or all ports closed/filtered")
                        
                formatted_results.append("")
                
        # If no hosts were processed but we have output, show formatted raw output
        else:
            formatted_results = []
            formatted_results.append("=" * 60)
            formatted_results.append("SCAN OUTPUT (No hosts detected)")
            formatted_results.append("=" * 60)
            formatted_results.append("")
            
            # Filter and format raw output
            for line in raw_output:
                if line.strip():
                    # Highlight important lines
                    if any(keyword in line.lower() for keyword in ["open", "closed", "filtered", "host is up", "discovered", "nmap scan report"]):
                        formatted_results.append(f">>> {line}")
                    else:
                        formatted_results.append(line)
                        
            formatted_results.append("")
            formatted_results.append("DEBUG: No hosts detected in scan output")
            formatted_results.append("This might indicate:")
            formatted_results.append("- Target hosts are down or unreachable")
            formatted_results.append("- Firewall is blocking the scan")
            formatted_results.append("- Network connectivity issues")
            formatted_results.append("- Invalid target specification")
            formatted_results.append("")
            formatted_results.append("Try viewing raw output (press 'r') for more details")
            
        return formatted_results
            
    def handle_scan_form(self):
        """Handle the scan configuration form"""
        selecting_target = True
        scan_type_index = list(self.scan_options.keys()).index(self.scan_type)
        
        while True:
            self.draw_scan_form()
            self.stdscr.refresh()
            
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif key == ord('\t'):  # TAB - switch between target and scan type
                selecting_target = not selecting_target
            elif key == ord('\n') or key == ord('\r'):  # ENTER
                if self.target.strip():
                    # Start scan
                    options = self.scan_options[self.scan_type]
                    scan_thread = threading.Thread(
                        target=self.run_nmap_scan,
                        args=(self.target, options)
                    )
                    scan_thread.daemon = True
                    scan_thread.start()
                    
                    # Switch to results view and wait for completion
                    self._scan_just_finished = False
                    self.handle_scan_results()
                    break
                else:
                    # Get target input
                    self.target = self.get_input("Enter target: ", 6, 2)
            elif selecting_target:
                if key == curses.KEY_BACKSPACE or key == 127:
                    self.target = self.target[:-1]
                elif 32 <= key <= 126:  # Printable characters
                    self.target += chr(key)
            else:  # Selecting scan type
                if key == curses.KEY_UP:
                    scan_type_index = (scan_type_index - 1) % len(self.scan_options)
                    self.scan_type = list(self.scan_options.keys())[scan_type_index]
                elif key == curses.KEY_DOWN:
                    scan_type_index = (scan_type_index + 1) % len(self.scan_options)
                    self.scan_type = list(self.scan_options.keys())[scan_type_index]
                    
    def handle_scan_results(self):
        """Handle the scan results view"""        
        while True:
            self.draw_scan_results()
            self.stdscr.refresh()
            
            # Set timeout for getch to allow regular updates during scan
            if self.running_scan:
                self.stdscr.timeout(200)  # 200ms timeout for frequent updates
            else:
                self.stdscr.timeout(-1)   # Blocking mode when not scanning
            
            key = self.stdscr.getch()
            
            if key == 27:  # ESC
                break
            elif key == ord('q') and self.running_scan:
                # Stop scan (this is a simplified version)
                self.running_scan = False
                break
            elif hasattr(self, '_scan_just_finished') and self._scan_just_finished:
                # Any key press after scan completion shows results
                if key != -1:  # -1 means timeout, not a real key
                    self._scan_just_finished = False
                    self.scroll_pos = 0
                    # Ensure we start with formatted results, not raw
                    if hasattr(self, '_showing_raw'):
                        delattr(self, '_showing_raw')
            elif key == curses.KEY_UP:
                # Prevent scrolling beyond the beginning
                if self.scroll_pos > 0:
                    self.scroll_pos -= 1
                # Don't exit on boundary - just stay at position 0
            elif key == curses.KEY_DOWN:
                # Prevent scrolling beyond the end
                if self.scan_results:
                    max_scroll = max(0, len(self.scan_results) - (self.height - 8))
                    if self.scroll_pos < max_scroll:
                        self.scroll_pos += 1
                # Don't exit on boundary - just stay at max position
            elif key == ord('r') and not self.running_scan:
                # Press 'r' to toggle between raw and formatted results
                if hasattr(self, '_showing_raw'):
                    # Switch back to formatted results
                    self.scan_results = self.parse_scan_results(self.scan_output.copy())
                    delattr(self, '_showing_raw')
                else:
                    # Switch to raw results
                    self.scan_results = self.scan_output.copy()
                    self._showing_raw = True
                self.scroll_pos = 0
                    
            # Continue loop for regular updates during scan
            # The timeout ensures we refresh even without key presses
                
    def draw_history(self):
        """Draw scan history"""
        self.stdscr.clear()
        self.draw_header()
        
        self.stdscr.addstr(2, 2, "Scan History:", curses.A_BOLD)
        
        if not self.scan_history:
            self.stdscr.addstr(4, 2, "No scan history available")
        else:
            start_y = 4
            for i, scan in enumerate(self.scan_history[-10:]):  # Show last 10 scans
                if start_y + i * 3 + 2 < self.height - 4:
                    target_line = f"Target: {scan['target']}"
                    command_line = f"Command: {scan['command']}"
                    time_line = f"Time: {scan['timestamp']}"
                    
                    self.stdscr.addstr(start_y + i * 3, 2, target_line[:self.width-4])
                    self.stdscr.addstr(start_y + i * 3 + 1, 2, command_line[:self.width-4])
                    self.stdscr.addstr(start_y + i * 3 + 2, 2, time_line[:self.width-4])
                    
        self.stdscr.addstr(self.height - 2, 2, "Press ESC to return to menu")
        
    def handle_history(self):
        """Handle the history view"""
        while True:
            self.draw_history()
            self.stdscr.refresh()
            
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break
                
    def handle_help(self):
        """Handle the help view"""
        while True:
            self.draw_help()
            self.stdscr.refresh()
            
            key = self.stdscr.getch()
            if key == 27:  # ESC
                break
                
    def main_loop(self):
        """Main application loop"""
        while True:
            self.stdscr.clear()
            self.draw_header()
            self.draw_menu()
            
            # Status line
            status = f"Target: {self.target if self.target else 'None'} | Scan: {self.scan_type}"
            if len(status) > self.width - 1:
                status = status[:self.width-1]
            self.stdscr.addstr(self.height - 1, 0, status)
            
            self.stdscr.refresh()
            
            key = self.stdscr.getch()
            
            if key == curses.KEY_UP:
                self.current_menu = (self.current_menu - 1) % 5
            elif key == curses.KEY_DOWN:
                self.current_menu = (self.current_menu + 1) % 5
            elif key == ord('\n') or key == ord('\r'):  # ENTER
                if self.current_menu == 0:  # New Scan
                    self.handle_scan_form()
                elif self.current_menu == 1:  # View Results
                    self.handle_scan_results()
                elif self.current_menu == 2:  # Scan History
                    self.handle_history()
                elif self.current_menu == 3:  # Help
                    self.handle_help()
                elif self.current_menu == 4:  # Quit
                    break
            elif key == ord('q') or key == ord('Q'):
                break
                
    def run(self, stdscr):
        """Initialize and run the application"""
        self.stdscr = stdscr
        self.height, self.width = stdscr.getmaxyx()
        
        # Check minimum terminal size
        if self.height < 40 or self.width < 80:
            stdscr.addstr(0, 0, "Terminal too small!")
            stdscr.addstr(1, 0, f"Current: {self.width}x{self.height}")
            stdscr.addstr(2, 0, "Minimum: 80x40")
            stdscr.addstr(3, 0, "Press any key to exit...")
            stdscr.getch()
            return
        
        # Configure curses
        curses.curs_set(0)  # Hide cursor
        curses.noecho()     # Don't echo keys
        stdscr.keypad(True) # Enable special keys
        
        self.init_colors()
        
        # Check if nmap is available
        try:
            subprocess.run(['nmap', '--version'], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            stdscr.addstr(0, 0, "Error: nmap is not installed or not in PATH")
            stdscr.addstr(1, 0, "Please install nmap to use this application")
            stdscr.addstr(2, 0, "Press any key to exit...")
            stdscr.getch()
            return
            
        self.main_loop()

def main():
    """Entry point"""
    app = NmapGUI()
    curses.wrapper(app.run)

if __name__ == "__main__":
    main()