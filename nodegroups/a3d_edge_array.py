from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_edge_info import A3DEdgeInfo
from .a3d_inset_faces import A3DInsetFaces


class A3DEdgeArray(CustomGeometryGroup):
    _name = "A3D_Edge Array"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Distributes repeated geometry along mesh edges.", "default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Geometry whose elements are iterated over")
        selection = tree.inputs.boolean("Selection", True, description="Selection on the iteration domain", hide_value=True)
        inset = tree.inputs.float("Inset", 0.9, description="Inset applied to the generated geometry", min_value=0.0)
        _radius = tree.inputs.float("Radius", 0.1, description="The radius of the cylinder", min_value=0.0, subtype="DISTANCE")
        _depth = tree.inputs.float("Depth", 0.1, description="The height of the cylinder", min_value=0.0, subtype="DISTANCE")
        _vertices = tree.inputs.integer("Vertices", 6, description="The number of vertices on the top and bottom circles", min_value=3, max_value=512)
        length = tree.inputs.float("Length", 0.2, description="Length of each array element along the edge", min_value=0.01, subtype="DISTANCE")
        probability = tree.inputs.float("Probability", 1.0, description="Chance that each element is generated", min_value=0.0, max_value=1.0, subtype="FACTOR")
        seed = tree.inputs.integer("Seed", 0, description="Random seed for the selection")
        instance = tree.inputs.geometry("Instance", description="Geometry that is instanced on the points")
        pick_instance = tree.inputs.boolean("Pick Instance", False, description="Choose instances from the \"Instance\" input at each point instead of instancing the entire geometry")
        scale = tree.inputs.vector("Scale", (1.0, 1.0, 1.0), description="Scale of the instances", subtype="XYZ")
        align = tree.inputs.boolean("Align", False, description="Align instances to the edge direction")
        rotation = tree.inputs.rotation("Rotation", (0.0, 0.0, 0.0), description="Rotation applied to each instance")
        mesh_1 = tree.outputs.geometry("Mesh", description="Result of joining generated geometries from each iteration")

        for_each = g.ForEachGeometryElementZone(geometry=mesh, selection=selection, domain="FACE")
        a3d_inset_faces = A3DInsetFaces(Mesh=for_each.input.o.element, Individual=True, Thickness=inset)
        capture = g.CaptureAttribute.edge(geometry=(a3d_inset_faces >> g.SeparateGeometry.face(selection=a3d_inset_faces.o.inner)).o.selection)
        normal = capture.items.vector(g.Normal().o.normal, "Normal")
        direction = capture.items.vector(A3DEdgeInfo().o.direction, "Direction")
        align_rotation_to_vector = g.AlignRotationToVector(rotation=g.AlignRotationToVector(vector=normal.output), vector=direction.output, axis="X", pivot_axis="Z")
        for_each_1 = g.ForEachGeometryElementZone(geometry=capture.o.geometry >> g.DeleteGeometry.only_faces(domain="FACE"), domain="EDGE")
        resample_curve = g.ResampleCurve(curve=g.MeshToCurve(mesh=for_each_1.input.o.element), length=length, mode="Length", keep_last_segment=True)
        resample_curve_item = for_each_1.generated_items.geometry(resample_curve, "Curve")
        rotate_rotation = align.switch.rotation((0.0, 0.0, 0.0), align_rotation_to_vector).rotate(rotation, rotation_space="LOCAL")
        instance_on_points = (
            g.CurveToPoints.evaluated(resample_curve_item.output)
            >> g.MergeByDistance()
            >> g.InstanceOnPoints(selection=g.RandomValue.boolean(probability, g.Index(), for_each.index + seed), instance=instance, pick_instance=pick_instance, instance_index=g.RandomValue.integer(max=2147483647, seed=seed), rotation=rotate_rotation, scale=scale)
        )
        geometry_item = for_each.generated_items.geometry(instance_on_points, "Geometry")

        geometry_item.output >> mesh_1