# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2025-01-01

### Added
- Real-time progress indicator with visual progress bar
- Enhanced elapsed time tracking during scans
- Color-coded scan results with improved formatting
- Toggle between formatted and raw output (press 'r' in results view)
- Comprehensive test suite with unit tests
- MIT License and proper copyright headers
- Professional project structure following Python development standards
- Setup.py and pyproject.toml for proper packaging
- Development dependencies and tools (black, isort, flake8, pytest)
- Makefile for common development tasks
- Comprehensive README with badges and detailed documentation
- .gitignore file with Python-specific exclusions
- MANIFEST.in for package distribution

### Changed
- Increased minimum terminal resolution requirement to 80x40 characters
- Enhanced scan progress tracking with multiple detection patterns
- Improved error handling and bounds checking for terminal display
- Updated scan results display with better color coding and layout
- Restructured project following Python development framework standards

### Technical Improvements
- Applied author-copyright-headers spec with standardized file headers
- Applied python-development-framework spec with proper project structure
- Applied readme-generator spec with comprehensive documentation
- Added version information and metadata throughout the project
- Implemented proper Python packaging with both setup.py and pyproject.toml

### Fixed
- Progress indicator now updates correctly during scans
- Elapsed time display works properly
- Better handling of terminal resize and drawing errors
- Improved subprocess output handling for real-time updates

## [0.1.0] - 2024-12-30

### Added
- Initial release of NMAP Terminal GUI
- Curses-based terminal interface for nmap
- Multiple pre-configured scan types
- Real-time output display during scans
- Interactive menu system with keyboard navigation
- Scan history tracking with timestamps
- Support for various target formats (IP, ranges, subnets, hostnames)
- Built-in help system
- Installation script for easy setup

### Features
- 10 different scan types from quick scans to comprehensive security audits
- Target flexibility supporting single IPs, ranges, subnets, and hostnames
- Real-time scan output streaming
- Scrollable results view
- Cross-platform compatibility (Linux, macOS, Unix-like systems)