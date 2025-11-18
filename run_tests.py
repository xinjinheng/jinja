#!/usr/bin/env python3
"""Entry point to run adaptive rendering tests."""

import os
import sys
import traceback

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import test_adaptive
    test_adaptive.test_basic_rendering()
    test_adaptive.test_loop_optimization()
    test_adaptive.test_conditional_optimization()
    test_adaptive.test_template_dependencies()
    test_adaptive.test_rl_model()
    test_adaptive.test_adaptive_rendering()
    test_adaptive.test_optimization_strategy_propagation()
    test_adaptive.test_strategy_conflict_resolution()
except Exception as e:
    print(f"Error running tests: {e}")
    traceback.print_exc()
    sys.exit(1)
