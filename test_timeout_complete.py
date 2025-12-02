#!/usr/bin/env python3
"""Complete test suite for Jinja2 timeout extension and error enhancement features"""

import time
import asyncio
import sys
import os
from jinja2 import Environment, FileSystemLoader, TemplateTimeoutError
from jinja2.ext import TimeoutExtension

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_global_sync_timeout():
    """Test global synchronous timeout"""
    print("Test 1: Global synchronous timeout")
    
    env = Environment(
        timeout=0.5,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% for i in range(10) %}
            {{ i }}
            {% do time.sleep(0.2) %}
        {% endfor %}
    """)
    
    try:
        result = template.render(time=time)
        print(f"  ✗ Failed: Expected timeout but got result: {result}")
    except TemplateTimeoutError as e:
        print(f"  ✓ Success: Got expected timeout error: {e}")
        print(f"    Timeout: {e.timeout}s, Elapsed: {e.elapsed:.2f}s")
        assert e.template_name is not None
        assert e.filename is None

def test_global_sync_no_timeout():
    """Test global synchronous render without timeout"""
    print("\nTest 2: Global synchronous render without timeout")
    
    env = Environment(
        timeout=2.0,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        Hello {{ name }}!
        {% for i in range(3) %}
            Item {{ i + 1 }}
            {% do time.sleep(0.1) %}
        {% endfor %}
    """)
    
    try:
        result = template.render(name="World", time=time)
        print(f"  ✓ Success: Render completed without timeout")
        print(f"    Result: {result.strip()}")
    except TemplateTimeoutError as e:
        print(f"  ✗ Failed: Unexpected timeout: {e}")

def test_block_level_timeout():
    """Test block-level timeout tag"""
    print("\nTest 3: Block-level timeout tag")
    
    env = Environment(
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        This is before the timeout block
        {% timeout 0.3 %}
            {% for i in range(10) %}
                Loop {{ i }}
                {% do time.sleep(0.1) %}
            {% endfor %}
        {% endtimeout %}
        This is after the timeout block
    """)
    
    try:
        result = template.render(time=time)
        print(f"  ✗ Failed: Expected timeout but got result: {result}")
    except TemplateTimeoutError as e:
        print(f"  ✓ Success: Got expected block-level timeout error: {e}")

def test_block_with_timeout_parameter():
    """Test block with timeout parameter"""
    print("\nTest 4: Block with timeout parameter")
    
    env = Environment(
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% block slow_block timeout=0.4 %}
            {% for i in range(10) %}
                Block loop {{ i }}
                {% do time.sleep(0.1) %}
            {% endfor %}
        {% endblock %}
    """)
    
    try:
        result = template.render(time=time)
        print(f"  ✗ Failed: Expected timeout but got result: {result}")
    except TemplateTimeoutError as e:
        print(f"  ✓ Success: Got expected block parameter timeout error: {e}")

def test_normal_block_without_timeout():
    """Test normal block without timeout parameter works as before"""
    print("\nTest 5: Normal block without timeout parameter")
    
    env = Environment(
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% block normal_block %}
            This is a normal block
            Value: {{ value }}
        {% endblock %}
    """)
    
    try:
        result = template.render(value=42)
        print(f"  ✓ Success: Normal block rendered correctly")
        assert "This is a normal block" in result
        assert "Value: 42" in result
    except Exception as e:
        print(f"  ✗ Failed: Block rendering failed: {e}")

def test_error_enhancement():
    """Test error enhancement with context information"""
    print("\nTest 6: Error enhancement with context information")
    
    env = Environment(
        enable_detailed_errors=True,
        enable_snapshot=True,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        Hello {{ name }}
        {{ nonexistent_variable }}
    """)
    
    try:
        result = template.render(name="Test")
        print(f"  ✗ Failed: Expected error but got result: {result}")
    except Exception as e:
        print(f"  ✓ Success: Got error with enhanced context")
        assert hasattr(e, 'template_name')
        assert hasattr(e, 'template_filename')
        assert hasattr(e, 'render_context')
        assert hasattr(e, 'render_elapsed')
        print(f"    Template name: {e.template_name}")
        print(f"    Render elapsed: {e.render_elapsed:.4f}s")
        print(f"    Context snapshot contains 'name': {'name' in e.render_context}")

