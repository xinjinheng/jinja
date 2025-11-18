"""Adaptive rendering system with static semantic analysis and dynamic execution feedback."""

import typing as t
import math
import time
from dataclasses import dataclass
from collections import defaultdict, deque
from functools import wraps

from .nodes import Node, EvalContext, For, If, Block, Macro, Import, Include, CallBlock, Name, Getattr
from .visitor import NodeVisitor
from .environment import Environment


@dataclass
class TemplateSemanticFeatures:
    """Represents semantic features extracted from a template."""
    # Basic structure features
    total_nodes: int
    depth: int
    
    # Control flow features
    loop_count: int
    conditional_count: int
    max_loop_nesting: int
    max_conditional_nesting: int
    
    # Variable and dependency features
    variable_access_chain_depth: int
    unique_variables: int
    
    # Template structure features
    block_count: int
    macro_count: int
    import_count: int
    include_count: int
    
    # Hot spot indicators
    hot_spots: t.List[t.Dict[str, t.Any]]
    
    def to_vector(self) -> t.List[float]:
        """Convert features to a normalized vector for machine learning."""
        return [
            self.total_nodes,
            self.depth,
            self.loop_count,
            self.conditional_count,
            self.max_loop_nesting,
            self.max_conditional_nesting,
            self.variable_access_chain_depth,
            self.unique_variables,
            self.block_count,
            self.macro_count,
            self.import_count,
            self.include_count
        ]


