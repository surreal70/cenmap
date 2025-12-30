"""
Unit tests for NMAP Terminal GUI

Author: Engineered by Andreas Huemmer [andreas.huemmer@adminsend.de]
Copyright: (c) 2025 Andreas Huemmer
Version: 0.2.0
License: MIT

Changelog:
- 0.2.0 (2025-01-01): Initial test structure
"""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the parent directory to the path so we can import nmap_gui
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import nmap_gui


class TestNmapGUI(unittest.TestCase):
    """Test cases for NmapGUI class"""

    def setUp(self):
        """Set up test fixtures"""
        self.app = nmap_gui.NmapGUI()

    def test_init(self):
        """Test NmapGUI initialization"""
        self.assertIsNotNone(self.app)
        self.assertEqual(self.app.current_menu, 0)
        self.assertEqual(self.app.scroll_pos, 0)
        self.assertEqual(self.app.target, "")
        self.assertEqual(self.app.scan_type, "Quick scan")
        self.assertFalse(self.app.running_scan)

    def test_estimate_host_count_single(self):
        """Test host count estimation for single host"""
        count = self.app.estimate_host_count("192.168.1.1")
        self.assertEqual(count, 1)

    def test_estimate_host_count_cidr(self):
        """Test host count estimation for CIDR notation"""
        count = self.app.estimate_host_count("192.168.1.0/24")
        self.assertEqual(count, 256)

    def test_estimate_host_count_range(self):
        """Test host count estimation for range notation"""
        count = self.app.estimate_host_count("192.168.1.1-254")
        self.assertEqual(count, 256)

    def test_scan_options(self):
        """Test that all scan options are properly defined"""
        expected_options = [
            "Quick scan",
            "Intense scan", 
            "Intense scan plus UDP",
            "Intense scan, all TCP ports",
            "Ping scan",
            "TCP SYN scan",
            "TCP connect scan",
            "UDP scan",
            "OS detection",
            "Service version detection"
        ]
        
        for option in expected_options:
            self.assertIn(option, self.app.scan_options)
            self.assertIsInstance(self.app.scan_options[option], str)

    def test_parse_scan_results_single_host(self):
        """Test scan results parsing functionality for single host"""
        # Sample nmap output
        sample_output = [
            "Starting Nmap 7.80",
            "Nmap scan report for example.com (93.184.216.34)",
            "Host is up (0.12s latency).",
            "PORT     STATE SERVICE",
            "22/tcp   open  ssh",
            "80/tcp   open  http",
            "443/tcp  open  https",
            "",
            "Nmap done: 1 IP address (1 host up) scanned in 2.34 seconds"
        ]
        
        formatted = self.app.parse_scan_results(sample_output)
        
        # Check that results contain expected information
        formatted_text = "\n".join(formatted)
        self.assertIn("example.com", formatted_text)
        self.assertIn("22/tcp", formatted_text)
        self.assertIn("80/tcp", formatted_text)
        self.assertIn("443/tcp", formatted_text)
        self.assertIn("ssh", formatted_text)
        self.assertIn("http", formatted_text)

    def test_parse_scan_results_subnet(self):
        """Test scan results parsing for subnet scans with multiple hosts"""
        # Sample nmap output for subnet scan
        sample_output = [
            "Starting Nmap 7.80",
            "Nmap scan report for 192.168.1.1",
            "Host is up (0.001s latency).",
            "PORT     STATE SERVICE",
            "22/tcp   open  ssh",
            "80/tcp   open  http",
            "",
            "Nmap scan report for 192.168.1.2", 
            "Host is up (0.002s latency).",
            "PORT     STATE SERVICE",
            "443/tcp  open  https",
            "3389/tcp open  ms-wbt-server",
            "",
            "Nmap scan report for 192.168.1.3 [host down]",
            "",
            "Nmap done: 3 IP addresses (2 hosts up) scanned in 5.67 seconds"
        ]
        
        formatted = self.app.parse_scan_results(sample_output)
        formatted_text = "\n".join(formatted)
        
        # Check that only up hosts are present (down hosts should be filtered out)
        self.assertIn("192.168.1.1", formatted_text)
        self.assertIn("192.168.1.2", formatted_text)
        self.assertNotIn("192.168.1.3", formatted_text)  # Down host should be filtered out
        
        # Check that ports are correctly associated with hosts
        self.assertIn("22/tcp", formatted_text)
        self.assertIn("80/tcp", formatted_text)
        self.assertIn("443/tcp", formatted_text)
        self.assertIn("3389/tcp", formatted_text)
        
        # Check that services are included
        self.assertIn("ssh", formatted_text)
        self.assertIn("http", formatted_text)
        self.assertIn("https", formatted_text)
        
        # Check that down hosts are not mentioned
        self.assertNotIn("Host is down", formatted_text)

    def test_parse_scan_results_real_nmap_output(self):
        """Test scan results parsing with real nmap output format"""
        # Real nmap output format from nmaptest.txt
        sample_output = [
            "Starting Nmap 7.95 ( https://nmap.org ) at 2025-12-30 23:27 CET",
            "Nmap scan report for 192.168.143.0 [host down]",
            "Nmap scan report for 192.168.143.1",
            "Host is up (0.0013s latency).",
            "Not shown: 97 filtered tcp ports (no-response)",
            "PORT    STATE SERVICE",
            "53/tcp  open  domain",
            "80/tcp  open  http", 
            "443/tcp open  https",
            "",
            "Nmap scan report for pi.hole (192.168.143.2)",
            "Host is up (0.0014s latency).",
            "Not shown: 96 closed tcp ports (conn-refused)",
            "PORT    STATE SERVICE",
            "22/tcp  open  ssh",
            "53/tcp  open  domain",
            "80/tcp  open  http",
            "443/tcp open  https",
            "",
            "Nmap scan report for 192.168.143.128",
            "Host is up (0.0072s latency).",
            "All 100 scanned ports on 192.168.143.128 are in ignored states.",
            "Not shown: 100 closed tcp ports (conn-refused)",
            "",
            "Nmap done: 256 IP addresses (43 hosts up) scanned in 5.19 seconds"
        ]
        
        formatted = self.app.parse_scan_results(sample_output)
        formatted_text = "\n".join(formatted)
        
        # Check that only up hosts are present (down hosts should be filtered out)
        self.assertNotIn("192.168.143.0", formatted_text)  # Host down should be filtered
        self.assertIn("192.168.143.1", formatted_text)  # Host up with ports
        self.assertIn("pi.hole (192.168.143.2)", formatted_text)  # Named host
        self.assertIn("192.168.143.128", formatted_text)  # Host up, no open ports
        
        # Check that host down status is not mentioned (filtered out)
        self.assertNotIn("Host is down", formatted_text)
        
        # Check that ports are correctly parsed for different hosts
        self.assertIn("53/tcp - domain (open)", formatted_text)
        self.assertIn("80/tcp - http (open)", formatted_text)
        self.assertIn("443/tcp - https (open)", formatted_text)
        self.assertIn("22/tcp - ssh (open)", formatted_text)
        
        # Check summary statistics (should only count up hosts)
        self.assertIn("Total hosts up:", formatted_text)
        self.assertIn("Hosts with open ports:", formatted_text)
        self.assertIn("Total open ports found:", formatted_text)
        
        # Verify that hosts with no open ports are handled correctly
        self.assertIn("No ports scanned or all ports closed/filtered", formatted_text)

    def test_update_scan_progress(self):
        """Test scan progress update functionality"""
        initial_progress = self.app.scan_progress
        
        # Test host discovery progress
        self.app.update_scan_progress("Nmap scan report for 192.168.1.1")
        self.assertEqual(self.app.scanned_hosts, 1)
        self.assertEqual(self.app.current_host, "192.168.1.1")
        
        # Test progress increment
        self.app.update_scan_progress("Discovered open port 80/tcp")
        self.assertGreater(self.app.scan_progress, initial_progress)


class TestUtilityFunctions(unittest.TestCase):
    """Test utility functions"""

    def test_main_function_exists(self):
        """Test that main function exists"""
        self.assertTrue(hasattr(nmap_gui, 'main'))
        self.assertTrue(callable(nmap_gui.main))


if __name__ == '__main__':
    unittest.main()