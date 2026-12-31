# PySentinel – Configurable Checks with Classes

## Project Description

PySentinel is a Python system monitoring tool.

It checks disk space, folder sizes and the largest files.

Each monitoring check is implemented as a separate class.

The program returns OK, WARN or FAIL depending on configured thresholds.

## Technologies Used

- Python 3
- os
- shutil
- json
- datetime
- argparse

## Project Files

- checks.py - Base class and monitoring check subclasses
- config.py - Loads and validates configuration
- main.py - Runs monitoring checks and displays results
- config.json - Stores thresholds and folders to watch
- history.json - Stores monitoring history
- README.md - Project documentation

## Features

- Disk space monitoring
- Folder size monitoring
- Finds the five largest files
- OK, WARN and FAIL statuses
- Coloured terminal output
- JSON configuration
- Automatic class registration
- Monitoring history
- Keeps only the last 50 runs
- Failure summary using --summary

## How to Run

Open the Week2 folder in PyCharm.

Open the terminal and run:

    py main.py

## View Failure Summary

Run:

    py main.py --summary

This displays how many times each check returned FAIL.

## Configuration

Open config.json to change:

- Disk path
- Folders to watch
- Minimum free disk percentage
- Maximum folder size
- Maximum file size
- Enabled checks

Changes take effect without editing Python code.

## Result Format

Every check returns a dictionary containing:

- name
- status
- detail

## History

Every monitoring run is saved to history.json.

Only the latest 50 runs are retained.

## Adding a New Check

Create a new subclass of Check in checks.py.

Implement its run() method.

Add its class name and settings to config.json.

The main execution loop does not need to be changed.

## Learning Outcomes

- Python classes
- Inheritance
- JSON configuration
- Functions and methods
- File handling
- Exception handling
- Directory traversal
- Command-line arguments
