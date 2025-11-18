#!/usr/bin/env python3
"""Minimal test script to verify adaptive rendering functionality."""

import os
import sys

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import jinja2
from jinja2.adaptive import AdaptiveRenderer

print("Testing adaptive rendering system...")

# Test 1: Basic template rendering
try:
    env = jinja2.Environment()
    template_source = "Hello {{ name }}!"
    template = env.from_string(template_source)
    result = template.render(name="World")
    print(f"✓ Basic rendering: {result}")
except Exception as e:
    print(f"✗ Basic rendering failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Verify adaptive renderer is attached to template
try:
    print(f"✓ Adaptive renderer type: {type(template.adaptive_renderer).__name__}")
except Exception as e:
    print(f"✗ Adaptive renderer not found: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Verify optimization strategies are being tracked
try:
    # Render multiple times to trigger optimization
    for i in range(5):
        result = template.render(name="User")
    
    # Get current strategies
    strategies = template.adaptive_renderer.strategies
    print(f"✓ Optimization strategies: {[s.id for s in strategies.values()]}")
except Exception as e:
    print(f"✗ Strategy tracking failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n✅ All minimal tests passed!")
print("The adaptive rendering system is correctly integrated with Jinja2.")
