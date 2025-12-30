#!/usr/bin/env python3
"""
Setup script for NMAP Terminal GUI

Author: Engineered by Andreas Huemmer [andreas.huemmer@adminsend.de]
Copyright: (c) 2025 Andreas Huemmer
Version: 0.2.0
License: MIT
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="nmap-terminal-gui",
    version="0.2.0",
    author="Andreas Huemmer",
    author_email="andreas.huemmer@adminsend.de",
    description="A curses-based terminal interface for nmap",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/andreas-huemmer/nmap-terminal-gui",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Operating System :: MacOS",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Networking",
        "Topic :: System :: Systems Administration",
        "Topic :: Security",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "nmap-gui=nmap_gui:main",
        ],
    },
    keywords="nmap, network, security, terminal, gui, curses, zenmap",
)