from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_2d_line_cut import A3D2DLineCut


class A3D2DShapeCut(CustomGeometryGroup):
    _name = "A3D_2D Shape Cut"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Cuts a planar mesh along the shape of a tool mesh.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        cut_body = tree.inputs.boolean("Cut Body", True, description="Insert vertex (cut) geometry")
        body_mesh = tree.inputs.geometry("Body Mesh", description="Geometry to be cut")
        body_selection = tree.inputs.boolean("Body Selection", True, description="Limit affected edges", hide_value=True)
        tool_mesh = tree.inputs.geometry("Tool Mesh", description="Cutting geometry")
        mesh = tree.outputs.geometry("Mesh", description="Body mesh with the cut applied")
        intersected = tree.outputs.boolean("Intersected", description="True where the tool mesh intersects the body")
        intersection_position = tree.outputs.vector("Intersection Position", description="Position of the intersection")

        named_attribute = g.NamedAttribute.boolean("line_cut_intersected")
        named_attribute_1 = g.NamedAttribute.vector("line_cut_position")
        repeat_zone = g.RepeatZone(g.DomainSize(geometry=tool_mesh).o.edge_count)
        geometry = repeat_zone.items.geometry("Geometry", body_mesh)
        a3d_2d_line_cut = A3D2DLineCut(**{"Body Mesh": geometry.current, "Tool Mesh": tool_mesh}, Selection=body_selection, **{"Cut Body": cut_body, "Tool Index": repeat_zone.iteration})
        store_named_attribute = (
            a3d_2d_line_cut
            >> g.StoreNamedAttribute.point.boolean(selection=a3d_2d_line_cut.o.intersected, name="line_cut_intersected", value=True)
            >> g.StoreNamedAttribute.point.vector(selection=a3d_2d_line_cut.o.intersected, name="line_cut_position", value=a3d_2d_line_cut.o.position)
        )
        store_named_attribute >> geometry.next

        geometry.result >> mesh
        named_attribute >> intersected
        named_attribute_1 >> intersection_position