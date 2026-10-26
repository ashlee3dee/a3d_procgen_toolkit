from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DUVUnwrap(CustomGeometryGroup):
    _name = "A3D_UV Unwrap"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Unwraps mesh faces into UV coordinates along seam edges.", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to unwrap")
        selection = tree.inputs.boolean("Selection", True, description="Faces to participate in the unwrap operation", hide_value=True)
        seam = tree.inputs.boolean("Seam", False, description="Edges to mark where the mesh is \"cut\" for the purposes of unwrapping", hide_value=True)
        margin = tree.inputs.float("Margin", 0.001, description="Space between islands", min_value=0.0, max_value=1.0)
        fill_holes = tree.inputs.boolean("Fill Holes", True, description="Virtually fill holes in mesh before unwrapping, to better avoid overlaps and preserve symmetry")
        method = tree.inputs.menu("Method", description="Unwrapping algorithm", optional_label=True)
        iterations = tree.inputs.integer("Iterations", 10, description="Number of iterations to run the SLIM solver for", min_value=1)
        no_flip = tree.inputs.boolean("No Flip", False, description="Prevents flipping UVs")
        geometry_1 = tree.outputs.geometry("Geometry", description="Geometry with the unwrapped UVs")
        uv = tree.outputs.vector("UV", description="UV coordinates between 0 and 1 for each face corner in the selected faces")

        uv_unwrap = g.UVUnwrap(selection=selection, seam=seam, margin=margin, fill_holes=fill_holes, method=method, iterations=iterations, no_flip=no_flip)

        geometry >> geometry_1
        uv_unwrap >> uv

        method.default_value = "Angle Based"