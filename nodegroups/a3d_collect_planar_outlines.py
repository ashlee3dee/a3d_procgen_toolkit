from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DCollectPlanarOutlines(CustomGeometryGroup):
    _name = "A3D_Collect Planar Outlines"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Collects curves and open mesh edges into XY outlines, with optional curve evaluation and polygon conversion.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Curves, meshes and instances. Mesh edges with fewer than two faces are included; isolated points are ignored")
        evaluate = tree.inputs.boolean("Evaluate Curves", False, description="Resample smooth curves to evaluated points before flattening", structure_type="SINGLE", force_non_field=True)
        polygonize = tree.inputs.boolean("Polygonize Curves", False, description="Convert curves through an edge mesh to poly splines, matching planar boolean preparation. Evaluates smooth curves and may change attributes", structure_type="SINGLE", force_non_field=True)
        curves = tree.outputs.geometry("Curves", description="Collected curves at Z = 0. Open inputs remain open; no closing, welding, winding correction or hole classification is performed")
        edges = tree.outputs.geometry("Edges", description="The collected outlines converted to an edge mesh at Z = 0")

        with g.Frame("1. Realize instances and collect open mesh edges"):
            components = geometry >> g.RealizeInstances() >> g.SeparateComponents()
            mesh_curves = g.MeshToCurve(mesh=components.o.mesh, selection=g.EdgeNeighbors().o.face_count < 2)
        with g.Frame("2. Preserve curves or convert them to polygon splines"):
            poly_curves = g.MeshToCurve(mesh=g.CurveToMesh(curve=components.o.curve))
            selected_curves = polygonize.switch.geometry(components.o.curve, poly_curves)
            joined = g.JoinGeometry(geometry=(selected_curves, mesh_curves))
            sampled = evaluate.switch.geometry(joined, g.ResampleCurve(curve=joined, mode="Evaluated"))
        with g.Frame("3. Flatten to XY and expose both representations"):
            position = g.Position().o.position
            planar = g.SetPosition(geometry=sampled, position=g.CombineXYZ(x=position.x, y=position.y))
            planar >> curves
            g.CurveToMesh(curve=planar) >> edges
