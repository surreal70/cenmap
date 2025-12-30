# Makefile for NMAP Terminal GUI
#
# Author: Engineered by Andreas Huemmer [andreas.huemmer@adminsend.de]
# Copyright: (c) 2025 Andreas Huemmer
# Version: 0.2.0
# License: MIT

.PHONY: help install install-dev test lint format clean build upload run

help:
	@echo "Available commands:"
	@echo "  install     - Install the package"
	@echo "  install-dev - Install development dependencies"
	@echo "  test        - Run tests"
	@echo "  lint        - Run linting checks"
	@echo "  format      - Format code with black and isort"
	@echo "  clean       - Clean build artifacts"
	@echo "  build       - Build distribution packages"
	@echo "  run         - Run the application"

install:
	pip install -e .

install-dev:
	pip install -r requirements-dev.txt
	pip install -e .

test:
	python -m pytest tests/ -v

lint:
	flake8 nmap_gui.py tests/
	mypy nmap_gui.py --ignore-missing-imports

format:
	black nmap_gui.py tests/
	isort nmap_gui.py tests/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: clean
	python -m build

run:
	python nmap_gui.py