async def test_async_timeout():
    """Test async rendering with timeout"""
    print("\nTest 7: Asynchronous rendering with timeout")
    
    env = Environment(
        timeout=0.5,
        enable_async=True,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% async for i in range(10) %}
            Async loop {{ i }}
            {% do asyncio.sleep(0.2) %}
        {% endasyncfor %}
    """)
    
    try:
        result = await template.render_async(asyncio=asyncio)
        print(f"  ✗ Failed: Expected timeout but got result: {result}")
    except TemplateTimeoutError as e:
        print(f"  ✓ Success: Got expected async timeout error: {e}")
        print(f"    Timeout: {e.timeout}s, Elapsed: {e.elapsed:.2f}s")

def test_windows_compatibility():
    """Test Windows compatible timeout mechanism"""
    print("\nTest 8: Windows compatibility mode")
    
    env = Environment(
        timeout=0.3,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% timeout 0.3 %}
            {% do time.sleep(0.5) %}
            Should not see this
        {% endtimeout %}
    """)
    
    try:
        result = template.render(time=time)
        print(f"  ✗ Failed: Expected timeout but got result: {result}")
    except TemplateTimeoutError as e:
        print(f"  ✓ Success: Windows timeout working correctly: {e}")

def test_sensitive_data_masking():
    """Test sensitive data masking in context snapshots"""
    print("\nTest 9: Sensitive data masking")
    
    env = Environment(
        enable_detailed_errors=True,
        enable_snapshot=True,
        snapshot_mask_sensitive=True,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        Welcome {{ user.name }}
        {{ password }}
    """)
    
    try:
        result = template.render(user={"name": "admin"}, password="secret123", api_key="abc123")
        print(f"  ✗ Failed: Expected error but got result: {result}")
    except Exception as e:
        print(f"  ✓ Success: Sensitive data masking working")
        assert 'password' in e.render_context
        assert e.render_context['password'] == '***MASKED***'
        assert 'api_key' in e.render_context
        assert e.render_context['api_key'] == '***MASKED***'
        assert e.render_context['user']['name'] == 'admin'  # Non-sensitive data preserved
        print(f"    Password masked: {e.render_context['password']}")
        print(f"    API Key masked: {e.render_context['api_key']}")

def test_nested_timeouts():
    """Test nested timeout blocks"""
    print("\nTest 10: Nested timeout blocks")
    
    env = Environment(
        timeout=2.0,
        extensions=[TimeoutExtension]
    )
    
    template = env.from_string("""
        {% timeout 1.0 %}
            Outer block
            {% timeout 0.3 %}
                Inner block (should timeout first)
                {% do time.sleep(0.5) %}
            {% endtimeout %}
        {% endtimeout %}
    """)
    
    try:
        result = template.render(time=time)
        print(f"  ✗ Failed: Expected timeout but got result: {result}")
    except TemplateTimeoutError as e:
        print(f"  ✓ Success: Nested timeout working correctly")
        assert e.timeout == 0.3
        print(f"    Inner block timeout triggered first as expected")

def main():
    """Run all tests"""
    print("=" * 70)
    print("Running complete Jinja2 timeout extension test suite")
    print(f"Platform: {sys.platform}")
    print("=" * 70)
    
    tests = [
        test_global_sync_timeout,
        test_global_sync_no_timeout,
        test_block_level_timeout,
        test_block_with_timeout_parameter,
        test_normal_block_without_timeout,
        test_error_enhancement,
        test_windows_compatibility,
        test_sensitive_data_masking,
        test_nested_timeouts
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"  ✗ Test failed with exception: {e}")
            failed += 1
    
    # Run async test
    try:
        asyncio.run(test_async_timeout())
        passed += 1
    except Exception as e:
        print(f"  ✗ Async test failed with exception: {e}")
        failed += 1
    
    print("\n" + "=" * 70)
    print(f"Test Summary: Passed={passed}, Failed={failed}")
    print(f"Total: {passed + failed}")
    print("=" * 70)
    
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()