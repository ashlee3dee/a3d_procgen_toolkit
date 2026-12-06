from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_quad_corners import A3DQuadCorners


class A3DInstanceMatrix(CustomGeometryGroup):
    _name = "A3D_Instance Matrix"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Fits instances to quad faces using their corner directions and surface normals.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh the instances are placed on")
        instance = tree.inputs.geometry("Instance", description="Geometry to instance")
        depth = tree.inputs.float("Depth", 1.0, description="Depth of the instances", min_value=-10_000.0, max_value=10_000.0)
        selection = tree.inputs.boolean("Selection", True, description="Elements to place instances on", hide_value=True)
        instance_index = tree.inputs.integer("Instance Index", 0, description="Index of the instance used for each point. This is only used when Pick Instances is on. By default the point index is used", hide_value=True, default_input="ID_OR_INDEX")
        pick_instance = tree.inputs.boolean("Pick Instance", False, description="Choose instances from the \"Instance\" input at each point instead of instancing the entire geometry")
        instances = tree.outputs.geometry("Instances", description="Generated instances")

        with g.Frame():
            a3d_quad_corners = A3DQuadCorners(Offset=2)
            vector = a3d_quad_corners.o.corner_a - a3d_quad_corners.o.corner_b
            vector_1 = a3d_quad_corners.o.corner_d - a3d_quad_corners.o.corner_a
            vector_2 = g.Normal().o.normal * depth
        combine_matrix = g.CombineMatrix(column_1_row_1=vector.x, column_1_row_2=vector.y, column_1_row_3=vector.z, column_2_row_1=vector_1.x, column_2_row_2=vector_1.y, column_2_row_3=vector_1.z, column_3_row_1=vector_2.x, column_3_row_2=vector_2.y, column_3_row_3=vector_2.z, column_4_row_1=a3d_quad_corners.o.corner_b.x, column_4_row_2=a3d_quad_corners.o.corner_b.y, column_4_row_3=a3d_quad_corners.o.corner_b.z)
        capture = g.CaptureAttribute.face(geometry=mesh)
        matrix = capture.items.matrix(combine_matrix, "Matrix")
        capture.items.float(g.RandomValue.float(), "Value")
        (
            capture.o.geometry
            >> g.MeshToPoints.faces(radius=0.1)
            >> g.InstanceOnPoints(selection=selection, instance=instance, pick_instance=pick_instance, instance_index=instance_index)
            >> g.SetInstanceTransform(transform=matrix.output)
            >> instances
        )