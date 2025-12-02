#!/usr/bin/env python3
"""Test cases for Jinja timeout control and exception enhancement features."""

import time
import asyncio
import jinja2
from jinja2 import TemplateTimeoutError, Environment, FileSystemLoader
from jinja2.ext import TimeoutExtension


def test_global_timeout_sync():
    """Test global timeout in synchronous mode."""
    print("Testing global timeout (sync)...")
    
    # Create environment with 1 second timeout
    env = Environment(
        timeout=1,
        enable_detailed_errors=True,
        enable_snapshot=True,
        snapshot_mask_sensitive=True
    )
    
    # Template that will run longer than timeout
    template = env.from_string("""
        {% for i in range(10) %}
            {{ i }}
            {% do time.sleep(0.5) %}
        {% endfor %}
    """)
    
    # Add time to globals
    template.globals['time'] = time
    
    try:
        result = template.render()
        print(f"ERROR: Template did not timeout! Result: {result}")
        return False
    except TemplateTimeoutError as e:
        print(f"✓ Timeout triggered successfully")
        print(f"  Timeout: {e.timeout}s, Elapsed: {e.elapsed:.2f}s")
        print(f"  Template: {e.name}")
        return True


def test_global_timeout_not_triggered():
    """Test that templates finishing before timeout work correctly."""
    print("\nTesting global timeout not triggered (sync)...")
    
    env = Environment(timeout=5)
    template = env.from_string("Hello {{ name }}!")
    
    result = template.render(name="World")
    assert result == "Hello World!"
    print(f"✓ Template rendered successfully: {result}")
    return True


def test_exception_enhancement():
    """Test that exceptions have enhanced context information."""
    print("\nTesting exception enhancement...")
    
    env = Environment(
        enable_detailed_errors=True,
        enable_snapshot=True
    )
    template = env.from_string("Hello {{ undefined_variable }}!")
    
    try:
        template.render(name="World")
        print("ERROR: Exception not raised!")
        return False
    except jinja2.UndefinedError as e:
        print(f"✓ Exception raised correctly: {type(e).__name__}")
        print(f"  Template name: {getattr(e, 'template_name', 'N/A')}")
        print(f"  Template filename: {getattr(e, 'template_filename', 'N/A')}")
        print(f"  Render elapsed: {getattr(e, 'render_elapsed', 'N/A')}")
        print(f"  Context snapshot available: {'context_snapshot' in dir(e)}")
        return True


async def test_global_timeout_async():
    """Test global timeout in asynchronous mode."""
    print("\nTesting global timeout (async)...")
    
    env = Environment(
        timeout=1,
        enable_async=True
    )
    
    template = env.from_string("""
        {% for i in range(10) %}
            {{ i }}
            {% do asyncio.sleep(0.5) %}
        {% endfor %}
    """)
    
    # Add asyncio to globals
    template.globals['asyncio'] = asyncio
    
    try:
        result = await template.render_async()
        print(f"ERROR: Template did not timeout! Result: {result}")
        return False
    except TemplateTimeoutError as e:
        print(f"✓ Async timeout triggered successfully")
        print(f"  Timeout: {e.timeout}s, Elapsed: {e.elapsed:.2f}s")
        return True


def test_block_level_timeout():
    """Test block-level timeout extension."""
    print("\nTesting block level timeout...")
    
    env = Environment(
        enable_detailed_errors=True,
        extensions=[TimeoutExtension]
    )
    
    # Test standalone timeout tag
    template = env.from_string("""
        Before timeout block
        {% timeout 0.5 %}
            {% for i in range(10) %}
                {{ i }}
                {% do time.sleep(0.2) %}
            {% endfor %}
        {% endtimeout %}
        After timeout block
    """)
    
    template.globals['time'] = time
    
    try:
        result = template.render()
        print(f"ERROR: Block did not timeout! Result: {result}")
        return False
    except TemplateTimeoutError as e:
        print(f"✓ Block level timeout triggered successfully")
        return True


def test_block_with_timeout_parameter():
    """Test block with timeout parameter."""
    print("\nTesting block with timeout parameter...")
    
    env = Environment(
        enable_detailed_errors=True,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% block content timeout=0.5 %}
            {% for i in range(10) %}
                {{ i }}
                {% do time.sleep(0.2) %}
            {% endfor %}
        {% endblock %}
    """)
    
    template.globals['time'] = time
    
    try:
        result = template.render()
        print(f"ERROR: Block did not timeout! Result: {result}")
        return False
    except TemplateTimeoutError as e:
        print(f"✓ Block with timeout parameter triggered successfully")
        return True


def test_sensitive_data_masking():
    """Test that sensitive data is masked in context snapshots."""
    print("\nTesting sensitive data masking...")
    
    env = Environment(
        enable_snapshot=True,
        snapshot_mask_sensitive=True
    )
    
    template = env.from_string("Hello {{ name }}! Your password is {{ password }}")
    
    try:
        # This will not raise an exception, just create context snapshot
        ctx = template.new_context({"name": "Alice", "password": "secret123", "api_key": "abc123xyz"})
        snapshot = template._create_context_snapshot(ctx)
        
        print(f"✓ Sensitive data masking working:")
        print(f"  name: {snapshot['name']}")
        print(f"  password: {snapshot['password']}")
        print(f"  api_key: {snapshot['api_key']}")
        
        assert snapshot['password'] == "**********"
        assert snapshot['api_key'] == "**********"
        return True
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    """Run all tests."""
    print("Running Jinja timeout control tests...\n")
    
    tests = [
        test_global_timeout_sync,
        test_global_timeout_not_triggered,
        test_exception_enhancement,
        test_sensitive_data_masking,
        test_block_level_timeout,
        test_block_with_timeout_parameter
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test {test.__name__} failed with exception: {e}")
            failed += 1
    
    # Run async test
    try:
        if asyncio.run(test_global_timeout_async()):
            passed += 1
        else:
            failed += 1
    except Exception as e:
        print(f"✗ Test test_global_timeout_async failed with exception: {e}")
        failed += 1
    
    print(f"\n{'='*50}")
    print(f"Tests passed: {passed}/{passed+failed}")
    print(f"Tests failed: {failed}/{passed+failed}")
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
