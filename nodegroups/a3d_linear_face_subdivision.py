from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DLinearFaceSubdivision(CustomGeometryGroup):
    _name = "A3D_Linear Face Subdivision"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Splits faces into quads with linear Catmull-Clark interpolation, without smoothing the surface.", "default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to subdivide; each triangle becomes three quads and each quad becomes four per level")
        level = tree.inputs.integer("Level", 1, min_value=0, max_value=6, description="Subdivision levels; zero keeps the input mesh", structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Mesh", description="Subdivided mesh with linearly interpolated positions; face-varying attribute handling follows Subdivision Surface")
        with g.Frame("1. Capture unsmoothed point positions"):
            capture = g.CaptureAttribute.point(geometry=mesh)
            rest = capture.items.vector(g.Position(), "Linear Position")
        with g.Frame("2. Subdivide topology and restore interpolated positions"):
            capture.o.geometry >> g.SubdivisionSurface(level=level) >> g.SetPosition(position=rest.output) >> output
