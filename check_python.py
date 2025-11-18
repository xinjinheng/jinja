import sys
import os
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")
print(f"Path: {sys.path}")

try:
    import jinja2
    print(f"Jinja2 imported: {jinja2.__version__}")
    print(f"Jinja2 path: {jinja2.__file__}")
except Exception as e:
    print(f"Error importing jinja2: {e}")
    import traceback
    traceback.print_exc()