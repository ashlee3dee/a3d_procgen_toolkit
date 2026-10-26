from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DDebugVectors(CustomGeometryGroup):
    _name = "A3D_Debug Vectors"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Visualizes vector fields as arrows."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Points to draw the vectors at")
        vertices = tree.inputs.integer("Vertices", 6, description="The number of vertices on the top and bottom circles", min_value=3, max_value=512)
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), description="Vector to visualize", min_value=-10_000.0, max_value=10_000.0, subtype="XYZ")
        length = tree.inputs.float("Length", 0.0, description="Length of the arrows", structure_type="FIELD", subtype="DISTANCE")
        radius = tree.inputs.float("Radius", 0.05, description="Radius of the arrows", min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry", description="Generated debug arrow geometry")

        duplicate_elements = g.DuplicateElements.point(geometry, amount=2)
        with g.Frame():
            transform_geometry = g.TransformGeometry(geometry=g.Cylinder(vertices=vertices, radius=radius * 0.5, depth=1.0), translation=(0.0, 0.0, 0.5))
        with g.Frame():
            cone = g.Cone(vertices=vertices, radius_bottom=radius, depth=radius * 2.0)
        math_1 = length - radius * 2.1
        vector_math = vector.normalize()
        align_rotation_to_vector = g.AlignRotationToVector(vector=vector_math)
        instance_on_points = g.InstanceOnPoints(points=duplicate_elements, selection=~duplicate_elements.o.duplicate_index, instance=transform_geometry, rotation=align_rotation_to_vector, scale=g.CombineXYZ(z=math_1, x=1.0, y=1.0))
        set_position = g.SetPosition(geometry=duplicate_elements, selection=duplicate_elements.o.duplicate_index, offset=vector_math * math_1)
        instance_on_points_1 = g.InstanceOnPoints(points=set_position, selection=duplicate_elements.o.duplicate_index, instance=cone, rotation=align_rotation_to_vector)
        join_geometry = g.JoinGeometry(geometry=(instance_on_points, instance_on_points_1))

        join_geometry >> geometry_1