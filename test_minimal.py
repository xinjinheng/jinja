#!/usr/bin/env python3
"""Minimal test script to verify Jinja environment setup."""

import sys
import os

# Add the source directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

print("Testing Jinja import...")

try:
    from jinja2 import Environment
    print("✓ Successfully imported Environment")
    
    # Test basic environment creation
    env = Environment()
    print("✓ Successfully created environment")
    
    # Test template rendering
    template = env.from_string("Hello {{ name }}!")
    result = template.render(name="World")
    print(f"✓ Template rendered: {result}")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Please check if the src directory is in the Python path")
    
except Exception as e:
    print(f"✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()