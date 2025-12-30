#!/bin/bash

# NMAP Terminal GUI Installation Script
#
# Author: Engineered by Andreas Huemmer [andreas.huemmer@adminsend.de]
# Copyright: (c) 2025 Andreas Huemmer
# Version: 0.2.0
# License: MIT
#
# Changelog:
# - 0.2.0 (2025-01-01): Updated for v0.2.0 release with enhanced features
# - 0.1.0 (2024-12-30): Initial installation script

echo "NMAP Terminal GUI Installation"
echo "=============================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3 and try again"
    exit 1
fi

echo "✓ Python 3 found"

# Check if nmap is installed
if ! command -v nmap &> /dev/null; then
    echo "Warning: nmap is not installed"
    echo "Installing nmap..."
    
    # Detect OS and install nmap
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y nmap
        elif command -v yum &> /dev/null; then
            sudo yum install -y nmap
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y nmap
        elif command -v pacman &> /dev/null; then
            sudo pacman -S nmap
        else
            echo "Please install nmap manually for your distribution"
            exit 1
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        if command -v brew &> /dev/null; then
            brew install nmap
        else
            echo "Please install Homebrew and run: brew install nmap"
            exit 1
        fi
    else
        echo "Please install nmap manually for your operating system"
        exit 1
    fi
fi

echo "✓ nmap found"

# Install Python dependencies
echo "Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
    echo "✓ Dependencies installed"
else
    echo "Warning: requirements.txt not found, installing python-nmap directly"
    pip3 install python-nmap
fi

# Make the script executable
chmod +x nmap_gui.py

echo ""
echo "Installation complete!"
echo "Run the application with: python3 nmap_gui.py"
echo ""
echo "Note: Some scan types may require root privileges"
echo "Use sudo python3 nmap_gui.py if needed"