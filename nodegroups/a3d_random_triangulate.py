from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DRandomTriangulate(CustomGeometryGroup):
    _name = "A3D_Random Triangulate"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Triangulates a randomly selected subset of mesh faces.", "default_group_node_width": 200, "node_tool_idname": "geometry.a3d_triangulate", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to triangulate")
        probability = tree.inputs.float("Probability", 0.5, description="Chance that each face is triangulated", min_value=0.0, max_value=1.0, subtype="FACTOR")
        seed = tree.inputs.integer("Seed", 0, description="Random seed", min_value=-10000, max_value=10000)
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh with some faces triangulated")

        (
            mesh
            >> g.Triangulate(selection=g.RandomValue.boolean(probability, seed=seed), quad_method="Fixed")
            >> g.Triangulate(quad_method="Fixed Alternate")
            >> mesh_1
        )