from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_direction_on_surface import A3DDirectionOnSurface


class A3DGrowOnSurface(CustomGeometryGroup):
    _name = "A3D_Grow on Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Grows a point path that follows a surface."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        points = tree.inputs.geometry("Points", description="Starting points of the paths")
        geometry = tree.inputs.geometry("Geometry", description="Surface to grow across")
        start_direction = tree.inputs.vector("Start Direction", (0.0, 0.0, 0.0), description="Initial direction of the particles", min_value=-10_000.0, max_value=10_000.0)
        rotation_angle = tree.inputs.float("Rotation Angle", 0.0, description="How much the particle can turn each step", subtype="ANGLE")
        step_size = tree.inputs.float("Step Size", 0.05, description="Distance particle travels in one frame")
        surface_offset = tree.inputs.float("Surface Offset", 0.0, description="Offset to keep particle from clipping through surface", min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry", description="Grown path geometry")

        _random_value = g.RandomValue.vector((-1.0, -1.0, -1.0), (1.0, 1.0, 1.0))
        sample_nearest_surface = g.SampleNearestSurface.vector(geometry, g.Normal().o.normal)
        simulation_zone = g.SimulationZone()
        geometry_2 = simulation_zone.items.geometry((points >> g.PointsToVertices() >> g.ExtrudeMesh()).o.mesh, "Geometry")
        top = simulation_zone.items.boolean(True, "Top")
        value = simulation_zone.items.vector(A3DDirectionOnSurface(Direction=start_direction, Normal=sample_nearest_surface.o.value), "Value")
        vector_rotate = g.VectorRotate(vector=A3DDirectionOnSurface(Direction=value.current, Normal=sample_nearest_surface.o.value), angle=rotation_angle)
        extrude_mesh = g.ExtrudeMesh.vertices(geometry_2.current, top.current, vector_rotate, step_size)
        (
            extrude_mesh
            >> g.SetPosition(position=g.GeometryProximity(geometry=geometry).o.position)
            >> geometry_2.next
        )
        extrude_mesh.o.top >> top.next
        vector_rotate >> value.next
        (
            geometry_2.result
            >> g.SetPosition(offset=g.SampleNearestSurface.vector(geometry, g.Normal().o.normal).o.value * surface_offset)
            >> geometry_1
        )