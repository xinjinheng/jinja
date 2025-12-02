#!/usr/bin/env python3
"""Basic test script to verify Jinja environment setup."""

import sys
import os

# Add the source directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

print("Python path:")
for path in sys.path:
    print(f"  {path}")

try:
    from jinja2 import Environment, FileSystemLoader, TemplateTimeoutError
    print("✓ Successfully imported Jinja modules")
    
    # Test basic environment creation
    env = Environment(
        loader=FileSystemLoader('templates'),
        timeout=2.0,
        enable_timeout_details=True
    )
    print("✓ Successfully created environment")
    
    # Test template rendering without timeout
    template = env.from_string("Hello {{ name }}!")
    result = template.render(name="World")
    print(f"✓ Template rendered: {result}")
    
    # Test timeout extension
    try:
        env.add_timeout_extension()
        print("✓ Timeout extension added successfully")
    except Exception as e:
        print(f"✗ Failed to add timeout extension: {e}")
        
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Please check if the src directory is in the Python path")
    
except Exception as e:
    print(f"✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()