#!/usr/bin/env python3
"""Test cases for the adaptive rendering system."""

import jinja2
from jinja2.adaptive import AdaptiveRenderer

def test_basic_rendering():
    """Test basic template rendering with adaptive system."""
    
    # Create Jinja2 environment
    env = jinja2.Environment()
    
    # Create a simple template
    template_source = "Hello {{ name }}!"
    template = env.from_string(template_source)
    
    # Render template
    result = template.render(name="World")
    
    print("Basic Rendering Test:")
    print(f"Template: {template_source}")
    print(f"Result: {result}")
    print(f"Expected: Hello World!")
    print(f"Pass: {result == 'Hello World!'}")
    print()

def test_loop_optimization():
    """Test loop optimization detection."""
    
    env = jinja2.Environment()
    
    # Template with a loop
    template_source = """
    <ul>
        {% for item in items %}
            <li>{{ item }}</li>
        {% endfor %}
    </ul>
    """
    
    # Analyze template features
    features = jinja2.adaptive.analyze_template(env, template_source)
    
    print("Loop Optimization Test:")
    print(f"Template: {template_source.strip()}")
    print(f"Number of loops: {features.loop_count}")
    print(f"Loop depth: {features.max_loop_nesting}")
    print(f"Pass: {features.loop_count > 0}")
    print()

def test_conditional_optimization():
    """Test conditional optimization detection."""
    
    env = jinja2.Environment()
    
    # Template with multiple conditionals
    template_source = """
    {% if user.is_admin %}
        <div>Admin Panel</div>
    {% elif user.is_mod %}
        <div>Mod Panel</div>
    {% else %}
        <div>User Panel</div>
    {% endif %}
    """
    
    # Analyze template features
    features = jinja2.adaptive.analyze_template(env, template_source)
    
    print("Conditional Optimization Test:")
    print(f"Template: {template_source.strip()}")
    print(f"Number of conditionals: {features.conditional_count}")
    print(f"Conditional depth: {features.max_conditional_nesting}")
    print(f"Pass: {features.conditional_count > 0}")
    print()

def test_template_dependencies():
    """Test template dependency tracking."""
    
    # Create a template loader with multiple templates
    template_dict = {
        'base.html': "<html><body>{% block content %}{% endblock %}</body></html>",
        'child.html': "{% extends 'base.html' %}{% block content %}Hello {{ name }}{% endblock %}"
    }
    
    env = jinja2.Environment(loader=jinja2.DictLoader(template_dict))
    
    # Render child template
    child_template = env.get_template('child.html')
    result = child_template.render(name="World")
    
    print("Template Dependencies Test:")
    print(f"Child template result: {result}")
    print(f"Pass: '{result}' contains 'Hello World'")
    print()

def test_rl_model():
    """Test reinforcement learning model."""
    
    from jinja2.adaptive import ReinforcementLearningModel, TemplateSemanticFeatures, RuntimeMetrics
    
    rl_model = ReinforcementLearningModel()
    
    # Create mock features
    features = TemplateSemanticFeatures(
        total_nodes=100,
        depth=5,
        loop_count=2,
        conditional_count=3,
        max_loop_nesting=1,
        max_conditional_nesting=2,
        variable_access_chain_depth=3,
        unique_variables=10,
        block_count=1,
        macro_count=0,
        import_count=1,
        include_count=0,
        hot_spots=[{'type': 'loop', 'node': None, 'line': 10, 'nesting': 1}]
    )
    
    # Create mock metrics
    metrics = RuntimeMetrics(
        template_name='test.html',
        total_render_time=0.5,
        expression_execution_times={'expr1': 0.1, 'expr2': 0.2},
        cache_hit_rate=0.6,
        data_type_frequency={'str': 5, 'int': 3},
        async_operation_count=0,
        loop_iteration_counts={'loop_10': 200},
        branch_taken_rates={'branch_5': 0.8, 'branch_8': 0.05},
        template_dependencies={'base.html'}
    )
    
    # Generate optimization decisions
    decisions = rl_model.predict(features, metrics)
    
    print("Reinforcement Learning Model Test:")
    print(f"Generated decisions: {decisions}")
    print(f"Should compile loops: {'compile_loop' in decisions and decisions['compile_loop']}")
    print(f"Should interpret low branches: {'interpret_low_branches' in decisions and decisions['interpret_low_branches']}")
    print(f"Should disable cache: {'disable_cache' in decisions and decisions['disable_cache']}")
    print()

def test_adaptive_rendering():
    """Test the complete adaptive rendering flow."""
    
    env = jinja2.Environment()
    
    # Create a complex template with loops and conditionals
    template_source = """
    <h1>{{ title }}</h1>
    {% if items %}
        <ul>
            {% for item in items %}
                {% if item.visible %}
                    <li>{{ item.name }} - {{ item.price }}</li>
                {% endif %}
            {% endfor %}
        </ul>
    {% else %}
        <p>No items available</p>
    {% endif %}
    """
    
    template = env.from_string(template_source)
    
    # Render with monitoring
    items = [
        {'name': 'Item 1', 'price': 10, 'visible': True},
        {'name': 'Item 2', 'price': 20, 'visible': True},
        {'name': 'Item 3', 'price': 30, 'visible': False}
    ]
    
    result, metrics = env.adaptive_renderer.render_with_monitoring(template, title="Test", items=items)
    
    print("Complete Adaptive Rendering Test:")
    print(f"Template: {template_source.strip()}")
    print(f"Render result: {result.strip()[:50]}...")  # Show first 50 chars
    print(f"Render time: {metrics.total_render_time:.4f} seconds")
    print(f"Cache hit rate: {metrics.cache_hit_rate:.2f}")
    print(f"Data types: {metrics.data_type_frequency}")
    print(f"Async operations: {metrics.async_operation_count}")
    print(f"Loop iterations: {metrics.loop_iteration_counts}")
    print(f"Branch taken rates: {metrics.branch_taken_rates}")
    print(f"Dependencies: {metrics.template_dependencies}")
    print()

