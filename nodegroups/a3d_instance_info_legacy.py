from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DInstanceInfoLegacy(CustomGeometryGroup):
    _name = "A3D_Instance Info (Legacy)"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Computes instance bounds and origins from explicitly supplied instances.", "default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        instances = tree.inputs.geometry("Instances", description="Instances to read the bounds from")
        min = tree.outputs.vector("Min", description="Minimum corner of the instance bounds")
        max = tree.outputs.vector("Max", description="Maximum corner of the instance bounds")
        origin = tree.outputs.vector("Origin", description="Origin of the instance")

        evaluate_on_domain = g.Index().o.index.instance.evaluate()
        position = g.Position()
        realize_instances = (
            instances
            >> g.BoundingBox()
            >> g.RealizeInstances(realize_to_point_domain=True)
        )
        sample_index = g.SampleIndex.point.vector(realize_instances, position, evaluate_on_domain * 8)
        sample_index_1 = g.SampleIndex.point.vector(realize_instances, position, evaluate_on_domain.mul_add(8, 7))
        (sample_index.o.value + sample_index_1) * 0.5 >> origin

        sample_index >> min
        sample_index_1 >> max