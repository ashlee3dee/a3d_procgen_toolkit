from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


def _vector(name):
    return g.NamedAttribute.vector(name).o.attribute


def _auto_handle():
    return g.NamedAttribute.boolean("arap_auto_handle").o.attribute


def _note(value, label):
    value.node.label = label
    return value


def _proper_rotation(x, y, z):
    """Use the project's polar/SVD pattern, correcting improper rotations."""
    covariance = g.CombineMatrix(
        column_1_row_1=x.x, column_1_row_2=x.y, column_1_row_3=x.z,
        column_2_row_1=y.x, column_2_row_2=y.y, column_2_row_3=y.z,
        column_3_row_1=z.x, column_3_row_2=z.y, column_3_row_3=z.z,
    ).o.matrix
    svd = covariance.svd()
    with g.Frame("Prevent reflections along the weakest singular axis"):
        transpose = svd.v.transpose()
        orthogonal = g.MultiplyMatrices(svd.u, transpose).o.matrix
        sign = (orthogonal.determinant() < 0.0).switch.float(1.0, -1.0)
        correction = g.CombineMatrix(
            column_1_row_1=1.0, column_2_row_2=1.0, column_3_row_3=sign,
        ).o.matrix
        corrected_u = g.MultiplyMatrices(svd.u, correction).o.matrix
        return g.MultiplyMatrices(corrected_u, transpose).o.matrix.rotation


def _prepare_handle_chunks(geometry):
    """Find connected moving handles without merging coincident vertices."""
    with g.Frame("Connected handles: map original indices to islands"):
        indexed = g.StoreNamedAttribute.point.integer(
            geometry, name="arap_source_index", value=g.Index(),
        )
        selected = g.SeparateGeometry.point(indexed, _auto_handle()).o.selection
        islands = g.StoreNamedAttribute.point.integer(
            selected, name="arap_chunk", value=g.MeshIsland().o.island_index,
        )
        # Index space makes the lookup unambiguous even on overlapping meshes.
        lookup = g.SetPosition(
            islands, position=g.CombineXYZ(x=g.NamedAttribute.integer("arap_source_index").o.attribute),
        )
        nearest = g.SampleNearest.point(lookup, g.CombineXYZ(x=g.Index()))
        chunk = g.SampleIndex.point.integer(
            lookup, g.NamedAttribute.integer("arap_chunk").o.attribute, nearest,
        ).o.value
        mapped = g.StoreNamedAttribute.point.integer(
            indexed, name="arap_chunk", value=_auto_handle().switch.integer(-1, chunk),
        )
    with g.Frame("Rest pivot and target center per handle chunk"):
        chunk_id = g.NamedAttribute.integer("arap_chunk").o.attribute
        count = g.AccumulateField.point.float(
            _auto_handle().switch.float(0.0, 1.0), chunk_id,
        ).o.total.max(1.0)
        _note(count, "Handle Point Count")
        rest_center = g.AccumulateField.point.vector(
            _auto_handle().switch.vector((0.0, 0.0, 0.0), _vector("arap_rest_position")), chunk_id,
        ).o.total / count
        target_center = g.AccumulateField.point.vector(
            _auto_handle().switch.vector((0.0, 0.0, 0.0), _vector("arap_target")), chunk_id,
        ).o.total / count
        return (
            mapped
            >> g.StoreNamedAttribute.point.vector(name="arap_chunk_offset", value=_vector("arap_rest_position") - rest_center)
            >> g.StoreNamedAttribute.point.vector(name="arap_chunk_center", value=target_center)
        )


