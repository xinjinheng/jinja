#!/usr/bin/env python3
"""Test Python path and Jinja import."""

import sys
import os

print("Python version:", sys.version)
print("Current directory:", os.getcwd())
print("Python path:")
for path in sys.path:
    print(f"  - {path}")

# Check if src directory exists
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'src'))
print(f"\nChecking src directory: {src_path}")
print(f"src directory exists: {os.path.exists(src_path)}")
print(f"src directory is directory: {os.path.isdir(src_path)}")

# Check if jinja2 package is in src
jinja_path = os.path.join(src_path, 'jinja2')
print(f"\nChecking jinja2 package: {jinja_path}")
print(f"jinja2 package exists: {os.path.exists(jinja_path)}")
print(f"jinja2 package is directory: {os.path.isdir(jinja_path)}")

# Try to import jinja2
print("\nTrying to import jinja2...")
try:
    import jinja2
    print(f"✓ Successfully imported jinja2 version: {jinja2.__version__}")
except ImportError as e:
    print(f"✗ Import error: {e}")
    import traceback
    traceback.print_exc()

# Try to import Environment
print("\nTrying to import Environment...")
try:
    from jinja2 import Environment
    print("✓ Successfully imported Environment")
except ImportError as e:
    print(f"✗ Import error: {e}")
    import traceback
    traceback.print_exc()