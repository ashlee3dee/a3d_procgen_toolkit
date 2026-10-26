from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_split_to_instances_edge import A3DSplitToInstancesEdge
from .a3d_split_to_instances_face import A3DSplitToInstancesFace
from .a3d_split_to_instances_instance import A3DSplitToInstancesInstance
from .a3d_split_to_instances_point import A3DSplitToInstancesPoint
from .a3d_split_to_instances_spline import A3DSplitToInstancesSpline


class A3DSplitToInstances(CustomGeometryGroup):
    _name = "A3D_Split to Instances"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Separates geometry groups into instances with independent pivots."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        pivot_point = tree.inputs.menu("Pivot Point", description="Pivot point of each instance", optional_label=True)
        domain = tree.inputs.menu("Domain", description="Domain to split", optional_label=True)
        geometry = tree.inputs.geometry("Geometry", description="Geometry to split into instances")
        selection = tree.inputs.boolean("Selection", True, description="Elements to include", hide_value=True)
        group_id = tree.inputs.integer("Group ID", 0, description="Elements with the same ID go into the same instance", hide_value=True, default_input="ID_OR_INDEX")
        instances = tree.outputs.geometry("Instances", description="Generated instances")
        group_id_1 = tree.outputs.integer("Group ID", description="Group ID of each instance")

        menu_switch = g.MenuSwitch.integer(domain, {"Point": 0, "Edge": 1, "Face": 2, "Spline": 3, "Instance": 4})
        menu_switch_1 = g.MenuSwitch.integer(pivot_point, {"Average Position": 0, "Bounding Box Center": 1, "Object Origin": 2})
        a3d_split_to_instances_edge = A3DSplitToInstancesEdge(**{"Pivot Point Type": menu_switch_1.o.output}, Geometry=geometry, Selection=selection, **{"Group ID": group_id})
        a3d_split_to_instances_face = A3DSplitToInstancesFace(**{"Pivot Point Type": menu_switch_1.o.output}, Geometry=geometry, Selection=selection, **{"Group ID": group_id})
        a3d_split_to_instances_instance = A3DSplitToInstancesInstance(**{"Pivot Point Type": menu_switch_1.o.output}, Geometry=geometry, Selection=selection, **{"Group ID": group_id})
        a3d_split_to_instances_point = A3DSplitToInstancesPoint(**{"Pivot Point Type": menu_switch_1.o.output}, Geometry=geometry, Selection=selection, **{"Group ID": group_id})
        a3d_split_to_instances_spline = A3DSplitToInstancesSpline(**{"Pivot Point Type": menu_switch_1.o.output}, Geometry=geometry, Selection=selection, **{"Group ID": group_id})
        (
            g.IndexSwitch.geometry(menu_switch.o.output, (a3d_split_to_instances_point, a3d_split_to_instances_edge, a3d_split_to_instances_face, a3d_split_to_instances_spline, a3d_split_to_instances_instance))
            >> instances
        )
        (
            g.IndexSwitch.integer(menu_switch.o.output, (a3d_split_to_instances_point.o.group_id, a3d_split_to_instances_edge.o.group_id, a3d_split_to_instances_face.o.group_id, a3d_split_to_instances_spline.o.group_id, a3d_split_to_instances_instance.o.group_id))
            >> group_id_1
        )

        pivot_point.default_value = "Average Position"
        domain.default_value = "Point"