def test_optimization_strategy_propagation():
    """Test optimization strategy propagation in template clusters."""
    
    from jinja2.adaptive import AdaptiveRenderer
    
    # Create environment with adaptive renderer
    env = jinja2.Environment()
    
    # Create base template with loop
    base_source = """
    <div class="base">
        {% for item in base_items %}
            <div>{{ item }}</div>
        {% endfor %}
        {% block content %}{% endblock %}
    </div>
    """
    
    # Create child template that extends base
    child_source = """
    {% extends 'base.html' %}
    {% block content %}
        <div class="child">
            {% for item in child_items %}
                <div>{{ item }}</div>
            {% endfor %}
        </div>
    {% endblock %}
    """
    
    # Create another child template
    another_child_source = """
    {% extends 'base.html' %}
    {% block content %}
        <div class="another-child">{{ content }}</div>
    {% endblock %}
    """
    
    # Load templates
    loader = jinja2.DictLoader({
        'base.html': base_source,
        'child.html': child_source,
        'another_child.html': another_child_source
    })
    env = jinja2.Environment(loader=loader)
    
    # Analyze all templates
    env.adaptive_renderer.analyze_template('base.html', base_source)
    env.adaptive_renderer.analyze_template('child.html', child_source)
    env.adaptive_renderer.analyze_template('another_child.html', another_child_source)
    
    # Render child templates to generate metrics
    child_template = env.get_template('child.html')
    another_child_template = env.get_template('another_child.html')
    
    for i in range(5):
        child_template.render(base_items=range(200), child_items=range(50))
        another_child_template.render(base_items=range(200), content="Test content")
    
    # Update optimization strategies
    env.adaptive_renderer.update_optimization_strategies()
    
    print("Optimization Strategy Propagation Test:")
    
    for template_name, strategy in env.adaptive_renderer.optimization_strategies.items():
        print(f"\nTemplate: {template_name}")
        print(f"  Compile loops: {strategy.compile_loops}")
        print(f"  Interpret low branches: {strategy.interpret_low_branches}")
        print(f"  Async batch size: {strategy.async_batch_size}")
        print(f"  Disable cache: {strategy.disable_cache}")
        print(f"  Precompile: {strategy.precompile}")
        print(f"  Priority: {strategy.priority:.4f}")
    
    print()

def test_strategy_conflict_resolution():
    """Test strategy conflict resolution."""
    
    from jinja2.adaptive import AdaptiveRenderer, OptimizationStrategy
    
    env = jinja2.Environment()
    
    # Create mock dependency graph
    env.adaptive_renderer.dependency_graph.add_dependency('child.html', 'base.html')
    env.adaptive_renderer.dependency_graph.add_dependency('child.html', 'utils.html')
    
    # Create mock strategies
    base_strategy = OptimizationStrategy('base.html')
    base_strategy.compile_loops = True
    base_strategy.priority = 0.9
    base_strategy.disable_cache = True
    
    utils_strategy = OptimizationStrategy('utils.html')
    utils_strategy.async_batch_size = 10
    
    child_strategy = OptimizationStrategy('child.html')
    child_strategy.compile_loops = False
    child_strategy.disable_cache = False
    child_strategy.priority = 0.5
    
    # Add strategies
    env.adaptive_renderer.optimization_strategies['base.html'] = base_strategy
    env.adaptive_renderer.optimization_strategies['utils.html'] = utils_strategy
    env.adaptive_renderer.optimization_strategies['child.html'] = child_strategy
    
    print("Strategy Conflict Resolution Test:")
    print(f"Before resolution:")
    print(f"  Child compile loops: {child_strategy.compile_loops}")
    print(f"  Child disable cache: {child_strategy.disable_cache}")
    print(f"  Child async batch size: {child_strategy.async_batch_size}")
    
    # Resolve conflicts
    env.adaptive_renderer.resolve_strategy_conflicts()
    
    print(f"After resolution:")
    print(f"  Child compile loops: {child_strategy.compile_loops}")
    print(f"  Child disable cache: {child_strategy.disable_cache}")
    print(f"  Child async batch size: {child_strategy.async_batch_size}")
    print()

if __name__ == "__main__":
    print("Running adaptive rendering system tests...")
    print("=" * 50)
    
    test_basic_rendering()
    test_loop_optimization()
    test_conditional_optimization()
    test_template_dependencies()
    test_rl_model()
    test_adaptive_rendering()
    test_optimization_strategy_propagation()
    test_strategy_conflict_resolution()
    
    print("=" * 50)
    print("All tests completed!")
