from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DMultivariateNewtonSolver(CustomGeometryGroup):
    _name = "A3D_Multivariate Newton Solver"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Approximates a root of a system of equations using Newton's method."}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        function_closure = tree.inputs.closure("Function Closure", description="Function to find the root of")
        iterations = tree.inputs.integer("Iterations", 32, description="Number of Newton iterations", min_value=0)
        initial_guess = tree.inputs.vector("Initial Guess", (0.0, 0.0, 0.0), description="Starting point for the search")
        step_size = tree.inputs.float("Step Size", 0.0, description="Step size used for the numerical derivative")
        root = tree.outputs.vector("Root", description="Root found by the solver")

        with g.Frame():
            combine_xyz = g.CombineXYZ(x=step_size)
            combine_xyz_1 = g.CombineXYZ(y=step_size)
            combine_xyz_2 = g.CombineXYZ(z=step_size)
        repeat_zone = g.RepeatZone(iterations)
        vector = repeat_zone.items.vector(initial_guess, "Vector")
        evaluate_closure = g.EvaluateClosure(function_closure)
        evaluate_closure.inputs.vector(vector.current, "Vector")
        vector_1 = evaluate_closure.outputs.vector("Vector").output
        combine_matrix = g.CombineMatrix(column_1_row_1=vector_1.x, column_1_row_2=vector_1.y, column_1_row_3=vector_1.z, column_2_row_2=0.0, column_3_row_3=0.0, column_4_row_4=0.0)
        with g.Frame():
            evaluate_closure_1 = g.EvaluateClosure(function_closure)
            evaluate_closure_1.inputs.vector(vector.current + combine_xyz, "Vector")
            vector_2 = evaluate_closure_1.outputs.vector("Vector").output
            evaluate_closure_2 = g.EvaluateClosure(function_closure)
            evaluate_closure_2.inputs.vector(vector.current + combine_xyz_1, "Vector")
            vector_3 = evaluate_closure_2.outputs.vector("Vector").output
            evaluate_closure_3 = g.EvaluateClosure(function_closure)
            evaluate_closure_3.inputs.vector(vector.current + combine_xyz_2, "Vector")
            vector_4 = evaluate_closure_3.outputs.vector("Vector").output
        with g.Frame():
            vector_math = (vector_2 - vector_1) / step_size
            vector_math_1 = (vector_3 - vector_1) / step_size
            vector_math_2 = (vector_4 - vector_1) / step_size
        combine_matrix_1 = g.CombineMatrix(column_1_row_1=vector_math.x, column_1_row_2=vector_math.y, column_1_row_3=vector_math.z, column_2_row_1=vector_math_1.x, column_2_row_2=vector_math_1.y, column_2_row_3=vector_math_1.z, column_3_row_1=vector_math_2.x, column_3_row_2=vector_math_2.y, column_3_row_3=vector_math_2.z)
        separate_matrix = g.SeparateMatrix(matrix=g.MultiplyMatrices(matrix=combine_matrix_1.o.matrix.invert(), matrix_001=combine_matrix))
        combine_xyz_3 = g.CombineXYZ(x=separate_matrix.o.column_1_row_1, y=separate_matrix.o.column_1_row_2, z=separate_matrix.o.column_1_row_3)
        vector.current - combine_xyz_3 >> vector.next

        vector.result >> root