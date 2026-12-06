from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_line_line_intersection import A3DLineLineIntersection


class A3D2DLineCut(CustomGeometryGroup):
    _name = "A3D_2D Line Cut"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Cuts a planar mesh along the edges of a tool mesh.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        body_mesh = tree.inputs.geometry("Body Mesh", description="Geometry to split")
        tool_mesh = tree.inputs.geometry("Tool Mesh", description="Geometry that will perform the cut")
        selection = tree.inputs.boolean("Selection", True, description="Which edges in body geometry to cut", hide_value=True)
        cut_body = tree.inputs.boolean("Cut Body", False, description="Insert new edge (cut)")
        tool_index = tree.inputs.integer("Tool Index", 0, description="Index of edge in tool body to be used")
        mesh = tree.outputs.geometry("Mesh", description="Body mesh with the cut applied")
        intersected = tree.outputs.boolean("Intersected", description="True where the tool edge intersects the body")
        position = tree.outputs.vector("Position", description="Position of the intersection")

        with g.Frame():
            edge_vertices = g.EdgeVertices()
        with g.Frame():
            edge_vertices_1 = g.EdgeVertices()
        for_each = g.ForEachGeometryElementZone(geometry=body_mesh, selection=selection, domain="EDGE")
        intersects = for_each.main_items.boolean(name="Intersects")
        intersection_position = for_each.main_items.vector(name="Intersection Position")
        a3d_line_line_intersection = A3DLineLineIntersection(**{"Edge A Position 1": g.SampleIndex.edge.vector(tool_mesh, edge_vertices_1.o.position_1, tool_index), "Edge A Position 2": g.SampleIndex.edge.vector(tool_mesh, edge_vertices_1.o.position_2, tool_index), "Edge B Position 1": g.SampleIndex.edge.vector(body_mesh, edge_vertices.o.position_1, for_each.index), "Edge B Position 2": g.SampleIndex.edge.vector(body_mesh, edge_vertices.o.position_2, for_each.index)})
        set_position = g.SetPosition(geometry=g.SubdivideMesh(mesh=for_each.input.o.element), selection=g.Compare.integer.equal(g.Index(), 2), position=a3d_line_line_intersection.o.intersection_position)
        switch = a3d_line_line_intersection.o.intersects.switch.geometry(for_each.input.o.element, set_position)
        a3d_line_line_intersection >> intersects.input
        a3d_line_line_intersection.o.intersection_position >> intersection_position.input
        generated_mesh = for_each.generated_items.geometry(switch, "Mesh")
        intersects_1 = for_each.generated_items.boolean(name="Intersects")
        intersection_position_1 = for_each.generated_items.vector(name="Intersection Position")
        a3d_line_line_intersection >> intersects_1.input
        a3d_line_line_intersection.o.intersection_position >> intersection_position_1.input
        (
            cut_body.switch.geometry(for_each.output, g.MergeByDistance(geometry=generated_mesh.output))
            >> mesh
        )
        cut_body.switch.boolean(intersects.output, intersects_1.output) >> intersected
        (
            cut_body.switch.vector(intersection_position.output, intersection_position_1.output)
            >> position
        )