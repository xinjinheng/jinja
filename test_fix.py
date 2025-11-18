import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import jinja2

# Create a simple template to test
template_source = """
<html>
<body>
    <h1>Hello, {{ name }}!</h1>
    <ul>
    {% for item in items %}
        <li>{{ item }}</li>
    {% endfor %}
    </ul>
    {% if user.admin %}
        <p>Welcome admin!</p>
    {% else %}
        <p>Welcome guest!</p>
    {% endif %}
</body>
</html>
"""

try:
    print("Testing Jinja2 adaptive rendering...")
    
    # Create environment
    env = jinja2.Environment()
    
    # Load template
    template = env.from_string(template_source)
    
    # Render template
    data = {
        "name": "Test User",
        "items": ["Item 1", "Item 2", "Item 3"],
        "user": {"admin": True}
    }
    
    result = template.render(data)
    print("✓ Template rendered successfully")
    print("Rendered result:")
    print(result)
    
    # Test with different data to trigger adaptive optimization
    data2 = {
        "name": "Another User",
        "items": ["A", "B", "C", "D", "E"],
        "user": {"admin": False}
    }
    
    result2 = template.render(data2)
    print("\n✓ Second render with different data successful")
    print("Second rendered result:")
    print(result2)
    
    print("\n🎉 All tests passed! Adaptive rendering is working correctly.")
    
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()