from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDerivative(CustomGeometryGroup):
    _name = "A3D_Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Approximates a function's derivative and tangent line using finite differences.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        function_closure = tree.inputs.closure("Function Closure", description="Function to differentiate")
        x = tree.inputs.float("X", 0.0, description="Point to evaluate the slope at")
        delta = tree.inputs.float("Delta", 0.0001, description="Forward-difference step size; values below 1e-6 use 1e-6", min_value=0.0, max_value=1.0)
        slope = tree.outputs.float("Slope", description="Slope of the tangent line at X")
        y_intercept = tree.outputs.float("Y Intercept", description="Y intercept of the tangent line")
        value = tree.outputs.float("Value", description="Function value f(X), before taking the derivative")

        with g.Frame("1. Evaluate f(X) and f(X + h), with nonzero h"):
            h = delta.max(0.000001)
            evaluate_closure = g.EvaluateClosure(function_closure)
            evaluate_closure.inputs.float(x, "x")
            f_x = evaluate_closure.outputs.float("f(x)").output
            evaluate_closure_1 = g.EvaluateClosure(function_closure)
            evaluate_closure_1.inputs.float(h + x, "x")
            f_x_1 = evaluate_closure_1.outputs.float("f(x)").output
        with g.Frame("2. Tangent y = slope * x + intercept"):
            derivative = (f_x_1 - f_x) / h
            derivative >> slope
            f_x - derivative * x >> y_intercept
            f_x >> value
