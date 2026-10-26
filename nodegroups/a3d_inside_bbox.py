from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DInsideBBox(CustomGeometryGroup):
    _name = "A3D_Inside BBox"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Tests whether a position lies inside a geometry bounding box.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry whose bounding box is tested")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), description="Position to test", min_value=-10_000.0, max_value=10_000.0, default_input="POSITION")
        inside = tree.outputs.boolean("Inside", description="True if the position is inside the bounding box")

        bounding_box = g.BoundingBox(geometry=geometry, use_radius=False)
        boolean_math = (position.x >= bounding_box.o.min.x) & (position.y >= bounding_box.o.min.y) & ((position.x <= bounding_box.o.max.x) & (position.y <= bounding_box.o.max.y))
        (
            (boolean_math & ((position.z >= bounding_box.o.min.z) & (position.z <= bounding_box.o.max.z)))
            >> inside
        )