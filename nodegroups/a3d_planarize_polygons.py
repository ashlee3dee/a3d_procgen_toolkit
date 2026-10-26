from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DPlanarizePolygons(CustomGeometryGroup):
    _name = "A3D_Planarize Polygons"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Flattens horizontal polygon outlines and records one elevation reference point per curve. Restore height by source index, never by spatial proximity.", "default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Horizontal curves or mesh boundaries, optionally instanced. Each outline must have constant Z. Curves precede mesh outlines; holes remain separate outlines")
        curves = tree.outputs.geometry("Curves", description="Outlines flattened to Z = 0, in the same order as Height Reference points. Mesh edges with fewer than two faces are collected")
        reference = tree.outputs.geometry("Height Reference", description="One point per collected curve in curve order. Position Z is the original first control point height; XY is zero. Sample by source curve index, not nearest position. Empty input produces no points")

        with g.Frame("1. Collect curves and mesh boundary outlines"):
            components = geometry >> g.RealizeInstances() >> g.SeparateComponents()
            boundaries = g.MeshToCurve(mesh=components.o.mesh, selection=g.EdgeNeighbors().o.face_count < 2)
            outlines = g.JoinGeometry(geometry=(components.o.curve, boundaries))
        with g.Frame("2. Record one height per source curve index"):
            first = g.PointsOfCurve(curve_index=g.Index(), sort_index=0).o.point_index
            first.node.label = "First Point of Source Curve"
            first_height = g.Position().o.position.z.point.at(first)
            # Resolve curve topology on the source spline domain, not on
            # the reference point cloud where Points of Curve is undefined.
            height = g.SampleIndex.spline.float(outlines, first_height, g.Index()).o.value
            height.node.label = "Original Polygon Height"
            count = g.DomainSize(geometry=outlines, component="CURVE").o.spline_count
            g.Points(count=count, position=g.CombineXYZ(z=height)) >> reference
        with g.Frame("3. Flatten without merging overlapping polygons"):
            position = g.Position().o.position
            g.SetPosition(geometry=outlines, position=g.CombineXYZ(x=position.x, y=position.y)) >> curves
