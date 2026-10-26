from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DAxisAlignment(CustomGeometryGroup):
    _name = "A3D_Axis Alignment"
    _color_tag = "VECTOR"
    _tree_properties = {"description": "Tests whether a vector is aligned with each coordinate axis.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), description="Direction Vector", hide_value=True)
        epsilon = tree.inputs.float("Epsilon", 0.001, description="Comparison threshold", min_value=0.0, max_value=1.0, subtype="FACTOR")
        x = tree.outputs.boolean("X", description="Aligned to X Axis")
        y = tree.outputs.boolean("Y", description="Aligned to Y Axis")
        z = tree.outputs.boolean("Z", description="Aligned to Z Axis")

        vector_math = vector.normalize()
        g.Compare.float.equal(abs(vector_math.dot((1.0, 0.0, 0.0))), 1.0, epsilon) >> x
        g.Compare.float.equal(abs(vector_math.dot((0.0, 1.0, 0.0))), 1.0, epsilon) >> y
        g.Compare.float.equal(abs(vector_math.dot((0.0, 0.0, 1.0))), 1.0, epsilon) >> z