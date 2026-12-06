from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_derivative import A3DDerivative


class A3DUnivariateNewtonSolver(CustomGeometryGroup):
    _name = "A3D_Univariate Newton Solver"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Approximates a root of a single-variable function using Newton's method.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        function_closure = tree.inputs.closure("Function Closure", description="Function to find the root of")
        iterations = tree.inputs.integer("Iterations", 32, description="Number of Newton iterations", min_value=0)
        initial_guess = tree.inputs.float("Initial Guess", 0.0, description="Starting value for the search")
        epsilon = tree.inputs.float("Epsilon", 0.001, description="Maximum absolute function value for convergence", min_value=0.0, max_value=10_000.0)
        step_size = tree.inputs.float("Step Size", 0.001, description="Forward-difference step for the derivative; minimum effective value is 1e-6", min_value=0.0, max_value=1.0)
        root = tree.outputs.float("Root", description="Root found by the solver")
        converged = tree.outputs.boolean("Converged", description="True if the solver converged")

        with g.Frame("1. Newton iterations: X -= f(X) / derivative"):
            repeat_zone = g.RepeatZone(iterations)
            x = repeat_zone.items.float(initial_guess, "x")
            derivative = A3DDerivative(**{"Function Closure": function_closure}, X=x.current, Delta=step_size)
            needs_step = abs(derivative.o.value) > epsilon.max(0.0)
            usable_slope = abs(derivative.o.slope) > 0.000000000001
            divisor = usable_slope.switch.float(1.0, derivative.o.slope)
            update = x.current - derivative.o.value / divisor
            (needs_step & usable_slope).switch.float(x.current, update) >> x.next
        with g.Frame("2. Check convergence at the returned root"):
            final = A3DDerivative(**{"Function Closure": function_closure}, X=x.result, Delta=step_size)
            (abs(final.o.value) <= epsilon.max(0.0)) >> converged
            x.result >> root
