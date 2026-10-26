from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDeformToUVSurface(CustomGeometryGroup):
    _name = "A3D_Deform To UV Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Maps a mesh from the unit XY region onto a target surface through its UV coordinates.", "default_group_node_width": 240, "node_tool_idname": "geometry.a3d_deform_to_uv_surface", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Surface to deform")
        transfer_surface = tree.inputs.object("Transfer Surface", description="Surface to transfer to")
        transfer_map = tree.inputs.string("Transfer Map", "", description="Name of the UV transfer map to use")
        debug = tree.inputs.boolean("Debug", False, description="Show UV Space Geometry")
        height = tree.inputs.float("Height", 1.0, description="Height of instance outward from surface", min_value=-10_000.0, max_value=10_000.0)
        mesh_1 = tree.outputs.geometry("Mesh", description="Mesh deformed onto the target surface")

        bounding_box = g.BoundingBox(geometry=mesh)
        named_attribute = g.NamedAttribute.vector(transfer_map)
        object_info = g.ObjectInfo(object=transfer_surface)
        position = g.Position()
        sample_uv_surface = g.SampleUVSurface.vector(object_info.o.geometry, position, named_attribute.o.attribute, position)
        sample_uv_surface_1 = g.SampleUVSurface.vector(object_info.o.geometry, g.Normal(legacy_corner_normals=True).o.normal, named_attribute.o.attribute, position)
        map_range = position.o.position.z.map_range(bounding_box.o.min.z, bounding_box.o.max.z, to_max=height)
        set_position = g.SetPosition(geometry=g.SplitEdges(mesh=object_info.o.geometry), position=named_attribute.o.attribute)
        vector_math = sample_uv_surface.o.value + g.VectorMath.multiply(sample_uv_surface_1.o.value, map_range).o.vector
        set_position_1 = g.SetPosition(geometry=mesh, position=vector_math)
        (
            debug.switch.geometry(set_position_1, g.JoinGeometry(geometry=(set_position, set_position_1, mesh)))
            >> mesh_1
        )