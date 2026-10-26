from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDistanceToBoundary(CustomGeometryGroup):
    _name = "A3D_Distance to Boundary"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Counts the shortest edge path from each vertex to the mesh boundary.", "default_group_node_width": 260, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to measure boundary distance on")
        distance = tree.outputs.float("Distance", description="Number of topology steps to the nearest edge")

        separate_geometry = (
            geometry
            >> g.SetID(id=g.Index())
            >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
        )
        sample_index = g.SampleIndex.point.integer(separate_geometry.o.selection, g.ID(), g.SampleNearest.point(separate_geometry.o.selection))
        shortest_edge_paths = g.ShortestEdgePaths(end_vertex=g.Compare.integer.equal(sample_index, g.Index()))

        shortest_edge_paths.o.total_cost >> distance