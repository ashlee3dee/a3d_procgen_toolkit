from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMakeCurveAcyclic(CustomGeometryGroup):
    _name = "A3D_Make Curve Acyclic"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Opens a closed curve while preserving its shape.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        curve = tree.inputs.geometry("Curve", description="Curve to open")
        curve_1 = tree.outputs.geometry("Curve", description="Curve with cyclic splines made acyclic")

        for_each = g.ForEachGeometryElementZone(geometry=curve, domain="CURVE")
        accumulate_field = g.IntegerMath.multiply(g.Index(), g.EndpointSelection(end_size=0)).o.value.point.leading(g.Index().o.index.spline.evaluate().edge.evaluate())
        capture = g.CaptureAttribute.point(geometry=g.SetSplineCyclic(curve=for_each.input.o.element))
        selection = capture.items.boolean(g.EndpointSelection(start_size=0), "Selection")
        value = capture.items.vector(g.Position().o.position.point.at(accumulate_field), "Value")
        extrude_mesh = (
            capture.o.geometry
            >> g.CurveToMesh()
            >> g.ExtrudeMesh.vertices(selection=selection.output, offset_scale=0.0)
        )
        mesh_to_curve = (
            extrude_mesh
            >> g.SetPosition(selection=extrude_mesh.o.top, position=value.output)
            >> g.MeshToCurve()
        )
        opened_curve = for_each.generated_items.geometry(mesh_to_curve, "Curve")

        opened_curve.output >> curve_1