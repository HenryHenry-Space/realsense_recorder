#!/usr/bin/env python3
"""
Setup script for RealSense D405 3D Video Recorder
"""

from setuptools import setup, find_packages
import os

# Read README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "RealSense D405 3D Video Recorder - High-performance 30fps RGBD recording system"

# Read requirements
def read_requirements():
    req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(req_path):
        with open(req_path, 'r') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="realsense-d405-recorder",
    version="1.0.0",
    author="AI Assistant",
    author_email="assistant@example.com",
    description="High-performance 30fps RGBD recording system for Intel RealSense D405",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/user/realsense-d405-recorder",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Video :: Capture",
        "Topic :: Scientific/Engineering :: Image Processing",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "cuda": ["cupy>=12.0.0"],
        "dev": ["pytest>=6.0", "black", "flake8"],
    },
    entry_points={
        "console_scripts": [
            "realsense-recorder=realsense_recorder.gui_main:main",
            "realsense-cli=realsense_recorder.cli_main:main",
        ],
    },
    package_data={
        "realsense_recorder": [
            "*.json",
        ],
    },
    include_package_data=True,
    keywords="realsense d405 3d video recording rgbd depth camera intel",
    project_urls={
        "Bug Reports": "https://github.com/user/realsense-d405-recorder/issues",
        "Source": "https://github.com/user/realsense-d405-recorder",
    },
)