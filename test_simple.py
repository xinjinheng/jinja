import sys
import os

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, 'src'))

# Import test module
import test_adaptive

try:
    test_adaptive.test_basic_rendering()
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
