from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from .a3d_plane_normal import A3DPlaneNormal
from .a3d_project_to_plane import A3DProjectToPlane


class A3DIKSolver(CustomGeometryGroup):
    _name = "A3D_IK Solver"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Fits a geometry chain between endpoints using inverse kinematics.", "node_tool_idname": "geometry.a3d_ik_solver", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Chain to solve")
        iterations = tree.inputs.integer("Iterations", 32, description="Number of solver iterations", min_value=0)
        start = tree.inputs.vector("Start", (0.0, 0.0, 0.0), description="Position of the chain root", hide_value=True, structure_type="DYNAMIC", default_input="POSITION")
        end = tree.inputs.vector("End", (0.0, 0.0, 0.0), description="Target position for the end of the chain", hide_value=True, structure_type="DYNAMIC", default_input="POSITION")
        pole = tree.inputs.vector("Pole", (0.0, 0.0, 0.0), description="Pole target controlling the bend direction", min_value=-10_000.0, max_value=10_000.0, hide_value=True, structure_type="DYNAMIC")
        geometry_1 = tree.outputs.geometry("Geometry", description="Solved chain")

        store_named_attribute = g.StoreNamedAttribute.edge.float(geometry, name="bone_length")
        integer_math = g.DomainSize(geometry=store_named_attribute).o.point_count - 1
        repeat_zone = g.RepeatZone(iterations)
        geometry_2 = repeat_zone.items.geometry(store_named_attribute, "Geometry")
        set_position = g.SetPosition(geometry=geometry_2.current, selection=g.Compare.integer.equal(integer_math, g.Index()), position=end)
        with g.Frame("backward step"):
            repeat_zone_1 = g.RepeatZone(integer_math)
            geometry_3 = repeat_zone_1.items.geometry(set_position, "Geometry")
            integer_math_1 = integer_math - repeat_zone_1.iteration
            integer_math_2 = integer_math_1 - 1
            with g.Frame("direction from current to next"):
                position = g.Position()
                evaluate_at_index = position.o.position.point.at(integer_math_1)
                vector_math = (position.o.position.point.at(integer_math_2) - evaluate_at_index).normalize()
            vector_math_1 = vector_math * g.NamedAttribute.float("bone_length").o.attribute.edge.at(integer_math_2) + evaluate_at_index
            set_position_1 = g.SetPosition(geometry=geometry_3.current, selection=g.Compare.integer.equal(g.Index(), integer_math_2), position=vector_math_1)
            set_position_1 >> geometry_3.next
        set_position_2 = (
            geometry_3.result
            >> g.SetPosition(selection=g.Compare.integer.equal(g.Index(), 0), position=start)
        )
        with g.Frame("forward step"):
            with g.Frame():
                repeat_zone_2 = g.RepeatZone(integer_math)
                geometry_4 = repeat_zone_2.items.geometry(set_position_2, "Geometry")
                integer_math_3 = repeat_zone_2.iteration + 1
                with g.Frame("direction from current to previous"):
                    position_1 = g.Position()
                    evaluate_at_index_1 = position_1.o.position.point.at(repeat_zone_2.iteration)
                    vector_math_2 = (position_1.o.position.point.at(integer_math_3) - evaluate_at_index_1).normalize()
                vector_math_3 = vector_math_2 * g.NamedAttribute.float("bone_length").o.attribute.edge.at(repeat_zone_2.iteration)
                set_position_3 = g.SetPosition(geometry=geometry_4.current, selection=g.Compare.integer.equal(integer_math_3, g.Index()), position=vector_math_3 + evaluate_at_index_1)
                set_position_3 >> geometry_4.next
        with g.Frame("Pole Correction"):
            with g.Frame("constraint plane normal"):
                a3d_plane_normal = A3DPlaneNormal(**{"Point A": start, "Point B": end, "Point C": pole})
            with g.Frame("project point to plane"):
                a3d_project_to_plane = A3DProjectToPlane(Position=g.Position(), Origin=start, **{"Plane Normal": a3d_plane_normal})
            set_position_4 = (
                geometry_4.result
                >> g.SetPosition(position=a3d_project_to_plane)
            )
        set_position_4 >> geometry_2.next

        geometry_2.result >> geometry_1