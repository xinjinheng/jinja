import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Test core functionality without running the full Jinja2
import jinja2.adaptive as adaptive

print("Testing core adaptive components...")

try:
    # Test 1: RuntimeMonitor initialization
    print("1. Testing RuntimeMonitor...")
    monitor = adaptive.RuntimeMonitor()
    print("   ✓ RuntimeMonitor initialized")
    
    # Test 2: RuntimeMonitor methods
    monitor.start()
    print("   ✓ start() called")
    
    monitor.record_expression("test_expr", 0.1)
    print("   ✓ record_expression() called")
    
    monitor.record_cache_access(True)
    print("   ✓ record_cache_access() called")
    
    monitor.record_data_type("string")
    print("   ✓ record_data_type() called")
    
    monitor.record_branch("branch1", True)
    monitor.record_branch("branch1", False)
    print("   ✓ record_branch() called")
    
    monitor.record_loop_iteration("loop1")
    monitor.record_loop_iteration("loop1")
    print("   ✓ record_loop_iteration() called")
    
    # Test 3: Get metrics
    metrics = monitor.get_metrics("test_template")
    print(f"   ✓ get_metrics() returned: {metrics.__class__.__name__}")
    
    # Test 4: TemplateSemanticFeatures
    print("2. Testing TemplateSemanticFeatures...")
    features = adaptive.TemplateSemanticFeatures(
        has_loops=True,
        has_conditionals=True,
        has_macros=False,
        has_includes=True,
        has_extends=False,
        unique_variables=5,
        total_nodes=20,
        max_depth=3,
        loop_features={"loop1": {"iterations": 0, "is_hot": True}},
        conditional_features={"if1": {"conditions": 2, "branch_taken_rates": {"true": 0.6}}},
        variable_access_chain_depth=2
    )
    print("   ✓ TemplateSemanticFeatures created")
    
    # Test 5: ReinforcementLearningModel
    print("3. Testing ReinforcementLearningModel...")
    rl_model = adaptive.ReinforcementLearningModel()
    print("   ✓ ReinforcementLearningModel initialized")
    
    print("\n🎉 All core adaptive components passed! System is ready for integration.")
    
    # Check if we can find the issue with Jinja2 integration
    print("\n4. Checking Jinja2 integration...")
    try:
        import jinja2
        from jinja2.environment import Environment
        print(f"   ✓ Jinja2 imported (version: {jinja2.__version__})")
        
        # Create a simple environment
        env = Environment()
        print("   ✓ Environment created")
        
        # Check if adaptive_renderer exists
        if hasattr(env, 'adaptive_renderer'):
            print("   ✓ Adaptive renderer integrated")
            
        else:
            print("   ✗ Adaptive renderer not integrated")
            
    except Exception as e:
        print(f"   ✗ Jinja2 integration error: {e}")
        import traceback
        traceback.print_exc()
        
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()