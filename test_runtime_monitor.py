import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from jinja2.adaptive import RuntimeMonitor

try:
    print("Testing RuntimeMonitor...")
    
    # Create monitor instance
    monitor = RuntimeMonitor()
    
    # Test basic functionality
    monitor.start()
    
    # Test recording methods
    monitor.record_expression("test_expr", 0.1)
    monitor.record_cache_access(True)
    monitor.record_data_type("string")
    monitor.record_branch("branch1", True)
    monitor.record_branch("branch1", False)
    monitor.record_loop_iteration("loop1")
    monitor.record_loop_iteration("loop1")
    
    # Get metrics
    metrics = monitor.get_metrics("test_template")
    print(f"✓ Metrics retrieved: {metrics}")
    
    print("🎉 RuntimeMonitor test passed!")
    
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()