def _rotate_handle_chunks(geometry):
    """Minimize the ARAP global energy over each chunk's rigid rotation."""
    columns = []
    for axis in ("x", "y", "z"):
        with g.Frame("Chunk covariance column " + axis.upper()):
            terms = []
            for offset, weight_name in ((1, "arap_weight_next"), (-1, "arap_weight_previous")):
                with g.Frame("Next edge" if offset == 1 else "Previous edge"):
                    neighbor = g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=offset))
                    rest_edge = _vector("arap_rest_position") - _vector("arap_rest_position").point.at(neighbor)
                    local_rotation = g.NamedAttribute.quaternion("arap_rotation").o.attribute
                    neighbor_rotation = g.NamedAttribute.quaternion("arap_rotation").o.attribute.point.at(neighbor)
                    rotated_edge = (rest_edge.rotate(local_rotation) + rest_edge.rotate(neighbor_rotation)) * 0.5
                    internal = _note(_auto_handle().point.at(neighbor), "Internal Handle Edge?")
                    # Boundary edges pull the chunk toward the free mesh.
                    # Internal edges retain the fitted rigid shape. Count those
                    # half as much because both endpoints belong to the chunk.
                    desired = internal.switch.vector(
                        g.Position().o.position.point.at(neighbor) + rotated_edge - _vector("arap_chunk_center"),
                        rotated_edge,
                    )
                    rest = internal.switch.vector(_vector("arap_chunk_offset"), rest_edge)
                    weight = g.NamedAttribute.float(weight_name).o.attribute * internal.switch.float(1.0, 0.5)
                    terms.append(desired * (weight * getattr(rest, axis)))
            one_ring = (terms[0] + terms[1]).corner.evaluate() * g.VertexNeighbors().o.face_count
            masked = _auto_handle().switch.vector((0.0, 0.0, 0.0), one_ring)
            total = g.AccumulateField.point.vector(
                masked, g.NamedAttribute.integer("arap_chunk").o.attribute,
            ).o.total
            columns.append(total)
    with g.Frame("Rigid rotation about the prescribed target center"):
        rotation = _note(_proper_rotation(*columns), "Chunk Rotation")
        rotated = g.StoreNamedAttribute.point.quaternion(
            geometry, selection=_auto_handle(), name="arap_rotation", value=rotation,
        )
        return g.SetPosition(
            rotated, selection=_auto_handle(),
            position=_vector("arap_chunk_center") + _vector("arap_chunk_offset").rotate(g.NamedAttribute.quaternion("arap_rotation").o.attribute),
        )


