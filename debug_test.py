import sys
import os

print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
print(f"Adding src path: {src_path}")
sys.path.insert(0, src_path)

print("sys.path:")
for path in sys.path:
    print(f"  {path}")

try:
    import jinja2
    print(f"Imported jinja2 successfully")
    print(f"Jinja2 version: {jinja2.__version__}")
    print(f"Jinja2 path: {jinja2.__file__}")
    
    import jinja2.adaptive
    print("Imported jinja2.adaptive successfully")
    
    # Create a simple test
    env = jinja2.Environment()
    template = env.from_string("Hello {{ name }}!")
    result = template.render(name="World")
    print(f"Template rendering result: {result}")
    print("Test passed!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
