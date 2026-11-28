"""Small nodebpy adapters for grid nodes added after nodebpy 520.31.

Keep these local rather than modifying the bundled generated node library.
"""
import bpy
from nodebpy.builder import BaseNode


def require_blender_53():
    if bpy.app.version < (5, 3, 0):
        raise RuntimeError("This grid node requires Blender 5.3 or newer")


class RasterizePoints(BaseNode):
    _bl_idname = "GeometryNodeRasterizePoints"

    def __init__(self, points, transform, weight=1.0, velocity=None):
        require_blender_53()
        super().__init__()
        self.node.label = "Splat Weight and Momentum"
        self.node.rasterize_items.new("Weight").type = "SCALAR"
        args = {"Points": points, "Grid Transform Mode": "Matrix",
                "Matrix": transform, "Kernel Type": "Quadratic B-Spline",
                "Weight": weight}
        if velocity is not None:
            self.node.rasterize_items.new("Momentum").type = "VECTOR"
            args["Momentum"] = velocity * weight
        self._establish_links(**args)
