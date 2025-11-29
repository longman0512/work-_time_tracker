"""
Setup script for Work Time & Sleep Tracker
"""

from setuptools import setup, find_packages
import os

# Read the README file
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="work-time-sleep-tracker",
    version="1.0.0",
    author="Work Tracker Team",
    author_email="contact@worktracker.com",
    description="A desktop application for tracking work time and detecting sleep patterns",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/worktracker/work-time-sleep-tracker",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Office/Business",
        "Topic :: Utilities",
        "Topic :: Desktop Environment",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    include_package_data=True,
    package_data={
        "": ["*.txt", "*.md", "*.json"],
        "assets": ["sounds/*"],
    },
    entry_points={
        "console_scripts": [
            "work-tracker=main:main",
        ],
        "gui_scripts": [
            "work-tracker-gui=main:main",
        ],
    },
    zip_safe=False,
    keywords="work time tracking, sleep detection, productivity, desktop application",
    project_urls={
        "Bug Reports": "https://github.com/worktracker/work-time-sleep-tracker/issues",
        "Source": "https://github.com/worktracker/work-time-sleep-tracker",
        "Documentation": "https://github.com/worktracker/work-time-sleep-tracker/wiki",
    },
)