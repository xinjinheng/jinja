#!/usr/bin/env python3
"""Test Jinja import with minimal code."""

print("Starting test...")

import sys
print("Python version:", sys.version)

# Add src directory to path
sys.path.insert(0, 'src')
print("Added src to path")

# Try to import jinja2
print("Trying to import jinja2...")
import jinja2
print("Successfully imported jinja2")

# Try to import Environment
print("Trying to import Environment...")
from jinja2 import Environment
print("Successfully imported Environment")

print("All tests passed!")