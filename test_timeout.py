#!/usr/bin/env python3
"""Test script for Jinja timeout control functionality."""

import time
import sys
import os

# Add the source directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from jinja2 import Environment, FileSystemLoader, TemplateTimeoutError

def test_template_timeout():
    """Test template-level timeout control."""
    print("Testing template-level timeout control...")
    
    # Create environment with timeout
    env = Environment(
        loader=FileSystemLoader('templates'),
        timeout=2.0,  # 2 seconds timeout
        enable_timeout_details=True
    )
    
    # Test template that will timeout
    template = env.from_string("""
        {% for i in range(10) %}
            {{ i }}
            {% do time.sleep(0.5) %}
        {% endfor %}
    """)
    
    try:
        # Add time function to globals
        template.globals['time'] = time
        
        # Render template
        result = template.render()
        print(f"Template rendered successfully: {result}")
    except TemplateTimeoutError as e:
        print(f"Template timeout occurred: {e}")
        print(f"Timeout: {e.timeout}s, Elapsed: {e.elapsed}s")
        print(f"Template name: {e.template_name}")
        print(f"Filename: {e.filename}")
        print(f"Line number: {e.lineno}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def test_block_timeout():
    """Test block-level timeout control."""
    print("\nTesting block-level timeout control...")
    
    # Create environment and add timeout extension
    env = Environment(
        loader=FileSystemLoader('templates'),
        timeout=5.0,  # Default timeout
        enable_timeout_details=True
    )
    
    # Add timeout extension
    env.add_timeout_extension()
    
    # Test template with timeout block
    template = env.from_string("""
        This is outside the timeout block.
        
        {% timeout 2 %}
            {% for i in range(10) %}
                {{ i }}
                {% do time.sleep(0.5) %}
            {% endfor %}
        {% endtimeout %}
        
        This is after the timeout block.
    """)
    
    try:
        # Add time function to globals
        template.globals['time'] = time
        
        # Render template
        result = template.render()
        print(f"Template rendered successfully: {result}")
    except TemplateTimeoutError as e:
        print(f"Block timeout occurred: {e}")
        print(f"Timeout: {e.timeout}s, Elapsed: {e.elapsed}s")
        print(f"Template name: {e.template_name}")
        print(f"Filename: {e.filename}")
        print(f"Line number: {e.lineno}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def test_async_timeout():
    """Test async template timeout control."""
    print("\nTesting async template timeout control...")
    
    import asyncio
    
    # Create environment with async support
    env = Environment(
        loader=FileSystemLoader('templates'),
        timeout=2.0,  # 2 seconds timeout
        enable_timeout_details=True,
        enable_async=True
    )
    
    # Test template that will timeout
    template = env.from_string("""
        {% for i in range(10) %}
            {{ i }}
            {% do asyncio.sleep(0.5) %}
        {% endfor %}
    """)
    
    async def render_template():
        try:
            # Add asyncio to globals
            template.globals['asyncio'] = asyncio
            
            # Render template asynchronously
            result = await template.render_async()
            print(f"Async template rendered successfully: {result}")
        except TemplateTimeoutError as e:
            print(f"Async template timeout occurred: {e}")
            print(f"Timeout: {e.timeout}s, Elapsed: {e.elapsed}s")
        except Exception as e:
            print(f"Unexpected async error: {e}")
    
    # Run async test
    asyncio.run(render_template())

if __name__ == "__main__":
    test_template_timeout()
    test_block_timeout()
    test_async_timeout()