from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMeshBoundary(CustomGeometryGroup):
    _name = "A3D_Mesh Boundary"
    _color_tag = "INPUT"
    _tree_properties = {"description": "Selects mesh edges that belong to exactly one face.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        is_edge_boundary = tree.outputs.boolean("Is Edge Boundary", description="Selection of edges that are part of the boundary of a mesh surface")

        (
            g.Compare.integer.equal(g.EdgeNeighbors(), 1).o.result.edge.evaluate()
            >> is_edge_boundary
        )