from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DNormalizeField(CustomGeometryGroup):
    _name = "A3D_Normalize Field"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Remaps a float field to the zero-to-one range using its domain-wide bounds."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.float("Value", 0.0, description="The values the minimum and maximum will be calculated from")
        group_id = tree.inputs.integer("Group ID", 0, description="An index used to group values together for multiple separate operations", hide_value=True)
        normalized_value = tree.outputs.float("Normalized Value", description="Value remapped to the 0-1 range")

        field_min_max = g.FieldMinAndMax.point.float(value, group_id)
        value.map_range(field_min_max.o.min, field_min_max.o.max) >> normalized_value