class A3DARAPDeform(CustomGeometryGroup):
    _name = "A3D_ARAP Deform"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Deforms a mesh toward handle targets while preserving local shape with an as-rigid-as-possible solver. Auto Rotate Handles lets connected handle regions turn rigidly around their target centers while pinned points remain fixed.", "default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        mesh = tree.inputs.geometry("Mesh", description="Mesh to deform. Only points connected by faces take part in the solve")
        handles = tree.inputs.boolean("Handles", False, description="Points moved to their target positions, or connected rigid regions when Auto Rotate Handles is enabled", hide_value=True, structure_type="FIELD")
        target_position = tree.inputs.vector("Target Position", (0.0, 0.0, 0.0), description="Target for each handle point. Auto Rotate Handles uses the mean target per connected handle region as its center. Ignored for non-handle points", hide_value=True, structure_type="FIELD", default_input="POSITION")
        pinned = tree.inputs.boolean("Pinned", False, description="Points that stay exactly where they are. Overrides Handles", hide_value=True, structure_type="FIELD")
        auto_rotate = tree.inputs.boolean("Auto Rotate Handles", False, description="Let each connected handle region rotate rigidly about its mean Target Position. Preserves its rest shape; individual target positions set only the center. Pinned points stay fixed", structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 20, description="Number of local/global ARAP iterations", min_value=0, structure_type="SINGLE", force_non_field=True)
        solver_steps = tree.inputs.integer("Solver Steps", 30, description="Conjugate gradient steps per iteration for the global position solve. Dense meshes need more", min_value=1, structure_type="SINGLE", force_non_field=True)
        weights = tree.inputs.menu("Weights", description="How each edge's rigidity is weighted: by the cotangents of its opposite angles, or equally", structure_type="SINGLE", force_non_field=True)
        mesh_1 = tree.outputs.geometry("Mesh", description="The deformed mesh")
        rotation = tree.outputs.rotation("Rotation", description="Best-fit rotation of each point's neighbourhood from rest to deformed")

        with g.Frame("1. Remember constraints and the rest pose"):
            with g.Frame("Fixed points = handles or pinned"):
                boolean_math = handles | pinned
            with g.Frame("Pinned points target where they already are"):
                switch = pinned.switch.vector(target_position, g.Position())
            store_named_attribute = (
                mesh
                >> g.StoreNamedAttribute.point.boolean(name="arap_handle", value=boolean_math)
                >> g.StoreNamedAttribute.point.boolean(name="arap_auto_handle", value=handles & ~pinned)
                >> g.StoreNamedAttribute.point.vector(name="arap_target", value=switch)
                >> g.Triangulate()
                >> g.StoreNamedAttribute.point.vector(name="arap_rest_position", value=g.Position())
            )
        with g.Frame("2. Edge weights per face corner (rest pose)"):
            menu_switch = g.MenuSwitch.boolean(weights, {"Cotangent": True, "Uniform": False})
            with g.Frame("w = 1/2 cot(angle opposite the next edge)"):
                evaluate_at_index = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                vector_math = g.NamedAttribute.vector("arap_rest_position").o.attribute - evaluate_at_index
                evaluate_at_index_1 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                vector_math_1 = evaluate_at_index_1 - evaluate_at_index
                math_1 = (vector_math.dot(vector_math_1) / vector_math.cross(vector_math_1).length() * 0.5).max(0.001)
            with g.Frame("w = 1/2 cot(angle opposite the previous edge)"):
                evaluate_at_index_2 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                vector_math_2 = g.NamedAttribute.vector("arap_rest_position").o.attribute - evaluate_at_index_2
                evaluate_at_index_3 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                vector_math_3 = evaluate_at_index_3 - evaluate_at_index_2
                math_2 = (vector_math_2.dot(vector_math_3) / vector_math_2.cross(vector_math_3).length() * 0.5).max(0.001)
            store_named_attribute_1 = (
                store_named_attribute
                >> g.StoreNamedAttribute.corner.float(name="arap_weight_next", value=menu_switch.o.output.switch.float(1.0, math_1))
                >> g.StoreNamedAttribute.corner.float(name="arap_weight_previous", value=menu_switch.o.output.switch.float(1.0, math_2))
            )
            with g.Frame("D = sum of weights (Laplacian diagonal)"):
                math_3 = g.NamedAttribute.float("arap_weight_next").o.attribute + g.NamedAttribute.float("arap_weight_previous").o.attribute
                with g.Frame("Sum over one-ring = corner mean * corner count"):
                    math_4 = math_3.corner.evaluate() * g.VertexNeighbors().o.face_count
                store_named_attribute_2 = (
                    store_named_attribute_1
                    >> g.StoreNamedAttribute.point.float(name="arap_diagonal", value=math_4)
                )
        with g.Frame("3. Prepare rigid handle chunks when enabled"):
            prepared_chunks = _prepare_handle_chunks(store_named_attribute_2)
            chunk_geometry = auto_rotate.switch.geometry(store_named_attribute_2, prepared_chunks)
        with g.Frame("4. Initial positions and identity rotations"):
            store_named_attribute_3 = (
                chunk_geometry
                >> g.SetPosition(selection=g.NamedAttribute.boolean("arap_handle").o.attribute, position=g.NamedAttribute.vector("arap_target").o.attribute)
                >> g.StoreNamedAttribute.point.quaternion(name="arap_rotation", value=(0.0, 0.0, 0.0))
            )
        with g.Frame("5. Alternate local rotation and global position solves"):
            repeat_zone = g.RepeatZone(iterations)
            geometry = repeat_zone.items.geometry(store_named_attribute_3, "Geometry")
            with g.Frame("Local step: best-fit rotation per vertex"):
                with g.Frame("Covariance S = sum w * e' * e^T, one column per axis"):
                    with g.Frame("Edge to next vertex: w * e' * e^T"):
                        with g.Frame("e = rest edge to next vertex"):
                            evaluate_at_index_4 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                            vector_math_4 = g.NamedAttribute.vector("arap_rest_position").o.attribute - evaluate_at_index_4
                        with g.Frame("e' = deformed edge"):
                            evaluate_at_index_5 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                            vector_math_5 = g.Position().o.position - evaluate_at_index_5
                        vector_math_6 = vector_math_5 * (g.NamedAttribute.float("arap_weight_next").o.attribute * vector_math_4.x)
                        vector_math_7 = vector_math_5 * (g.NamedAttribute.float("arap_weight_next").o.attribute * vector_math_4.y)
                        vector_math_8 = vector_math_5 * (g.NamedAttribute.float("arap_weight_next").o.attribute * vector_math_4.z)
                    with g.Frame("Edge to previous vertex: w * e' * e^T"):
                        with g.Frame("e = rest edge to previous vertex"):
                            evaluate_at_index_6 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                            vector_math_9 = g.NamedAttribute.vector("arap_rest_position").o.attribute - evaluate_at_index_6
                        with g.Frame("e' = deformed edge"):
                            evaluate_at_index_7 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                            vector_math_10 = g.Position().o.position - evaluate_at_index_7
                        vector_math_11 = vector_math_10 * (g.NamedAttribute.float("arap_weight_previous").o.attribute * vector_math_9.x)
                        vector_math_12 = vector_math_10 * (g.NamedAttribute.float("arap_weight_previous").o.attribute * vector_math_9.y)
                        vector_math_13 = vector_math_10 * (g.NamedAttribute.float("arap_weight_previous").o.attribute * vector_math_9.z)
                    with g.Frame("Store column X"):
                        store_named_attribute_4 = g.StoreNamedAttribute.point.vector(geometry.current, name="arap_covariance_x", value=(vector_math_6 + vector_math_11).corner.evaluate())
                    with g.Frame("Store column Y"):
                        store_named_attribute_5 = (
                            store_named_attribute_4
                            >> g.StoreNamedAttribute.point.vector(name="arap_covariance_y", value=(vector_math_7 + vector_math_12).corner.evaluate())
                        )
                    with g.Frame("Store column Z"):
                        store_named_attribute_6 = (
                            store_named_attribute_5
                            >> g.StoreNamedAttribute.point.vector(name="arap_covariance_z", value=(vector_math_8 + vector_math_13).corner.evaluate())
                        )
                with g.Frame("Exact rotation fit: S = U Sigma V^T"):
                    fitted_rotation = _proper_rotation(
                        _vector("arap_covariance_x"),
                        _vector("arap_covariance_y"),
                        _vector("arap_covariance_z"),
                    )
                    solved_rotations = g.StoreNamedAttribute.point.quaternion(store_named_attribute_6, name="arap_rotation", value=fitted_rotation)
            with g.Frame("Global step: solve L p = b by preconditioned conjugate gradient"):
                with g.Frame("Start: r = b - L p (zero on handles), z = r / D, d = z"):
                    with g.Frame("Residual from the next edge"):
                        with g.Frame("e = rest edge to next vertex"):
                            evaluate_at_index_8 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                            vector_math_17 = g.NamedAttribute.vector("arap_rest_position").o.attribute - evaluate_at_index_8
                        with g.Frame("1/2 (R_i + R_j) e"):
                            evaluate_at_index_9 = g.NamedAttribute.quaternion("arap_rotation").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                            vector_math_18 = vector_math_17.rotate(g.NamedAttribute.quaternion("arap_rotation").o.attribute) + vector_math_17.rotate(evaluate_at_index_9)
                            vector_math_19 = vector_math_18 * 0.5
                        with g.Frame("- (p_i - p_j)"):
                            evaluate_at_index_10 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                            vector_math_20 = g.Position().o.position - evaluate_at_index_10
                        vector_math_21 = (vector_math_19 - vector_math_20) * g.NamedAttribute.float("arap_weight_next").o.attribute
                    with g.Frame("Residual from the previous edge"):
                        with g.Frame("e = rest edge to previous vertex"):
                            evaluate_at_index_11 = g.NamedAttribute.vector("arap_rest_position").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                            vector_math_22 = g.NamedAttribute.vector("arap_rest_position").o.attribute - evaluate_at_index_11
                        with g.Frame("1/2 (R_i + R_j) e"):
                            evaluate_at_index_12 = g.NamedAttribute.quaternion("arap_rotation").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                            vector_math_23 = vector_math_22.rotate(g.NamedAttribute.quaternion("arap_rotation").o.attribute) + vector_math_22.rotate(evaluate_at_index_12)
                            vector_math_24 = vector_math_23 * 0.5
                        with g.Frame("- (p_i - p_j)"):
                            evaluate_at_index_13 = g.Position().o.position.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                            vector_math_25 = g.Position().o.position - evaluate_at_index_13
                        vector_math_26 = (vector_math_24 - vector_math_25) * g.NamedAttribute.float("arap_weight_previous").o.attribute
                    vector_math_27 = g.NamedAttribute.vector("arap_residual").o.attribute / g.NamedAttribute.float("arap_diagonal").o.attribute
                    vector_math_28 = vector_math_21 + vector_math_26
                    with g.Frame("Sum over one-ring = corner mean * corner count"):
                        vector_math_29 = vector_math_28.corner.evaluate() * g.VertexNeighbors().o.face_count
                    switch_2 = (~g.NamedAttribute.boolean("arap_handle").o.attribute).switch.vector((0.0, 0.0, 0.0), vector_math_29)
                    store_named_attribute_8 = (
                        solved_rotations
                        >> g.StoreNamedAttribute.point.vector(name="arap_residual", value=switch_2)
                        >> g.StoreNamedAttribute.point.vector(name="arap_preconditioned", value=vector_math_27)
                        >> g.StoreNamedAttribute.point.vector(name="arap_direction", value=g.NamedAttribute.vector("arap_preconditioned").o.attribute)
                    )
                with g.Frame():
                    with g.Frame("r . z"):
                        vector_math_30 = g.NamedAttribute.vector("arap_residual").o.attribute * g.NamedAttribute.vector("arap_preconditioned").o.attribute
                        attribute_statistic = g.AttributeStatistic.point.vector(store_named_attribute_8, attribute=vector_math_30)
                    repeat_zone_2 = g.RepeatZone(solver_steps)
                    geometry_2 = repeat_zone_2.items.geometry(store_named_attribute_8, "Geometry")
                    r_z = repeat_zone_2.items.vector(attribute_statistic.o.sum, "r . z")
                    with g.Frame("A d = L d"):
                        with g.Frame("w * (d_i - d_j) for the next edge"):
                            evaluate_at_index_14 = g.NamedAttribute.vector("arap_direction").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=1)))
                            vector_math_31 = (g.NamedAttribute.vector("arap_direction").o.attribute - evaluate_at_index_14) * g.NamedAttribute.float("arap_weight_next").o.attribute
                        with g.Frame("w * (d_i - d_j) for the previous edge"):
                            evaluate_at_index_15 = g.NamedAttribute.vector("arap_direction").o.attribute.point.at(g.VertexOfCorner(corner_index=g.OffsetCornerInFace(offset=-1)))
                            vector_math_32 = (g.NamedAttribute.vector("arap_direction").o.attribute - evaluate_at_index_15) * g.NamedAttribute.float("arap_weight_previous").o.attribute
                        vector_math_33 = vector_math_31 + vector_math_32
                        with g.Frame("Sum over one-ring = corner mean * corner count"):
                            vector_math_34 = vector_math_33.corner.evaluate() * g.VertexNeighbors().o.face_count
                        store_named_attribute_9 = g.StoreNamedAttribute.point.vector(geometry_2.current, name="arap_a_direction", value=vector_math_34)
                    with g.Frame("alpha = (r . z) / (d . A d)"):
                        vector_math_35 = g.NamedAttribute.vector("arap_direction").o.attribute * g.NamedAttribute.vector("arap_a_direction").o.attribute
                        vector_math_36 = r_z.current / g.AttributeStatistic.point.vector(store_named_attribute_9, attribute=vector_math_35).o.sum
                    with g.Frame("p += alpha d,  r -= alpha A d,  z = r / D"):
                        vector_math_37 = g.NamedAttribute.vector("arap_residual").o.attribute / g.NamedAttribute.float("arap_diagonal").o.attribute
                        vector_math_38 = g.NamedAttribute.vector("arap_residual").o.attribute - g.NamedAttribute.vector("arap_a_direction").o.attribute * vector_math_36
                        store_named_attribute_10 = (
                            g.SetPosition(geometry=store_named_attribute_9, selection=~g.NamedAttribute.boolean("arap_handle").o.attribute, offset=g.NamedAttribute.vector("arap_direction").o.attribute * vector_math_36)
                            >> g.StoreNamedAttribute.point.vector(selection=~g.NamedAttribute.boolean("arap_handle").o.attribute, name="arap_residual", value=vector_math_38)
                            >> g.StoreNamedAttribute.point.vector(name="arap_preconditioned", value=vector_math_37)
                        )
                    with g.Frame("beta = new (r . z) / old (r . z)"):
                        vector_math_39 = g.NamedAttribute.vector("arap_residual").o.attribute * g.NamedAttribute.vector("arap_preconditioned").o.attribute
                        attribute_statistic_1 = g.AttributeStatistic.point.vector(store_named_attribute_10, attribute=vector_math_39)
                        vector_math_40 = attribute_statistic_1.o.sum / r_z.current
                    with g.Frame("d = z + beta d"):
                        vector_math_41 = g.NamedAttribute.vector("arap_preconditioned").o.attribute + g.NamedAttribute.vector("arap_direction").o.attribute * vector_math_40
                        store_named_attribute_11 = g.StoreNamedAttribute.point.vector(store_named_attribute_10, name="arap_direction", value=vector_math_41)
                    store_named_attribute_11 >> geometry_2.next
                    attribute_statistic_1.o.sum >> r_z.next
            with g.Frame("Let handle chunks turn toward the surrounding mesh"):
                rotated_chunks = _rotate_handle_chunks(geometry_2.result)
                auto_rotate.switch.geometry(geometry_2.result, rotated_chunks) >> geometry.next
        with g.Frame("6. Return original topology and solved rotations"):
            with g.Frame("Copy solved positions back onto the original topology"):
                sample_index = g.SampleIndex.point.quaternion(geometry.result, g.NamedAttribute.quaternion("arap_rotation").o.attribute, g.Index())
                (
                    mesh
                    >> g.SetPosition(position=g.SampleIndex.point.vector(geometry.result, g.Position(), g.Index()))
                    >> mesh_1
                )

        sample_index >> rotation

        weights.default_value = "Cotangent"
