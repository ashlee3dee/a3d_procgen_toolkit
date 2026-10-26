from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DScatterPoints(CustomGeometryGroup):
    _name = "A3D_Scatter Points"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Distributes points across a mesh surface, with rest-position sampling to stabilize placement on deformed meshes.", "default_group_node_width": 200, "node_tool_idname": "geometry.a3d_scatter_points", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to scatter points on")
        mode = tree.inputs.menu("Mode", description="Change distribution mode", optional_label=True)
        selection = tree.inputs.boolean("Selection", True, description="Faces to scatter points on", hide_value=True)
        distance_min = tree.inputs.float("Distance Min", 0.1, description="Minimum spacing between points", min_value=0.0, subtype="DISTANCE")
        density = tree.inputs.float("Density", 10.0, description="Number of points per unit area", min_value=0.0)
        density_factor = tree.inputs.float("Density Factor", 1.0, description="Factor to scale the density by", min_value=0.0, max_value=1.0, subtype="FACTOR")
        seed = tree.inputs.integer("Seed", 0, description="Random seed")
        radius = tree.inputs.float("Radius", 0.05, description="Radius stored on each point", min_value=0.0, subtype="DISTANCE")
        use_rest_position = tree.inputs.boolean("Use Rest Position", False, description="Requires enabling 'Rest Position' in the Shape Keys panel")
        points = tree.outputs.geometry("Points", description="Scattered points")
        normal = tree.outputs.vector("Normal", description="Surface normal at each point")
        rotation = tree.outputs.rotation("Rotation", description="Rotation aligned to the surface at each point")

        with g.Frame():
            menu_switch = g.MenuSwitch.integer(mode, {"Random": 0, "Poisson Disk": 1})
            capture = g.CaptureAttribute.point(geometry=mesh)
            value = capture.items.vector("Value", g.Position())
            set_position = g.SetPosition(geometry=capture.o.geometry, position=g.NamedAttribute.vector("rest_position").o.attribute)
            switch = use_rest_position.switch.geometry(capture.o.geometry, set_position)
            distribute_points_on_faces = g.DistributePointsOnFaces(mesh=switch, selection=selection, distance_min=distance_min, density_max=density, density_factor=density_factor, seed=seed, distribute_method="POISSON")
            distribute_points_on_faces_1 = g.DistributePointsOnFaces(mesh=switch, selection=selection, density=density, seed=seed)
            (
                g.IndexSwitch.vector(menu_switch.o.output, (distribute_points_on_faces_1.o.normal, distribute_points_on_faces.o.normal))
                >> normal
            )
            (
                g.IndexSwitch.rotation(menu_switch.o.output, (distribute_points_on_faces_1.o.rotation, distribute_points_on_faces.o.rotation))
                >> rotation
            )
            index_switch = g.IndexSwitch.geometry(menu_switch.o.output, (distribute_points_on_faces_1, distribute_points_on_faces))
            set_position_1 = g.SetPosition(geometry=index_switch, position=g.SampleNearestSurface.vector(switch, value.output).o.value)
            (
                use_rest_position.switch.geometry(index_switch, set_position_1)
                >> g.SetPointRadius(radius=radius)
                >> points
            )
        with g.Frame():
            boolean_math = ~g.SampleIndex.point.boolean(mesh, g.NamedAttribute.float("rest_position").o.exists).o.value
            _warning = g.Warning(show=boolean_math, message="Attribute 'rest_position' does not exist")

        mode.default_value = "Random"