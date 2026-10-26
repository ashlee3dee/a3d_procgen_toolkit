from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DSeamDistance(CustomGeometryGroup):
    _name = "A3D_Seam Distance"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Computes each point's distance to the nearest UV seam.", "default_group_node_width": 240, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to measure the seam distance on")
        uvmap = tree.inputs.string("UVMap", "UVMap", description="Name of the UV map to read seams from")
        seam_attribute = tree.inputs.string("Seam Attribute", "uv_seam", description="Name of the attribute marking seam edges")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh after the seam distance calculation")
        distance = tree.outputs.float("Distance", description="Distance to the nearest UV seam", subtype="DISTANCE", default_attribute="seam_distance")

        with g.Frame("Fallback Mode"):
            capture = g.CaptureAttribute.point(geometry=g.SplitEdges(mesh=mesh))
            position = capture.items.vector("Position", g.Position())
            set_position = (
                capture.o.geometry
                >> g.SetPosition(position=g.NamedAttribute.vector(uvmap).o.attribute)
                >> g.MergeByDistance()
                >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                >> g.SetPosition(position=position.output)
            )
        with g.Frame("Fast Mode"):
            named_attribute = g.NamedAttribute.boolean(seam_attribute)
            switch = named_attribute.o.exists.switch.geometry(set_position, g.SeparateGeometry.edge(mesh, named_attribute.o.attribute).o.selection)
        (switch >> g.GeometryProximity(target_element="EDGES")).o.distance >> distance

        mesh >> mesh_1