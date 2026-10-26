from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DInstanceInfo(CustomGeometryGroup):
    _name = "A3D_Instance Info"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Computes the bounds and origin of the current instance.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        min = tree.outputs.vector("Min", description="Minimum corner of the instance bounds")
        max = tree.outputs.vector("Max", description="Maximum corner of the instance bounds")
        origin = tree.outputs.vector("Origin", description="Origin of the instance")

        instance_bounds = g.InstanceBounds()
        (instance_bounds.o.min + instance_bounds.o.max) * 0.5 >> origin

        instance_bounds >> min
        instance_bounds.o.max >> max