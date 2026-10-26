from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DLaplacian(CustomGeometryGroup):
    _name = "A3D_Laplacian"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Returns the discrete smoothing residual Blur(Value, Iterations) minus Value for float, integer and vector fields.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.float("Value", 0.0, description="Float value to blur")
        integer = tree.inputs.integer("Integer", 0, description="Integer value to blur")
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), description="Vector value to blur")
        iterations = tree.inputs.integer("Iterations", 1, description="How many times to blur the values for all elements", min_value=0)
        value_1 = tree.outputs.float("Value", description="Blurred float minus original float; zero for a constant field or zero iterations")
        integer_1 = tree.outputs.integer("Integer", description="Blurred integer minus original integer, using integer blur rounding")
        vector_1 = tree.outputs.vector("Vector", description="Blurred vector minus original vector; zero for a constant field or zero iterations")

        with g.Frame("1. Scalar Laplacian residuals = blurred - original"):
            g.BlurAttribute.integer(integer, iterations).o.value - integer >> integer_1
            g.BlurAttribute.float(value, iterations).o.value - value >> value_1
        with g.Frame("2. Vector Laplacian residual = blurred - original"):
            g.BlurAttribute.vector(vector, iterations).o.value - vector >> vector_1
