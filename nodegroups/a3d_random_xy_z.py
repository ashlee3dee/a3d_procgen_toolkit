from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DRandomXYZ(CustomGeometryGroup):
    _name = "A3D_Random XY+Z"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Generates a random vector with separate planar and vertical ranges."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        xy_min = tree.inputs.float("XY Min", 0.0, description="Minimum of the X and Y components")
        xy_max = tree.inputs.float("XY Max", 1.0, description="Maximum of the X and Y components")
        z_min = tree.inputs.float("Z Min", 0.0, description="Minimum of the Z component")
        z_max = tree.inputs.float("Z Max", 1.0, description="Maximum of the Z component")
        id = tree.inputs.integer("ID", 0, description="ID used to vary the random value per element", default_input="ID_OR_INDEX")
        seed = tree.inputs.integer("Seed", 0, description="Random seed")
        vector = tree.outputs.vector("Vector", description="Random vector")

        random_value = g.RandomValue.float(xy_min, xy_max, id, seed)
        combine_xyz = g.CombineXYZ(x=random_value, y=random_value, z=g.RandomValue.float(z_min, z_max, id, seed.mul_add(2, 1)))

        combine_xyz >> vector