class SemanticAnalyzer(NodeVisitor):
    """Static semantic analyzer that extracts features from template AST."""
    
    def __init__(self, environment: Environment):
        self.environment = environment
        self.features = TemplateSemanticFeatures(
            total_nodes=0,
            depth=0,
            loop_count=0,
            conditional_count=0,
            max_loop_nesting=0,
            max_conditional_nesting=0,
            variable_access_chain_depth=0,
            unique_variables=0,
            block_count=0,
            macro_count=0,
            import_count=0,
            include_count=0,
            hot_spots=[]
        )
        
        # Tracking state
        self.current_depth = 0
        self.current_loop_nesting = 0
        self.current_conditional_nesting = 0
        self.variables: t.Set[str] = set()
        self.variable_access_chains: t.List[t.List[str]] = []
    
    def visit(self, node: Node, *args: t.Any, **kwargs: t.Any) -> t.Any:
        """Visit a node and increment node count."""
        self.features.total_nodes += 1
        self.current_depth += 1
        
        if self.current_depth > self.features.depth:
            self.features.depth = self.current_depth
        
        result = super().visit(node, *args, **kwargs)
        self.current_depth -= 1
        
        return result
    
    def visit_For(self, node: For, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit a For node to track loop features."""
        self.features.loop_count += 1
        self.current_loop_nesting += 1
        
        if self.current_loop_nesting > self.features.max_loop_nesting:
            self.features.max_loop_nesting = self.current_loop_nesting
        
        # Identify hot spots
        self.features.hot_spots.append({
            'type': 'loop',
            'node': node,
            'line': getattr(node, 'lineno', 0),
            'nesting': self.current_loop_nesting
        })
        
        super().visit_For(node, *args, **kwargs)
        self.current_loop_nesting -= 1
    
    def visit_If(self, node: If, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit an If node to track conditional features."""
        self.features.conditional_count += 1
        self.current_conditional_nesting += 1
        
        if self.current_conditional_nesting > self.features.max_conditional_nesting:
            self.features.max_conditional_nesting = self.current_conditional_nesting
        
        # Identify hot spots
        self.features.hot_spots.append({
            'type': 'conditional',
            'node': node,
            'line': getattr(node, 'lineno', 0),
            'nesting': self.current_conditional_nesting
        })
        
        super().visit_If(node, *args, **kwargs)
        self.current_conditional_nesting -= 1
    
    def visit_Block(self, node: Block, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit a Block node."""
        self.features.block_count += 1
        super().visit_Block(node, *args, **kwargs)
    
    def visit_Macro(self, node: Macro, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit a Macro node."""
        self.features.macro_count += 1
        super().visit_Macro(node, *args, **kwargs)
    
    def visit_Import(self, node: Import, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit an Import node."""
        self.features.import_count += 1
        super().visit_Import(node, *args, **kwargs)
    
    def visit_Include(self, node: Include, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit an Include node."""
        self.features.include_count += 1
        super().visit_Include(node, *args, **kwargs)
    
    def visit_Name(self, node: Name, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit a Name node to track variables."""
        if hasattr(node, 'name'):
            self.variables.add(node.name)
        super().generic_visit(node, *args, **kwargs)
    
    def visit_Getattr(self, node: Getattr, *args: t.Any, **kwargs: t.Any) -> None:
        """Visit a Getattr node to track variable access chains."""
        # Track access chain depth
        chain_depth = 1
        current = node
        while hasattr(current, 'node'):
            if isinstance(current.node, Getattr):
                chain_depth += 1
            current = current.node
        
        if chain_depth > self.features.variable_access_chain_depth:
            self.features.variable_access_chain_depth = chain_depth
        
        super().visit_Getattr(node, *args, **kwargs)
    
    def analyze(self, node: Node) -> TemplateSemanticFeatures:
        """Analyze the AST and return semantic features."""
        self.visit(node)
        self.features.unique_variables = len(self.variables)
        return self.features


def analyze_template(environment: Environment, template_source: str) -> TemplateSemanticFeatures:
    """Analyze a template source and extract semantic features."""
    from .parser import Parser
    
    # Check if we have a cached analysis for this template source
    import hashlib
    template_hash = hashlib.sha256(template_source.encode('utf-8')).hexdigest()
    
    # Use environment-specific cache
    if not hasattr(environment, '_semantic_analysis_cache'):
        environment._semantic_analysis_cache = {}  # type: ignore
    
    if template_hash in environment._semantic_analysis_cache:  # type: ignore
        return environment._semantic_analysis_cache[template_hash]  # type: ignore
    
    # Parse template to AST
    parser = Parser(environment, template_source)
    ast = parser.parse()
    
    # Analyze AST
    analyzer = SemanticAnalyzer(environment)
    features = analyzer.analyze(ast)
    
    # Cache the analysis results
    environment._semantic_analysis_cache[template_hash] = features  # type: ignore
    
    return features


@dataclass
class RuntimeMetrics:
    """Represents runtime metrics collected during template rendering."""
    template_name: str
    total_render_time: float
    expression_execution_times: t.Dict[str, float]
    cache_hit_rate: float
    data_type_frequency: t.Dict[str, int]
    async_operation_count: int
    loop_iteration_counts: t.Dict[str, int]
    branch_taken_rates: t.Dict[str, float]
    template_dependencies: t.Set[str]


class RuntimeMonitor:
    """Monitors runtime metrics during template rendering."""
    
    def __init__(self):
        self.start_time = 0.0
        self.expression_times = defaultdict(float)
        self.cache_hits = 0
        self.cache_misses = 0
        self.data_types = defaultdict(int)
        self.async_ops = 0
        self.loop_iterations = defaultdict(int)
        self.branch_takes = defaultdict(int)
        self.branch_total = defaultdict(int)
        self.dependencies = set()
    
    def start(self) -> None:
        """Start monitoring."""
        self.start_time = time.perf_counter()
    
    def end(self) -> float:
        """End monitoring and return total time."""
        return time.perf_counter() - self.start_time
    
    def record_expression(self, expr_id: str, time: float) -> None:
        """Record execution time for an expression."""
        self.expression_times[expr_id] += time
    
    def record_cache_access(self, hit: bool) -> None:
        """Record cache access result."""
        if hit:
            self.cache_hits += 1
        else:
            self.cache_misses += 1
    
    def record_data_type(self, data_type: str) -> None:
        """Record occurrence of a data type."""
        self.data_types[data_type] += 1
    
    def record_async_operation(self) -> None:
        """Record an async operation."""
        self.async_ops += 1
    
    def record_loop_iteration(self, loop_id: str) -> None:
        """Record a loop iteration."""
        self.loop_iterations[loop_id] += 1
    
    def record_branch(self, branch_id: str, taken: bool) -> None:
        """Record branch execution."""
        self.branch_total[branch_id] += 1
        if taken:
            self.branch_takes[branch_id] += 1
    
    def record_dependency(self, template_name: str) -> None:
        """Record a template dependency."""
        self.dependencies.add(template_name)
    
    def get_metrics(self, template_name: str) -> RuntimeMetrics:
        """Generate metrics from collected data."""
        total_cache = self.cache_hits + self.cache_misses
        cache_hit_rate = self.cache_hits / total_cache if total_cache > 0 else 0.0
        
        branch_rates = {}
        for branch_id, total in self.branch_total.items():
            branch_rates[branch_id] = self.branch_takes[branch_id] / total if total > 0 else 0.0
        
        return RuntimeMetrics(
            template_name=template_name,
            total_render_time=self.end(),
            expression_execution_times=dict(self.expression_times),
            cache_hit_rate=cache_hit_rate,
            data_type_frequency=dict(self.data_types),
            async_operation_count=self.async_ops,
            loop_iteration_counts=dict(self.loop_iterations),
            branch_taken_rates=branch_rates,
            template_dependencies=self.dependencies
        )


class ReinforcementLearningModel:
    """Simple reinforcement learning model for optimization decisions."""
    
    def __init__(self):
        self.weights = {
            'loop_compilation_threshold': 100.0,
            'branch_interpretation_threshold': 0.1,
            'async_batch_size': 10.0,
            'cache_activation_threshold': 0.7,
            'precompile_benefit': 0.8,
            'interpret_benefit': 0.2
        }
        self.rewards = defaultdict(float)
        self.steps = 0
    
    def predict(self, features: TemplateSemanticFeatures, metrics: RuntimeMetrics) -> t.Dict[str, t.Any]:
        """Generate optimization decisions based on features and metrics."""
        decisions = {}
        
        # Decision: Compile high-frequency loops to C extension
        loop_features = [spot for spot in features.hot_spots if spot['type'] == 'loop']
        for loop in loop_features:
            loop_id = f"loop_{loop['line']}"
            iterations = metrics.loop_iteration_counts.get(loop_id, 0)
            if iterations > self.weights['loop_compilation_threshold']:
                decisions['compile_loop'] = True
                break
        
        # Decision: Use interpretation for low-taken branches
        for branch_id, rate in metrics.branch_taken_rates.items():
            if rate < self.weights['branch_interpretation_threshold']:
                decisions['interpret_low_branches'] = True
                break
        
        # Decision: Enable async batching
        if metrics.async_operation_count > 0:
            decisions['async_batch_size'] = int(self.weights['async_batch_size'])
        
        # Decision: Adjust cache strategy
        if metrics.cache_hit_rate < self.weights['cache_activation_threshold']:
            decisions['disable_cache'] = True
        
        # Decision: Precompile vs JIT
        if features.total_nodes > 1000 and metrics.total_render_time > 0.1:
            decisions['precompile'] = True
        
        return decisions
    
    def update(self, template_name: str, reward: float) -> None:
        """Update model weights based on reward."""
        self.rewards[template_name] += reward
        self.steps += 1
        
        # Simple adaptive learning rate
        if self.steps % 100 == 0:
            for key in self.weights:
                self.weights[key] *= 0.95


class OptimizationStrategy:
    """Represents an optimization strategy for a template."""
    
    def __init__(self, template_name: str):
        self.template_name = template_name
        self.compile_loops = False
        self.interpret_low_branches = False
        self.async_batch_size = 0
        self.disable_cache = False
        self.precompile = False
        self.priority = 0.0


class TemplateDependencyGraph:
    """Represents dependencies between templates."""
    
    def __init__(self):
        self.graph: t.Dict[str, t.Set[str]] = defaultdict(set)
        self.reverse_graph: t.Dict[str, t.Set[str]] = defaultdict(set)
    
    def add_dependency(self, template_name: str, dependency: str) -> None:
        """Add a dependency between templates."""
        self.graph[template_name].add(dependency)
        self.reverse_graph[dependency].add(template_name)
    
    def get_dependencies(self, template_name: str) -> t.Set[str]:
        """Get all dependencies for a template."""
        return self.graph[template_name]
    
    def get_dependents(self, template_name: str) -> t.Set[str]:
        """Get all templates that depend on this template."""
        return self.reverse_graph[template_name]
    
    def topological_sort(self) -> t.List[str]:
        """Return topological sort of templates."""
        in_degree = defaultdict(int)
        for node in self.graph:
            for neighbor in self.graph[node]:
                in_degree[neighbor] += 1
        
        queue = deque()
        for node in self.graph:
            if in_degree[node] == 0:
                queue.append(node)
        
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor in self.graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return order


class AdaptiveRenderer:
    """Main adaptive rendering system that integrates static and dynamic analysis."""
    
    def __init__(self, environment: Environment):
        self.environment = environment
        self.semantic_cache: t.Dict[str, TemplateSemanticFeatures] = {}
        self.metrics_history: t.Dict[str, t.List[RuntimeMetrics]] = defaultdict(list)
        self.rl_model = ReinforcementLearningModel()
        self.optimization_strategies: t.Dict[str, OptimizationStrategy] = {}
        self.dependency_graph = TemplateDependencyGraph()
    
    def analyze_template(self, template_name: str, template_source: str) -> None:
        """Analyze template and cache semantic features."""
        features = analyze_template(self.environment, template_source)
        self.semantic_cache[template_name] = features
    
    def render_with_monitoring(self, template, *args, **kwargs) -> tuple[str, RuntimeMetrics]:
        """Render template with runtime monitoring."""
        monitor = RuntimeMonitor()
        monitor.start()
        
        # Render template
        try:
            ctx = template.new_context(dict(*args, **kwargs))
            result = template.environment.concat(template.root_render_func(ctx))  # type: ignore
        except Exception:
            # Handle exception and ensure we still return metrics
            result = template.environment.handle_exception()
        
        # Collect metrics
        template_name = template.name if hasattr(template, 'name') and template.name is not None else 'unknown'
        metrics = monitor.get_metrics(template_name)
        
        # Store metrics
        if template_name not in self.metrics_history:
            self.metrics_history[template_name] = []
        self.metrics_history[template_name].append(metrics)
        
        # Update dependency graph
        for dep in metrics.template_dependencies:
            self.dependency_graph.add_dependency(template_name, dep)
        
        return result, metrics
    
    def update_optimization_strategies(self) -> None:
        """Update optimization strategies based on collected data."""
        for template_name, metrics_list in self.metrics_history.items():
            if template_name not in self.semantic_cache:
                continue
            
            # Use latest metrics
            latest_metrics = metrics_list[-1]
            features = self.semantic_cache[template_name]
            
            # Generate new strategy
            raw_decisions = self.rl_model.predict(features, latest_metrics)
            
            # Create strategy object
            strategy = OptimizationStrategy(template_name)
            strategy.compile_loops = raw_decisions.get('compile_loop', False)
            strategy.interpret_low_branches = raw_decisions.get('interpret_low_branches', False)
            strategy.async_batch_size = raw_decisions.get('async_batch_size', 0)
            strategy.disable_cache = raw_decisions.get('disable_cache', False)
            strategy.precompile = raw_decisions.get('precompile', False)
            
            # Calculate priority based on metrics
            strategy.priority = (latest_metrics.cache_hit_rate * 0.3 + 
                               (1.0 / (latest_metrics.total_render_time + 0.01)) * 0.7)
            
            # Update strategy
            self.optimization_strategies[template_name] = strategy
        
        # Propagate strategies through dependency graph
        self.propagate_strategies()
        
        # Resolve strategy conflicts
        self.resolve_strategy_conflicts()
    
    def propagate_strategies(self) -> None:
        """Propagate optimization strategies through the dependency graph."""
        # Propagate from base templates to dependent templates
        topo_order = self.dependency_graph.topological_sort()
        
        for template_name in reversed(topo_order):
            if template_name not in self.optimization_strategies:
                continue
            
            base_strategy = self.optimization_strategies[template_name]
            dependents = self.dependency_graph.get_dependents(template_name)
            
            for dependent_name in dependents:
                if dependent_name not in self.optimization_strategies:
                    continue
                
                dependent_strategy = self.optimization_strategies[dependent_name]
                
                # Propagate important strategies to dependents
                if base_strategy.compile_loops:
                    dependent_strategy.compile_loops = True
                if base_strategy.disable_cache:
                    dependent_strategy.disable_cache = True
                
                # Adjust priority
                dependent_strategy.priority = max(dependent_strategy.priority, base_strategy.priority * 0.5)
    
    def resolve_strategy_conflicts(self) -> None:
        """Resolve conflicts between strategies in template clusters."""
        for template_name, strategy in self.optimization_strategies.items():
            dependencies = self.dependency_graph.get_dependencies(template_name)
            
            # Check for async/sync conflicts
            has_async_deps = any(
                self.optimization_strategies[dep].async_batch_size > 0
                for dep in dependencies
                if dep in self.optimization_strategies
            )
            
            if has_async_deps:
                # If any dependency uses async batching, the template should too
                strategy.async_batch_size = max(strategy.async_batch_size, 5)
            
            # Check for cache conflicts
            has_cache_disabled_deps = any(
                self.optimization_strategies[dep].disable_cache
                for dep in dependencies
                if dep in self.optimization_strategies
            )
            
            if has_cache_disabled_deps:
                # If any dependency disables cache, the template should too
                strategy.disable_cache = True
    
    def apply_strategy(self, template_name: str, strategy: OptimizationStrategy) -> None:
        """Apply optimization strategy to template."""
        # This is a placeholder for actual strategy application
        # In a real implementation, this would modify the template compilation
        # or execution based on the strategy
        pass
    
    def get_optimized_template(self, template_name: str, template_source: str) -> None:
        """Get an optimized version of the template."""
        pass


__all__ = [
    'TemplateSemanticFeatures',
    'SemanticAnalyzer',
    'RuntimeMetrics',
    'RuntimeMonitor',
    'ReinforcementLearningModel',
    'AdaptiveRenderer',
    'analyze_template',
    'OptimizationStrategy',
    'TemplateDependencyGraph'
]