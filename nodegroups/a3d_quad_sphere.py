from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DQuadSphere(CustomGeometryGroup):
    _name = "A3D_Quad Sphere"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Generates a sphere mesh with quad topology.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        radius = tree.inputs.float("Radius", 1.0, description="Radius of the sphere", min_value=0.0, max_value=10_000.0)
        subdivisions = tree.inputs.integer("Subdivisions", 5, description="Number of subdivisions per cube face", min_value=0)
        mesh = tree.outputs.geometry("Mesh", description="Generated sphere mesh")
        uv_map = tree.outputs.vector("UV Map", description="UV coordinates of the sphere")

        cube = g.Cube()
        repeat_zone = g.RepeatZone(subdivisions)
        geometry = repeat_zone.items.geometry(cube.o.mesh, "Geometry")
        set_position = g.SetPosition(geometry=g.SubdivideMesh(mesh=geometry.current), position=g.Position().o.position.normalize() * radius)
        set_position >> geometry.next

        geometry.result >> mesh
        cube.o.uv_map >> uv_map