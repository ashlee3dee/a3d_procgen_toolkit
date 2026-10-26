from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMirror(CustomGeometryGroup):
    _name = "A3D_Mirror"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Mirrors a mesh across coordinate planes relative to an origin or object.", "default_group_node_width": 160, "node_tool_idname": "geometry.a3d_mirror", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to mirror")
        with tree.inputs.panel("Mirror Axis"):
            x = tree.inputs.boolean("X", True, description="Mirror across the X axis")
            y = tree.inputs.boolean("Y", True, description="Mirror across the Y axis")
            z = tree.inputs.boolean("Z", True, description="Mirror across the Z axis")
        with tree.inputs.panel("Use Object"):
            use_object = tree.inputs.boolean("Use Object", False, description="Mirror about an object instead of the origin", is_panel_toggle=True)
            mirror_object = tree.inputs.object("Mirror Object", description="Object to mirror about")
        mesh_1 = tree.outputs.geometry("Mesh", description="Mirrored mesh")

        with g.Frame():
            switch = use_object.switch.matrix(g.ObjectInfo(object=g.SelfObject()).o.transform, g.ObjectInfo(object=mirror_object, transform_space="RELATIVE").o.transform.invert())
            transform_geometry = g.TransformGeometry(geometry=mesh, transform=switch, mode="Matrix")
        with g.Frame():
            switch_1 = use_object.switch.matrix(g.ObjectInfo(object=g.SelfObject()).o.transform.invert(), g.ObjectInfo(object=mirror_object, transform_space="RELATIVE").o.transform)
        with g.Frame():
            flip_faces = g.FlipFaces(mesh=g.TransformGeometry(geometry=transform_geometry, scale=(-1.0, 1.0, 1.0)))
            switch_2 = x.switch.geometry(true=flip_faces)
        join_geometry = g.JoinGeometry(geometry=(transform_geometry, switch_2))
        with g.Frame():
            switch_3 = y.switch.geometry(true=g.FlipFaces(mesh=g.TransformGeometry(geometry=join_geometry, scale=(1.0, -1.0, 1.0))))
        join_geometry_1 = g.JoinGeometry(geometry=(join_geometry, switch_3))
        with g.Frame():
            switch_4 = z.switch.geometry(true=g.FlipFaces(mesh=g.TransformGeometry(geometry=join_geometry_1, scale=(1.0, 1.0, -1.0))))
        (
            g.JoinGeometry(geometry=(join_geometry_1, switch_4))
            >> g.TransformGeometry(transform=switch_1, mode="Matrix")
            >> mesh_1
        )