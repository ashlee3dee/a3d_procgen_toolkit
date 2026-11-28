## Math & Numerical Methods

### A3D_(A op B)^n

**Description**

Combines two values with a math operation, then raises the result to a power.

**Inputs**

- Operation `Menu`: Type of operation to perform
- A `Float`: First operand
- B `Float`: Second operand
- Exponent `Float`: Power the result is raised to

**Outputs**

- Value `Float`: Result of the operation raised to the exponent

### A3D_A^n op B^n

**Description**

Raises two values to a power before combining them with a math operation.

**Inputs**

- Operation `Menu`: Type of operation to perform
- A `Float`: First operand, raised to the exponent
- B `Float`: Second operand, raised to the exponent
- Exponent `Float`: Power A and B are raised to

**Outputs**

- Value `Float`: Result of the operation

### A3D_Angle Between Vectors

**Description**

Computes the angle in radians between two vectors.

**Inputs**

- Vector A `Vector`: First vector
- Vector B `Vector`: Second vector

**Outputs**

- Radians `Float`: Unsigned angle in [0, pi]; zero when either vector has zero length

### A3D_Angle to Vector

**Description**

Converts an angle in radians into a unit direction vector in the XY plane.

**Inputs**

- Angle `Float`: Angle in radians

**Outputs**

- Vector `Vector`: Unit direction vector for the angle

### A3D_Axis Alignment

**Description**

Tests whether a vector is aligned with each coordinate axis.

**Inputs**

- Vector `Vector`: Direction Vector
- Epsilon `Float`: Comparison threshold

**Outputs**

- X `Boolean`: Aligned to X Axis
- Y `Boolean`: Aligned to Y Axis
- Z `Boolean`: Aligned to Z Axis

### A3D_Axis Picker

**Description**

Returns a unit vector along a coordinate axis.

**Inputs**

- Axis `Menu`: Direction to Return
- Invert `Boolean`: Flip the direction of the returned axis

**Outputs**

- Vector `Vector`: Direction unit vector

### A3D_Ballistic Arc

**Description**

Evaluates a projectile's position and velocity along a ballistic trajectory.

**Inputs**

- Initial Position `Vector`: Position at launch
- Initial Velocity `Vector`: Velocity at launch
- Gravity `Vector`: Gravity acceleration vector
- Time `Float`: Time elapsed since launch

**Outputs**

- Position `Vector`: Position at the given time
- Velocity `Vector`: Velocity at the given time

### A3D_Bell Curve

**Description**

Evaluates a Gaussian bell curve.

**Inputs**

- Value `Float`: Value to evaluate the curve at
- Mean `Float`: Center (peak) of the curve
- Standard Deviation `Float`: Width of the curve

**Outputs**

- Value `Float`: Height of the curve at the input value

### A3D_Bounce Reflect

**Description**

Reflects velocity off a surface with energy loss from bounce and friction.

**Inputs**

- Incoming Velocity `Vector`: Velocity before the bounce
- Plane Normal `Vector`: Normal of the surface being bounced off
- Restitution `Float`: Fraction of energy kept after the bounce
- Friction `Float`: Damping applied to the tangential component

**Outputs**

- Reflected Velocity `Vector`: Velocity after the bounce

### A3D_Clamp Vector

**Description**

Clamps each vector component between corresponding bounds.

**Inputs**

- Vector `Vector`: Vector to clamp
- Min `Vector`: Per-component minimum
- Max `Vector`: Per-component maximum

**Outputs**

- Vector `Vector`: Clamped vector

### A3D_Cotangent

**Description**

Computes the cotangent of an angle in radians.

**Inputs**

- Value `Float`: Angle in radians

**Outputs**

- Value `Float`: Cotangent of the angle

### A3D_Derivative

**Description**

Approximates a function's derivative and tangent line using finite differences.

**Inputs**

- Function Closure `Closure`: Function to differentiate
- X `Float`: Point to evaluate the slope at
- Delta `Float`: Forward-difference step size; values below 1e-6 use 1e-6

**Outputs**

- Slope `Float`: Slope of the tangent line at X
- Y Intercept `Float`: Y intercept of the tangent line
- Value `Float`: Function value f(X), before taking the derivative

### A3D_Distance From Axis

**Description**

Computes the perpendicular distance from a position to an infinite axis.

**Inputs**

- Position `Vector`: Position to measure from
- Origin `Vector`: Point on the axis
- Axis `Vector`: Direction of the axis

**Outputs**

- Distance `Float`: Perpendicular distance from the position to the axis

### A3D_Distance From Plane

**Description**

Computes the signed distance from a position to a plane.

**Inputs**

- Position `Vector`: Position to measure from
- Origin `Vector`: Origin of the plane
- U Axis `Vector`: First in-plane axis
- V Axis `Vector`: Second in-plane axis; need not be perpendicular to U

**Outputs**

- Distance `Float`: Signed distance, positive along U cross V; zero for parallel or zero axes

### A3D_Golden Ratio

**Description**

Returns the golden ratio constant.

**Inputs**

**Outputs**

- Phi `Float`: The golden ratio, approximately 1.618

### A3D_Ground Impact Solve

**Description**

Computes when and where a ballistic trajectory intersects a plane.

**Inputs**

- Initial Position `Vector`: Position at launch
- Initial Velocity `Vector`: Velocity at launch
- Gravity `Vector`: Gravity acceleration vector
- Plane Point `Vector`: Point on the plane
- Plane Normal `Vector`: Normal of the plane

**Outputs**

- Impact Time `Float`: Time until the trajectory reaches the plane
- Impact Position `Vector`: Position where the trajectory reaches the plane
- Impact Velocity `Vector`: Velocity at the moment of impact

### A3D_Integer Clamp

**Description**

Clamps an integer between lower and upper bounds.

**Inputs**

- Value `Integer`: Value to clamp
- Min `Integer`: Minimum allowed value
- Max `Integer`: Maximum allowed value

**Outputs**

- Value `Integer`: Clamped value

### A3D_Midpoint Range to Min Max

**Description**

Converts a midpoint and range into lower and upper bounds.

**Inputs**

- Midpoint `Float`: Center of the range
- Range `Float`: Total width of the range

**Outputs**

- Min `Float`: Lower bound of the range
- Max `Float`: Upper bound of the range

### A3D_Multivariate Newton Solver

**Description**

Approximates a root of a system of equations using Newton's method.

**Inputs**

- Function Closure `Closure`: Function to find the root of
- Iterations `Integer`: Number of Newton iterations
- Initial Guess `Vector`: Starting point for the search
- Step Size `Float`: Step size used for the numerical derivative

**Outputs**

- Root `Vector`: Root found by the solver

### A3D_Plane Normal

**Description**

Computes the normal of a plane defined by three points.

**Inputs**

- Point A `Vector`: First point on the plane
- Point B `Vector`: Second point on the plane
- Point C `Vector`: Third point on the plane

**Outputs**

- Vector `Vector`: Normal vector of the plane

### A3D_Point Slope Line

**Description**

Constructs a line segment from a point and slope.

**Inputs**

- X `Float`: X coordinate of the point
- Y `Float`: Y coordinate of the point
- Slope `Float`: Slope of the line
- Length `Float`: Length of the line segment

**Outputs**

- Start Point `Vector`: Start of the line segment
- End Point `Vector`: End of the line segment

### A3D_Polar Decomposition

**Description**

Decomposes a matrix's linear transform into rotation and symmetric stretch.

**Inputs**

- Matrix `Matrix`: Matrix to decompose; only the upper 3x3 part is used

**Outputs**

- Rotation Matrix `Matrix`: Orthogonal factor R of the polar decomposition
- Stretch `Matrix`: Symmetric positive semi-definite factor P, so that Matrix = R x P
- Rotation `Rotation`: Rotation factor R as a rotation

### A3D_Round to Step

**Description**

Rounds a value to a multiple of a step size.

**Inputs**

- Mode `Menu`: Round: nearest, with halfway ties upward; Ceil: toward positive infinity; Floor: toward negative infinity
- Value `Float`: Value or field to round
- Step Size `Float`: Spacing between multiples; negative steps use their absolute value, and zero leaves Value unchanged

**Outputs**

- Value `Float`: Value rounded to a step multiple, or the original value when Step Size is zero

### A3D_Univariate Newton Solver

**Description**

Approximates a root of a single-variable function using Newton's method.

**Inputs**

- Function Closure `Closure`: Function to find the root of
- Iterations `Integer`: Number of Newton iterations
- Initial Guess `Float`: Starting value for the search
- Epsilon `Float`: Maximum absolute function value for convergence
- Step Size `Float`: Forward-difference step for the derivative; minimum effective value is 1e-6

**Outputs**

- Root `Float`: Root found by the solver
- Converged `Boolean`: True if the solver converged

### A3D_Vector to Angle

**Description**

Converts an XY direction vector into an angle in radians.

**Inputs**

- Vector `Vector`: 2D vector to convert

**Outputs**

- Radians `Float`: Angle of the vector in radians

## Geometry Generation & Distribution

### A3D_Cull Dead End Roads

**Description**

Removes dead-end road branches up to their first junction while preserving loops and connections between junctions.

**Inputs**

- Mesh `Geometry`: Undirected road network represented by mesh vertices and edges (without faces; crossings must share a vertex)
- Cull Standalone Chains `Boolean`: Remove disconnected open road chains that have no junction (e.g. a single edge or an unbranched polyline)
- Remove Loose Vertices `Boolean`: Remove vertices that have no remaining incident edges after culling

**Outputs**

- Mesh `Geometry`: Mesh without terminal road chains

### A3D_Dodecahedron

**Description**

Generates a regular dodecahedron mesh.

**Inputs**

- Radius `Float`: Radius of the dodecahedron

**Outputs**

- Mesh `Geometry`: Generated dodecahedron mesh

### A3D_Extract Graph Lots

**Description**

Extracts closed lot outlines from an XY road graph while preserving source vertex heights. Crossings must be joined at shared vertices; disconnected stacked networks remain independent.

**Inputs**

- Network `Geometry`: Road network as mesh vertices and edges, embedded without crossings in XY within each connected network. Source vertex Z is retained; disconnected networks may overlap in XY at different elevations
- Minimum Area `Float`: Discard zero-area and very small bounded faces

**Outputs**

- Lot Boundaries `Geometry`: One cyclic poly spline per bounded XY lot, with each point at its original graph vertex height

### A3D_Fermat Spiral

**Description**

Distributes points in a Fermat spiral for even radial packing.

**Inputs**

- Count `Integer`: The number of points to create
- Scaling Factor `Float`: Scales the spread of the spiral

**Outputs**

- Points `Geometry`: Generated spiral points

### A3D_Helix

**Description**

Deforms a curve into a helical pattern around its path.

**Inputs**

- Curves `Geometry`: Curves to displace
- Source `Menu`: Source used to orient the helix
- Frequency `Float`: Tightness of the spiral
- Amplitude `Float`: Radius of the spiral
- Phase `Float`: Offset of the spiral

**Outputs**

- Curves `Geometry`: Curves displaced into a helix

### A3D_Junction Angular Relax

**Description**

Moves road-network vertices to widen sharp junction angles while preserving connectivity and height.

**Inputs**

- Mesh `Geometry`: Undirected road network: mesh edges and vertices
- Iterations `Integer`: Number of vertex-position relaxation steps
- Minimum Angle `Float`: XY angular gap target (locally capped by junction degree)
- Strength `Float`: Damped angular-gradient displacement per iteration
- Equalization `Float`: Secondary pressure toward evenly spaced incident edges
- Maximum Step `Float`: Maximum movement each step relative to shortest incident XY edge
- Anchor `Float`: Pull vertices back toward their original XY positions
- Pin Endpoints `Boolean`: Keep vertices of degree 0 or 1 fixed

**Outputs**

- Mesh `Geometry`: Input mesh with updated XY vertex positions

### A3D_L System Road Network

**Description**

Grows a connected planar road graph with flow guidance and clipping to closed XY lots. Feed back Road Graph and Active Tips for simulation; growth counters persist as internal attributes on Road Graph.

**Inputs**

- Road Graph `Geometry`: Previous connected road mesh (empty to initialize)
- Active Tips `Geometry`: Previous turtle point cloud (empty to initialize)
- Boundary Curve `Geometry`: Optional closed planar XY lot outline (with holes if needed); empty uses Max Radius
- Iterations `Integer`: Proposals per group evaluation; 1 for one sim substep, N for batch growth
- Boundary Setback `Float`: Spatial FLOAT field sampled on the active tip
- Use Origin `Boolean`: Use Origin if inside the lot; otherwise automatically seed inside a filled triangle
- Segment Length `Float`: Spatial FLOAT field sampled on the active tip (supports Position/Noise Texture)
- Branch Probability `Float`: Spatial FLOAT field (0..1) sampled on the active tip
- Turn Angle `Float`: Spatial FLOAT field sampled on the active tip; maximum heading jitter
- Branch Angle `Float`: Spatial FLOAT field sampled on the active tip; branch deviation
- Max Branch Depth `Integer`: Spatial INTEGER field sampled on the active tip
- Max Radius `Float`: Spatial FLOAT field sampled on the active tip; used when lot is empty
- Snap Distance `Float`: Spatial FLOAT field sampled on the active tip
- Weld Tolerance `Float`: Spatial FLOAT field sampled on the active tip; usually keep uniform and small
- Minimum Road Length `Float`: Minimum length of each accepted segment; spatial field sampled at tip
- Minimum Branch Spacing `Float`: Minimum traveled distance since the previous branch; spatial field sampled at tip
- Minimum Junction Spacing `Float`: Minimum XY separation between newly created and existing junctions; spatial field sampled at tip
- Origin `Vector`: XY center for unbounded growth, or the requested interior lot seed when Use Origin is enabled
- Seed `Integer`: Deterministic seed for turns and branch decisions
- Flow Geometry `Geometry`: Optional mesh/points for flow sampling; empty evaluates flow at growth position
- Flow Direction `Vector`: Vector field evaluated at growth position, or sampled from Flow Geometry
- Flow Weight `Float`: Optional spatial weight field evaluated in the same flow context
- Flow Strength `Float`: Spatial FLOAT field sampled on active tip; 0 = no steering, 1 = full steering
- Cross Field `Boolean`: Choose among both perpendicular road families (+/- flow, +/- rotated flow)
- Smooth Flow `Boolean`: Interpolate mesh-face guide values; fall back to nearest point

**Outputs**

- Road Graph `Geometry`: Connected mesh edges and junction vertices
- Active Tips `Geometry`: Growth fronts remaining after Iterations proposals
- Did Insert `Boolean`: At least one proposal succeeded in this call
- Has Active Tips `Boolean`: True while active growth fronts remain
- Connected Components `Integer`: Should be 1 for nonempty connected mesh
- Road Level `Integer`: Road branch depth on mesh edge domain
- Is Junction `Boolean`: True for vertices with 3 or more incident edges

### A3D_Lot Subdivision

**Description**

Recursively divides horizontal polygons into smaller lots at their original elevations, optionally preserving boundary access. Holes are not supported.

**Inputs**

- Curve `Geometry`: Horizontal polygon curves or mesh boundaries. Each outline is independent without holes and retains its constant Z elevation
- Max Area `Float`: Target maximum lot area. Lots may remain larger when Min Area, Min Frontage or Max Depth prevents a valid split
- Min Area `Float`: Smallest lot a cut may create. Cuts that would leave a lot below this area are rejected, so a lot can stay above Max Area when no valid cut exists. Lots under twice this area are never split
- Split Variation `Float`: Random offset of each cut from the middle of the lot. 0 always splits in half, 1 allows any cut that keeps both lots above Min Area
- Seed `Integer`: Seed for the random cut positions
- Max Depth `Integer`: Maximum number of times a lot can be split. A polygon yields at most 2^Max Depth lots
- Align to Longest Edge `Boolean`: Use edge-aligned cuts. Require Frontage searches oriented bounds and original street-edge directions; otherwise the longest lot edge is used. Disable for world-axis cuts
- Require Frontage `Boolean`: Search alternative cuts and reject any creating a lot with less than Min Frontage along the original polygon boundary. All outer edges count as roads
- Min Frontage `Float`: Minimum total shared road-boundary length for children of frontage-aware cuts. Ignored when Require Frontage is disabled. A corner-only contact does not count

**Outputs**

- Lots `Geometry`: Closed counter-clockwise polygon curves at their source polygon elevations, one per lot, with Lot ID and Source Index fields
- Faces `Geometry`: The lots as filled n-gon faces at their source polygon elevations, with Lot ID and Source Index fields
- Lot ID `Integer`: Unique index of each lot. Available on both the curves and the faces
- Source Index `Integer`: Index of the input curve each lot was cut from. Available on both the curves and the faces

### A3D_Noodle

**Description**

Generates a tube mesh along a curve.

**Inputs**

- Curve `Geometry`: Curve to generate the tube along
- Scale `Float`: Radius of the tube
- Profile Resolution `Integer`: Number of points around the tube profile
- Cap Resolution `Integer`: Number of segments in each end cap

**Outputs**

- Mesh `Geometry`: Generated tube mesh

### A3D_Patch Mesh

**Description**

Fills holes in a mesh.

**Inputs**

- Mesh `Geometry`: Mesh to patch

**Outputs**

- Mesh `Geometry`: Mesh with holes filled

### A3D_Plexus

**Description**

Connects nearby points into a network of mesh edges.

**Inputs**

- Points `Geometry`: Points to connect
- Connectivity `Integer`: Maximum number of connections per point

**Outputs**

- Mesh `Geometry`: Generated network of connections

### A3D_Point Lattice

**Description**

Generates a regular three-dimensional point lattice covering a bounding box, with X varying fastest.

**Inputs**

- Min `Vector`: Lower corner of the box covered by the lattice
- Max `Vector`: Upper corner of the box covered by the lattice
- Cell Size `Float`: Distance between neighboring lattice points

**Outputs**

- Points `Geometry`: Lattice points
- Size X `Integer`: Number of lattice points along X
- Size Y `Integer`: Number of lattice points along Y
- Size Z `Integer`: Number of lattice points along Z

### A3D_Quad Sphere

**Description**

Generates a sphere mesh with quad topology.

**Inputs**

- Radius `Float`: Radius of the sphere
- Subdivisions `Integer`: Number of subdivisions per cube face

**Outputs**

- Mesh `Geometry`: Generated sphere mesh
- UV Map `Vector`: UV coordinates of the sphere

### A3D_Radial City Blocks

**Description**

Divides horizontal polygons into city blocks at their original elevations, separated by ring roads and radial streets. Holes are not supported.

**Inputs**

- Curve `Geometry`: Horizontal polygon curves or mesh boundaries at arbitrary constant Z elevations. Each outline is filled independently around its own center; holes are not supported
- Center Offset `Vector`: Moves the radial center away from each polygon's area centroid. Z is ignored
- Plaza Radius `Float`: Radius of the first ring road's centerline. The open space inside it becomes a round plaza block. Rings close to the center lose blocks whose spoke gaps leave no room
- Ring Spacing `Float`: Average distance between neighboring ring road centerlines
- Ring Variation `Float`: Random change of each ring's width, as a fraction of Ring Spacing. Also changes how many rings fit
- Block Length `Float`: Target arc length of a block along the middle of its ring. Sets each ring's spoke count, so outer rings get more spokes
- Spoke Variation `Float`: Random change of each ring's spoke count, as a fraction of the count from Block Length
- Min Spokes `Integer`: Fewest spokes (and blocks) a ring can have
- Spoke Twist `Float`: Random rotation of each ring's spokes, as a fraction of one block's angle. 0 starts every ring's spokes at the same angle
- Street Width `Float`: Width of the ring and spoke streets between blocks. The polygon boundary gets no street
- Arc Resolution `Integer`: Points along each block's inner and outer arc. The plaza uses four times as many
- Seed `Integer`: Seed for ring widths, spoke counts and rotations

**Outputs**

- Blocks `Geometry`: Closed counter-clockwise block curves at their source polygon elevations with Block ID, Source Index, Ring Index and Sector Index fields
- Faces `Geometry`: The blocks as filled n-gon faces at their source polygon elevations, one mesh island per block, with the same fields
- Block ID `Integer`: Unique index of each block. Available on both the curves and the faces
- Source Index `Integer`: Index of the input curve each block fills
- Ring Index `Integer`: Ring a block lies in. 0 is the plaza, 1 the first ring outside it
- Sector Index `Integer`: Position of the block around its ring, counter-clockwise from the ring's first spoke

### A3D_Random Point In Shell

**Description**

Generates a random point within a spherical shell.

**Inputs**

- Min Radius `Float`: Radius of inner boundary
- Max Radius `Float`: Radius of outer boundary
- ID `Integer`: ID used to vary the random value per element
- Seed `Integer`: Random Seed

**Outputs**

- Position `Vector`: Random position within the shell

### A3D_Random XY+Z

**Description**

Generates a random vector with separate planar and vertical ranges.

**Inputs**

- XY Min `Float`: Minimum of the X and Y components
- XY Max `Float`: Maximum of the X and Y components
- Z Min `Float`: Minimum of the Z component
- Z Max `Float`: Maximum of the Z component
- ID `Integer`: ID used to vary the random value per element
- Seed `Integer`: Random seed

**Outputs**

- Vector `Vector`: Random vector

### A3D_Scatter Points

**Description**

Distributes points across a mesh surface, with rest-position sampling to stabilize placement on deformed meshes.

**Inputs**

- Mesh `Geometry`: Mesh to scatter points on
- Mode `Menu`: Change distribution mode
- Selection `Boolean`: Faces to scatter points on
- Distance Min `Float`: Minimum spacing between points
- Density `Float`: Number of points per unit area
- Density Factor `Float`: Factor to scale the density by
- Seed `Integer`: Random seed
- Radius `Float`: Radius stored on each point
- Use Rest Position `Boolean`: Requires enabling 'Rest Position' in the Shape Keys panel

**Outputs**

- Points `Geometry`: Scattered points
- Normal `Vector`: Surface normal at each point
- Rotation `Rotation`: Rotation aligned to the surface at each point

### A3D_Straight Skeleton

**Description**

Traces the inward collapse of horizontal polygons to form straight skeletons at their original elevations. Holes are not supported.

**Inputs**

- Curve `Geometry`: Horizontal polygon curves or mesh boundaries at arbitrary Z elevations. Each outline is independent and must have constant Z; holes are not supported
- Include Boundary `Boolean`: Add the polygon outline to the skeleton. These edges have Is Boundary set
- Tolerance `Float`: Distance below which events and points are treated as coincident. Raised automatically for large polygons to stay above float precision

**Outputs**

- Skeleton `Geometry`: Skeleton edges at source polygon elevations, with relative 'offset' point and 'is_boundary' edge attributes
- Offset `Float`: Offset (time) at which each skeleton point is reached: the distance inward from the polygon outline. Use it as height for roofs
- Facet A `Integer`: On skeleton edges, the roof facet on one side: the index of the curve point its polygon edge starts from. -1 outside the polygon
- Facet B `Integer`: On skeleton edges, the roof facet on the other side. Outline edges have only Facet A
- Is Boundary `Boolean`: True on the polygon outline edges (requires Include Boundary)

### A3D_Straight Skeleton Roof

**Description**

Builds roof facets from a straight skeleton, adding roof rise to each polygon elevation independently.

**Inputs**

- Skeleton `Geometry`: Output of A3D_Straight Skeleton with Include Boundary enabled
- Offset `Float`: Distance in from the outline at each skeleton point. Connect the skeleton's Offset output
- Facet A `Integer`: Roof facet on one side of each skeleton edge. Connect the skeleton's Facet A output
- Facet B `Integer`: Roof facet on the other side of each skeleton edge. Connect the skeleton's Facet B output
- Slope `Float`: Height gained per unit of distance in from the outline. 0 gives a flat roof
- Fill Mode `Menu`: Mode for filling in facets. Triangles produce more stable results.

**Outputs**

- Roof `Geometry`: Roof mesh at source polygon elevation plus Offset times Slope, with one facet per polygon edge
- Facet `Integer`: On faces, the polygon edge the face belongs to: the index of the curve point it starts from

### A3D_Tetrahedron

**Description**

Generates a regular tetrahedron mesh.

**Inputs**

- Radius `Float`: Radius of the tetrahedron

**Outputs**

- Mesh `Geometry`: Generated tetrahedron mesh

### A3D_Wavefront Offset

**Description**

Offsets horizontal polygon outlines with sharp corners, preserving each polygon elevation while splitting or removing collapsed loops. Holes are not supported.

**Inputs**

- Curve `Geometry`: Horizontal polygon curves or mesh boundaries at arbitrary Z elevations. Each outline is independent and must have constant Z; holes are not supported
- Distance `Float`: How far the wavefront moves from the outline before stopping. Positive values inset (shrink) the polygons, negative values outset (grow) them
- Tolerance `Float`: Distance below which events and points are treated as coincident. Raised automatically for large polygons to stay above float precision

**Outputs**

- Curves `Geometry`: Closed curves of the offset loops, at their source polygon elevations, with the same winding as the input polygons. Empty when every loop has collapsed, which can only happen when insetting

## Mesh Editing & Construction

### A3D_2D Boolean

**Description**

Combines closed curves or mesh boundaries with boolean operations in the XY plane, supporting holes through even-odd filling.

**Inputs**

- Curve A `Geometry`: Closed curves or mesh boundaries for operand A. Instances are realized; Z and input attributes are discarded. Nested contours form holes using even-odd filling
- Curve B `Geometry`: Closed curves or mesh boundaries for operand B. Winding is ignored. Overlapping contours within this operand cancel under even-odd filling
- Operation `Menu`: Intersection, Union, Difference (A minus B), or Exclusive Or
- Tolerance `Float`: Absolute XY welding distance, with a float32 precision floor of 1e-7 times the combined XY span. Smaller features may merge or disappear; zero still welds numerical seams

**Outputs**

- Boundaries `Geometry`: Closed polygon curves at Z = 0: counter-clockwise outer loops and clockwise holes. Group by Region ID when filling so holes remain empty
- Faces `Geometry`: Triangulated filled result at Z = 0 with upward normals and face-domain Region ID. Point-contact regions have separate vertices
- Region ID `Integer`: Connected filled-region index, shared by its outer and hole boundaries and by its faces. IDs are local to this result, not persistent across edits
- Boundary ID `Integer`: Unique curve-domain index for each outer or hole loop; available on Boundaries only
- Is Hole `Boolean`: Curve-domain flag for clockwise hole loops; false on outer loops. Available on Boundaries only

### A3D_2D Cell Fracture

**Description**

Fractures a closed XY boundary into point-defined Voronoi cells. Concave outlines, disconnected outlines and holes use even-odd filling, independent of winding. Reuses Cell Fracture on an internal normalized prism and returns curves and filled faces at Z = 0. Z and input attributes are discarded. Each merged site has one Cell ID even when its clipped region is disconnected. Empty sites return empty geometry. Cost grows quadratically with site count; start with tens of sites. Features below roughly 1e-7 of the boundary span may collapse.

**Inputs**

- Boundary `Geometry`: Closed curves or mesh boundary edges. Instances are realized and smooth curves evaluated. XY is used; Z and attributes are discarded. Nested loops form holes by even-odd filling; overlapping loops cancel
- Points `Geometry`: Voronoi sites from point clouds, mesh vertices or evaluated curves, including instances. Z is ignored before merging. Outside sites are allowed; resample strokes upstream to control site spacing
- Gap `Float`: Distance removed between neighboring cells, measured perpendicular to the bisector. Does not inset the input boundary
- Merge Distance `Float`: Merge sites within this XY distance. Cell ID refers to merged site order; sites differing only in Z are duplicates

**Outputs**

- Curves `Geometry`: Closed polygon boundaries at Z = 0. Holes remain separate loops; fill all loops sharing a Cell ID together to retain holes. Winding is not guaranteed
- Faces `Geometry`: Filled cell mesh at Z = 0 with upward normals. Concavities and holes follow Boundary. Adjacent cells retain separate vertices even when Gap is zero
- Cell ID `Integer`: Merged site index on Faces and Curves, including their points. IDs may have gaps when sites produce no region; disconnected regions of the same site share the ID

### A3D_2D Line Cut

**Description**

Cuts a planar mesh along the edges of a tool mesh.

**Inputs**

- Body Mesh `Geometry`: Geometry to split
- Tool Mesh `Geometry`: Geometry that will perform the cut
- Selection `Boolean`: Which edges in body geometry to cut
- Cut Body `Boolean`: Insert new edge (cut)
- Tool Index `Integer`: Index of edge in tool body to be used

**Outputs**

- Mesh `Geometry`: Body mesh with the cut applied
- Intersected `Boolean`: True where the tool edge intersects the body
- Position `Vector`: Position of the intersection

### A3D_2D Shape Cut

**Description**

Cuts a planar mesh along the shape of a tool mesh.

**Inputs**

- Cut Body `Boolean`: Insert vertex (cut) geometry
- Body Mesh `Geometry`: Geometry to be cut
- Body Selection `Boolean`: Limit affected edges
- Tool Mesh `Geometry`: Cutting geometry

**Outputs**

- Mesh `Geometry`: Body mesh with the cut applied
- Intersected `Boolean`: True where the tool mesh intersects the body
- Intersection Position `Vector`: Position of the intersection

### A3D_Cell Fracture

**Description**

Cuts a closed manifold mesh into explicit Voronoi cells defined by supplied sites. Preserves the source exterior without voxel remeshing. Sites can be point clouds, mesh vertices or evaluated curves, including realized instances. Duplicate sites are merged. Empty sites return no pieces. Cost grows quadratically with site count; start with tens of sites.

**Inputs**

- Mesh `Geometry`: Closed manifold mesh to fracture; instances are realized. Surface attributes are preserved by mesh booleans
- Points `Geometry`: Cell sites from point clouds, mesh vertices or evaluated curve points. Resample drawn strokes upstream to control density. Instances are realized
- Gap `Float`: Distance removed between adjacent cells, measured perpendicular to each bisector
- Merge Distance `Float`: Merge sites closer than this distance; Source Index refers to the resulting merged site order

**Outputs**

- Instances `Geometry`: One instance per nonempty seed cell, possibly containing disconnected mesh islands. Origins remain in source coordinates
- Piece ID `Integer`: Unique cell ID on the instance domain; equal to Source Index. IDs can have gaps when cells miss the source
- Source Index `Integer`: Merged site index on the instance domain and on faces after realizing instances
- Interior `Boolean`: Face selection for newly cut interior surfaces; evaluate after Realize Instances

### A3D_Delaunay Triangulation

**Description**

Creates a Delaunay triangulation of points in the XY plane.

**Inputs**

- Points `Geometry`: Input point positions (XY triangulation)

**Outputs**

- Geometry `Geometry`: Delaunay triangle mesh

### A3D_Edge Array

**Description**

Distributes repeated geometry along mesh edges.

**Inputs**

- Mesh `Geometry`: Geometry whose elements are iterated over
- Selection `Boolean`: Selection on the iteration domain
- Inset `Float`: Inset applied to the generated geometry
- Radius `Float`: The radius of the cylinder
- Depth `Float`: The height of the cylinder
- Vertices `Integer`: The number of vertices on the top and bottom circles
- Length `Float`: Length of each array element along the edge
- Probability `Float`: Chance that each element is generated
- Seed `Integer`: Random seed for the selection
- Instance `Geometry`: Geometry that is instanced on the points
- Pick Instance `Boolean`: Choose instances from the "Instance" input at each point instead of instancing the entire geometry
- Scale `Vector`: Scale of the instances
- Align `Boolean`: Align instances to the edge direction
- Rotation `Rotation`: Rotation applied to each instance

**Outputs**

- Mesh `Geometry`: Result of joining generated geometries from each iteration

### A3D_Expand Selection

**Description**

Grows or shrinks a selection across neighboring geometry elements.

**Inputs**

- Selection `Boolean`: Selection to expand
- Steps `Integer`: Number of steps to grow the selection
- Domain `Menu`: Domain to expand across
- Mode `Menu`: Whether the selection grows or shrinks
- Probability `Float`: Chance that each neighbor is included per step
- Seed `Integer`: Random seed

**Outputs**

- Result `Boolean`: Expanded selection

### A3D_Fit Polygon Edge Lengths

**Description**

Adjusts closed mesh loops toward target edge lengths while preserving topology, centroid, and plane.

**Inputs**

- Mesh `Geometry`: Closed edge loops, with or without n-gon faces. No shared-edge surfaces or isolated vertices
- Target Length `Float`: Positive target length evaluated on each original mesh edge, then frozen for the solve
- Iterations `Integer`: Maximum simultaneous projection steps. Stops moving once all edges meet Tolerance
- Tolerance `Float`: Maximum absolute edge-length error in mesh units for convergence

**Outputs**

- Mesh `Geometry`: Adjusted mesh with unchanged topology; other geometry components are omitted
- Edge Error `Float`: Signed final length minus the original target, on the edge domain
- Max Error `Float`: Largest absolute final edge-length error across all loops
- Valid Input `Boolean`: Nonempty mesh with degree-two vertices and positive finite initial and target lengths; does not certify target feasibility
- Converged `Boolean`: Valid input and every edge within Tolerance; false for infeasible or unfinished solves

### A3D_Inset Faces

**Description**

Insets mesh faces individually or as connected regions.

**Inputs**

- Mesh `Geometry`: Mesh to inset faces on
- Selection `Boolean`: Faces to inset
- Individual `Boolean`: Inset each face separately
- Thickness `Float`: Amount to inset by
- Depth `Float`: Offset of the inset faces along their normal
- Even Distance `Boolean`: Keep the inset distance even around corners
- Even Depth `Boolean`: Keep the depth even across angled faces

**Outputs**

- Mesh `Geometry`: Mesh with the faces inset
- Inner `Boolean`: Faces created by the inset
- Outer `Boolean`: Faces surrounding the inset faces

### A3D_Iterate Over Edges

**Description**

Processes mesh edges sequentially with a closure, carrying state between edges.

**Inputs**

- Geometry `Geometry`: Geometry to process. Must contain edges.
- Data `Bundle`: Bundle of variables that persist between edge iterations.
- Closure `Closure`: Closure to execute

**Outputs**

- Geometry `Geometry`: Geometry to process. Must contain edges.
- Data `Bundle`: Bundle of variables that persist between edge iterations.

### A3D_Linear Face Subdivision

**Description**

Splits faces into quads with linear Catmull-Clark interpolation, without smoothing the surface.

**Inputs**

- Mesh `Geometry`: Mesh to subdivide; each triangle becomes three quads and each quad becomes four per level
- Level `Integer`: Subdivision levels; zero keeps the input mesh

**Outputs**

- Mesh `Geometry`: Subdivided mesh with linearly interpolated positions; face-varying attribute handling follows Subdivision Surface

### A3D_Merge by Distance

**Description**

Welds nearby mesh vertices within geometry groups.

**Inputs**

- Mesh `Geometry`: Point cloud or mesh to merge points of
- Limit Islands `Boolean`: Only merge elements within the same island
- Group ID `Integer`: Only merge elements with the same group ID
- Position `Vector`: Position used to measure distances
- Distance `Float`: Maximum distance between elements to merge

**Outputs**

- Mesh `Geometry`: Mesh with nearby elements merged

### A3D_Mesh to Lattice

**Description**

Converts a mesh into a repeating lattice-cell structure.

**Inputs**

- Mesh `Geometry`: Mesh to convert
- Cell Type `Menu`: Type of cell to use for each lattice element
- Cell Object `Object`: Object used as the lattice cell, must be exactly 1m³
- Cell Size `Float`: Size of each lattice cell
- Interior Band Width `Float`: Width of the gradient inside of the mesh

**Outputs**

- Mesh `Geometry`: Lattice generated from the mesh

### A3D_Minimum Spanning Tree

**Description**

Finds a minimum-weight tree connecting all vertices of a connected mesh.

**Inputs**

- Mesh `Geometry`: Mesh whose edges form a connected graph, such as a triangulated mesh
- Weight `Float`: Per-edge weight to minimize. Ignored when Use Edge Length is enabled
- Use Edge Length `Boolean`: Weight each edge by its length
- Start Vertex `Integer`: Vertex the tree grows from. Only the component containing it is spanned

**Outputs**

- Mesh `Geometry`: Edges of the minimum spanning tree
- Total Weight `Float`: Sum of the weights of the tree edges

### A3D_Mirror

**Description**

Mirrors a mesh across coordinate planes relative to an origin or object.

**Inputs**

- Mesh `Geometry`: Mesh to mirror
- X `Boolean`: Mirror across the X axis
- Y `Boolean`: Mirror across the Y axis
- Z `Boolean`: Mirror across the Z axis
- Use Object `Boolean`: Mirror about an object instead of the origin
- Mirror Object `Object`: Object to mirror about

**Outputs**

- Mesh `Geometry`: Mirrored mesh

### A3D_Poke Faces

**Description**

Splits mesh faces into triangle fans around their centers.

**Inputs**

- Geometry `Geometry`: Geometry to poke faces on

**Outputs**

- Geometry `Geometry`: Geometry with faces poked

### A3D_Poke Triangle

**Description**

Splits a face into a triangle fan around a position.

**Inputs**

- Mesh `Geometry`: Mesh containing the face to poke
- Position `Vector`: Location of central vertex

**Outputs**

- Mesh `Geometry`: Mesh with the face poked

### A3D_Random Triangulate

**Description**

Triangulates a randomly selected subset of mesh faces.

**Inputs**

- Mesh `Geometry`: Mesh to triangulate
- Probability `Float`: Chance that each face is triangulated
- Seed `Integer`: Random seed

**Outputs**

- Mesh `Geometry`: Mesh with some faces triangulated

### A3D_Relax Positions

**Description**

Relaxes selected mesh or curve points toward neighbor averages while keeping unselected points fixed.

**Inputs**

- Geometry `Geometry`: Connected mesh or curve geometry to relax
- Selection `Boolean`: Movable point field, evaluated on the current geometry at every iteration
- Iterations `Integer`: Neighbor-average updates; zero leaves geometry unchanged
- Strength `Float`: Fraction of each averaging displacement to apply

**Outputs**

- Geometry `Geometry`: Relaxed geometry with unchanged topology; points outside Selection stay exactly fixed

### A3D_Split Quad

**Description**

Subdivides quad faces along a chosen direction.

**Inputs**

- Mesh `Geometry`: Mesh containing the quads to split
- Factor `Float`: How far along to split the face. 0.5 is the middle of the face
- Direction `Menu`: Relative direction to split the face

**Outputs**

- Mesh `Geometry`: Mesh with the quads split

### A3D_Triangles to Quads

**Description**

Pairs mutually chosen adjacent XY triangles into convex quads while preserving protected edges and unpaired faces.

**Inputs**

- Mesh `Geometry`: Planar XY mesh with upward-facing triangles. Other faces are retained but never paired
- Eligible Edge `Boolean`: EDGE field permitting a shared edge to be removed; false protects boundary or guide constraints
- Max Angle `Float`: Largest permitted angle at either shared-edge endpoint after pairing

**Outputs**

- Mesh `Geometry`: Unpaired faces plus rebuilt quads. Quad vertices are unwelded; weld downstream as needed. Rebuilt faces inherit leader-face data; corner data is not preserved
- Is Quad `Boolean`: True on output faces with four corners, including pre-existing quads

### A3D_UV Unwrap

**Description**

Unwraps mesh faces into UV coordinates along seam edges.

**Inputs**

- Geometry `Geometry`: Geometry to unwrap
- Selection `Boolean`: Faces to participate in the unwrap operation
- Seam `Boolean`: Edges to mark where the mesh is "cut" for the purposes of unwrapping
- Margin `Float`: Space between islands
- Fill Holes `Boolean`: Virtually fill holes in mesh before unwrapping, to better avoid overlaps and preserve symmetry
- Method `Menu`: Unwrapping algorithm
- Iterations `Integer`: Number of iterations to run the SLIM solver for
- No Flip `Boolean`: Prevents flipping UVs

**Outputs**

- Geometry `Geometry`: Geometry with the unwrapped UVs
- UV `Vector`: UV coordinates between 0 and 1 for each face corner in the selected faces

### A3D_Volumetric Fracture

**Description**

Samples a mesh volume, groups samples by seeded 4D Voronoi noise and builds a convex hull for each cell. Sharp uses a regular grid; Rounded uses random volume samples. This preserves the original volumetric fracture method: pieces approximate the source and can bridge concavities. Use Cell Fracture for explicit point sites and source-preserving boolean cuts.

**Inputs**

- Geometry `Geometry`: Mesh to sample as a volume; convex cell hulls approximate its shape
- Fracture Scale `Float`: Scale of the 4D Voronoi noise; larger magnitudes create smaller cells
- Fracture Detail `Float`: Lacunarity of the second Voronoi octave relative to the first
- Fracture Gap `Float`: Discard samples this close to a Voronoi boundary in normalized texture space. This is a noise threshold, not a uniform world-space gap
- Seed `Integer`: Seed for the Voronoi pattern; independent of the Rounded sampling seed
- Remesh Mode `Menu`: Sharp uses grid samples; Rounded uses random samples. Each retained sample cluster becomes a convex hull
- Remesh Voxel Size `Float`: Voxel size used to convert the source mesh to a volume, and the grid spacing in Sharp mode. Use a positive value
- Remesh Accuracy `Integer`: Rounded sampling density is 10^Accuracy divided by Voxel Size. Ignored in Sharp mode; increasing this by one uses ten times as many samples
- Edge Wear Seed `Integer`: Seed for random volume samples in Rounded mode. Ignored in Sharp mode; does not change the Voronoi sites

**Outputs**

- Instances `Geometry`: One convex-hull instance per retained noise cell. Small clusters can produce degenerate hulls; concave exterior details are approximated

## Geometry Queries & Topology

### A3D_Accumulate to Index

**Description**

Sums point contributions by destination index, retaining a zero-valued result for every destination.

**Inputs**

- Contributions `Geometry`: Point cloud of contribution records; each point may add to one destination
- Target Index `Integer`: Destination point index; out-of-range records are ignored
- Vector `Vector`: Vector contribution per record
- Value `Float`: Scalar contribution per record
- Count `Integer`: Number of destinations, including destinations receiving no contributions

**Outputs**

- Points `Geometry`: Count points at the origin, sorted by destination index, carrying anonymous sum fields
- Vector `Vector`: Sum of vector contributions at this destination
- Value `Float`: Sum of scalar contributions at this destination
- Contributors `Integer`: Number of accepted contribution records at this destination

### A3D_Angular Graph Adjacency 2D

**Description**

Expands mesh edges into directed rays sorted counter-clockwise around each origin vertex, with local and twin adjacency.

**Inputs**

- Graph `Geometry`: Mesh edge graph; source vertex heights are retained while angular ordering uses XY only

**Outputs**

- Rays `Geometry`: Two point records per edge, sorted by origin vertex and XY angle; zero-length edges are retained
- Edge Index `Integer`: Source undirected mesh edge index
- Origin `Integer`: Source vertex index at the start of this ray
- Target `Integer`: Source vertex index at the other end of this ray
- Direction `Vector`: Unit XY heading, or zero for a zero-length XY edge
- Length `Float`: Length of the source edge projected into XY
- Previous `Integer`: Previous ray at the same origin in counter-clockwise order, wrapping locally
- Next `Integer`: Next ray at the same origin in counter-clockwise order, wrapping locally
- Twin `Integer`: Index in Rays of the opposite directed ray belonging to the same source edge
- Degree `Integer`: Number of rays at this origin; self-loop edges contribute twice

### A3D_Boolean Grid Check

**Description**

Tests whether any boolean value is true within a rectangular grid region.

**Inputs**

- Index `Integer`: Index of the grid cell the sub-region is positioned at
- Width `Integer`: Number of columns along X; zero gives an empty region
- Height `Integer`: Number of rows along Y; zero gives an empty region
- Boolean `Boolean`: Boolean value to test
- Resolution `Integer`: Vertices per side of the Y-fast square grid

**Outputs**

- Boolean `Boolean`: Result of the test over the sub-region

### A3D_Circumcenter

**Description**

Computes the center and radius of a triangle's circumcircle in the XY plane.

**Inputs**

- A `Vector`: First triangle vertex
- B `Vector`: Second triangle vertex
- C `Vector`: Third triangle vertex
- Epsilon `Float`: Minimum absolute circumcenter determinant, 2 * cross(B - A, C - A) in XY, accepted as non-degenerate

**Outputs**

- Center `Vector`: Triangle circumcenter in XY, with Z set to zero; A projected to XY when invalid
- Radius `Float`: XY distance from A to the circumcenter; zero when invalid
- Valid `Boolean`: False for degenerate or nearly collinear triangles

### A3D_Circumcircle Test

**Description**

Evaluates a point's position relative to a triangle's circumcircle.

**Inputs**

- Test Against `Menu`: Field method for circle origins
- Position `Vector`: Point to test
- Point A `Vector`: First triangle point
- Point B `Vector`: Second triangle point
- Point C `Vector`: Third triangle point

**Outputs**

- Determinant `Float`: Sign shows whether the point is inside, on, or outside the circumcircle

### A3D_Curve Frontage

**Description**

Measures the length of polygon edges shared with a road boundary in the XY plane.

**Inputs**

- Curves `Geometry`: Polygon lot outlines to measure; Z is ignored for the measurement
- Boundary `Geometry`: Polygon curves whose edges count as roads. Avoid overlapping duplicate edges
- Min Frontage `Float`: Required total shared boundary length. A corner-only contact never qualifies
- Tolerance `Float`: XY distance tolerance for collinear edges

**Outputs**

- Curves `Geometry`: Input lot curves with frontage measurement fields
- Frontage Length `Float`: Total shared road-boundary length per lot, on the curve domain
- Has Frontage `Boolean`: True when the lot has positive road contact of at least Min Frontage

### A3D_Distance to Boundary

**Description**

Counts the shortest edge path from each vertex to the mesh boundary.

**Inputs**

- Geometry `Geometry`: Geometry to measure boundary distance on

**Outputs**

- Distance `Float`: Number of topology steps to the nearest edge

### A3D_Edge Info

**Description**

Computes an edge's direction, length, and horizontal or vertical alignment.

**Inputs**

- Edge Index `Integer`: Index of the edge to read

**Outputs**

- Horizontal `Boolean`: True if the edge is horizontal
- Vertical `Boolean`: True if the edge is vertical
- Direction `Vector`: Direction vector of the edge
- Length `Float`: Length of the edge

### A3D_Extended Vertex Neighbors

**Description**

Finds neighboring vertices and connectivity counts around a vertex.

**Inputs**

- Vertex Index `Integer`: The vertex to retrieve data from. Defaults to the vertex from the context
- Sort Index `Integer`: Which of the sorted edges to output

**Outputs**

- Vertex Index 1 `Integer`: Index of the first sorted neighboring vertex
- Vertex Index 2 `Integer`: Index of the second sorted neighboring vertex
- Vertex Count `Integer`: The number of vertices connected to this vertex with an edge, equal to the number of connected edges
- Face Count `Integer`: Number of faces that contain the vertex

### A3D_Face Corner Info

**Description**

Retrieves a corner and its position within a mesh face.

**Inputs**

- Face Index `Integer`: The face to retrieve data from. Defaults to the face from the context
- Weights `Float`: Values used to sort the face's corners. Uses indices by default
- Offset `Integer`: The number of corners to move around the face before finding the result, circling around the start of the face if necessary

**Outputs**

- Position `Vector`: Position of the resulting corner
- Corner Index `Integer`: A corner of the face, chosen by the sort index

### A3D_Face Winding Direction

**Description**

Computes each mesh face's XY winding from its ordered corners, independent of vertex index order.

**Inputs**

**Outputs**

- Sign `Float`: Face-domain XY winding: +1 counter-clockwise, -1 clockwise, zero for zero projected area. Requires mesh faces

### A3D_Inside BBox

**Description**

Tests whether a position lies inside a geometry bounding box.

**Inputs**

- Geometry `Geometry`: Geometry whose bounding box is tested
- Position `Vector`: Position to test

**Outputs**

- Inside `Boolean`: True if the position is inside the bounding box

### A3D_Inside Frustum

**Description**

Tests whether a position lies inside a camera's view frustum.

**Inputs**

- Source `Menu`: Where the camera comes from
- Camera `Object`: Camera object whose frustum is tested
- Position `Vector`: Position to sample (Default Position)
- Horizontal Padding `Float`: Amount to extend the frustum horizontally, along the camera's X axis
- Vertical Padding `Float`: Amount to extend the frustum vertically, along the camera's Y axis

**Outputs**

- In Frustum `Boolean`: Returns true if the position is inside the frustum

### A3D_Inside Frustum (Legacy)

**Description**

Tests camera-frustum containment from explicit field-of-view and render dimensions.

**Inputs**

- Use Active Camera `Boolean`: Use the active scene camera
- Culling Camera `Object`: Camera object to test against
- Horizontal Resolution `Integer`: Horizontal render resolution
- Vertical Resolution `Integer`: Vertical render resolution
- Horizontal Padding `Float`: Amount to extend the frustum horizontally
- Vertical Padding `Float`: Amount to extend the frustum vertically
- Camera FOV `Float`: Field of view of the camera
- Position `Vector`: Position to test

**Outputs**

- Inside Frustum `Boolean`: True if the position is inside the frustum

### A3D_Inside Prism

**Description**

Tests whether a position lies inside a prism defined by four reference points.

**Inputs**

- Position `Vector`: Position to test
- A `Vector`: First reference point of the prism
- B `Vector`: Second reference point of the prism
- C `Vector`: Third reference point of the prism
- D `Vector`: Fourth reference point of the prism

**Outputs**

- Boolean `Boolean`: True if the position is inside the prism

### A3D_Inside Quad Face

**Description**

Tests whether a position lies within a quad face.

**Inputs**

- Position `Vector`: Position to test
- Face Index `Integer`: Index of the quad face

**Outputs**

- Inside `Boolean`: True if the position is inside the face

### A3D_Inside Rectangle

**Description**

Tests whether a position lies inside a rectangle defined by three corners.

**Inputs**

- Position `Vector`: Position to test
- Vertex A `Vector`: First corner of the rectangle
- Vertex B `Vector`: Second corner of the rectangle
- Vertex C `Vector`: Third corner of the rectangle

**Outputs**

- Boolean `Boolean`: True if the position is inside the rectangle

### A3D_Largest Island

**Description**

Selects the largest connected mesh island.

**Inputs**

**Outputs**

- Boolean `Boolean`: Is the largest mesh island

### A3D_Largest Rectangle

**Description**

Approximates the largest rotated rectangle that fits inside a closed XY outline, including holes.

**Inputs**

- Curve `Geometry`: Closed curve(s), planar in the XY plane. Smooth curves are evaluated first, so a low resolution keeps this fast
- Position Samples `Integer`: Candidate centres per axis in the first pass, laid out over the curve's bounding box
- Angle Samples `Integer`: Candidate rotations in the first pass, spread over 90 degrees
- Aspect Samples `Integer`: Candidate width/height ratios in the first pass
- Max Aspect Ratio `Float`: Most elongated rectangle considered, as long side / short side. 1 only searches squares
- Refine Steps `Integer`: Extra passes that shrink the search window around the best candidate so far. Each pass tightens the result

**Outputs**

- Rectangle `Geometry`: The rectangle as a cyclic 4-point curve. Zero sized when no rectangle fits
- Area `Float`: Area of the rectangle
- Width `Float`: Length of the rectangle along its local X axis
- Height `Float`: Length of the rectangle along its local Y axis
- Center `Vector`: Centre of the rectangle. Z is the middle of the curve's bounding box
- Angle `Float`: Rotation of the rectangle around Z

### A3D_Line Intersect

**Description**

Tests whether two line segments intersect.

**Inputs**

- Edge A Position 1 `Vector`: First endpoint of edge A
- Edge A Position 2 `Vector`: Second endpoint of edge A
- Edge B Position 1 `Vector`: First endpoint of edge B
- Edge B Position 2 `Vector`: Second endpoint of edge B

**Outputs**

- Intersect `Boolean`: True if the two segments intersect

### A3D_Line Intersect Point

**Description**

Computes the intersection position of two intersecting line segments.

**Inputs**

- Edge A Position 1 `Vector`: First endpoint of edge A
- Edge A Position 2 `Vector`: Second endpoint of edge A
- Edge B Position 1 `Vector`: First endpoint of edge B
- Edge B Position 2 `Vector`: Second endpoint of edge B

**Outputs**

- Intersection Point `Vector`: Point where the two segments intersect

### A3D_Line-Line Intersection

**Description**

Tests two line segments for intersection and computes their intersection position.

**Inputs**

- Edge A Position 1 `Vector`: First endpoint of edge A
- Edge A Position 2 `Vector`: Second endpoint of edge A
- Edge B Position 1 `Vector`: First endpoint of edge B
- Edge B Position 2 `Vector`: Second endpoint of edge B

**Outputs**

- Intersects `Boolean`: True if the two segments intersect
- Intersection Position `Vector`: Point where the two segments intersect

### A3D_Linked Cycle Info

**Description**

Labels and ranks disjoint successor-index cycles by pointer doubling, without welding their points.

**Inputs**

- Points `Geometry`: One mesh or point-cloud component; point order and topology are retained
- Next Index `Integer`: Point-domain successor indices defining a permutation: disjoint directed cycles
- Seed ID `Integer`: Unique nonnegative point labels; the minimum label chooses each cycle's root

**Outputs**

- Points `Geometry`: Input geometry carrying anonymous Cycle ID, Rank and Size fields; internal attributes are removed
- Cycle ID `Integer`: Smallest Seed ID on the cycle; -1 for invalid input
- Rank `Integer`: Number of successor steps to the root, with root rank zero; -1 for invalid input
- Size `Integer`: Number of points in this cycle; zero for invalid input
- Valid `Boolean`: Nonempty input, in-range successor permutation, and unique nonnegative Seed IDs

### A3D_Mesh Boundary

**Description**

Selects mesh edges that belong to exactly one face.

**Inputs**

**Outputs**

- Is Edge Boundary `Boolean`: Selection of edges that are part of the boundary of a mesh surface

### A3D_N Nearest Neighbors

**Description**

Finds each point's nearest neighbors and stores their indices and positions as named attributes.

**Inputs**

- Points `Geometry`: Points to find neighbors for
- Neighbors `Integer`: Number of nearest neighbors to find

**Outputs**

- Points `Geometry`: Points with neighbor connections

### A3D_Nearest Point Info

**Description**

Samples the nearest point and its spatial relationship to a position.

**Inputs**

- Position `Vector`: Position to sample from
- Group ID `Integer`: Splits the geometry into groups which can be sampled individually

**Outputs**

- Index `Integer`: Index of Nearest
- Radius `Float`: 'radius' attribute of Nearest
- Distance `Float`: Distance to Nearest
- Direction `Vector`: Normalized direction towards Nearest
- Offset `Vector`: Offset between current and Nearest

### A3D_Neighbors of Vertex

**Description**

Retrieves connected neighboring vertices in weighted order.

**Inputs**

- Vertex Index `Integer`: The vertex to retrieve data from. Defaults to the vertex from the context
- Weights `Float`: Values used to sort the edges connected to the vertex. Uses indices by default
- Sort Index `Integer`: Which of the sorted edges to output. Negative indexing is supported

**Outputs**

- Other Vertex `Integer`: Index of the selected neighboring vertex
- Total `Integer`: Number of vertices connected to this vertex

### A3D_Octree

**Description**

Organizes a point cloud into a hierarchical subdivision of cubic cells.

**Inputs**

- Points `Geometry`: Points to subdivide
- Iterations `Integer`: Number of subdivision levels
- Min `Vector`: Minimum corner of the bounds
- Max `Vector`: Maximum corner of the bounds

**Outputs**

- Geometry `Geometry`: Generated octree geometry

### A3D_Opposite Corner of Triangle Adjacent to Edge

**Description**

Finds the opposite vertex of a triangle adjoining an edge.

**Inputs**

- Edge Index `Integer`: The edge to retrieve data from. Defaults to the edge from the context
- Weights `Float`: Values that sort the corners attached to the edge
- Sort Index `Integer`: Which of the sorted corners to output. Negative indexing is supported

**Outputs**

- Vertex Index `Integer`: The vertex the corner is attached to

### A3D_Oriented Bounds 2D

**Description**

Finds the minimum-area rotated bounding rectangle of curves or meshes in the XY plane.

**Inputs**

- Geometry `Geometry`: Planar polygon curves or mesh outlines. Z is ignored

**Outputs**

- Axis U `Vector`: Unit direction of the rectangle's first side
- Axis V `Vector`: Perpendicular unit direction, forming a right-handed XY basis
- Size U `Float`: Rectangle length along Axis U
- Size V `Float`: Rectangle length along Axis V

### A3D_Polygon Metrics 2D

**Description**

Measures signed area, centroid and winding independently on each cyclic polygon curve in XY.

**Inputs**

- Position `Vector`: Point-domain polygon coordinates. Z is ignored; smooth curves must be evaluated to poly splines first
- Area Epsilon `Float`: Polygons with absolute area at or below this threshold are invalid

**Outputs**

- Signed Area `Float`: Curve-domain signed XY area: positive counter-clockwise, negative clockwise. Zero for open curves
- Area `Float`: Absolute Signed Area, per curve. Nested loops are measured independently rather than subtracting holes
- Centroid `Vector`: Area centroid at Z = 0; mean point position in XY for invalid polygons
- Winding `Float`: Curve-domain orientation: +1 counter-clockwise, -1 clockwise, zero when invalid
- Valid `Boolean`: Cyclic spline with at least three points and area greater than Area Epsilon; does not certify simplicity or absence of self-intersections

### A3D_Quad Corners

**Description**

Retrieves the four corner positions of a quad face.

**Inputs**

- Face Index `Integer`: The face to retrieve data from. Defaults to the face from the context
- Offset `Integer`: Number of corners to rotate the corner order by

**Outputs**

- Corner A `Vector`: Position of the first corner
- Corner B `Vector`: Position of the second corner
- Corner C `Vector`: Position of the third corner
- Corner D `Vector`: Position of the fourth corner

### A3D_Tetrahedron Volume

**Description**

Computes the signed volume of a tetrahedron defined by four vertices.

**Inputs**

- Vertex A `Vector`: First vertex of the tetrahedron
- Vertex B `Vector`: Second vertex of the tetrahedron
- Vertex C `Vector`: Third vertex of the tetrahedron
- Vertex D `Vector`: Fourth vertex of the tetrahedron

**Outputs**

- Volume `Float`: Signed volume of the tetrahedron

### A3D_Volume of Mesh

**Description**

Computes the enclosed volume of a mesh.

**Inputs**

- Mesh `Geometry`: Mesh to measure

**Outputs**

- Volume `Float`: Volume enclosed by the mesh

## Curves & Surface Operations

### A3D_2D Quad Fill

**Description**

Fills evenly resampled closed XY outlines with an all-quad mesh that follows the boundary.

**Inputs**

- Curve `Geometry`: Closed curves to fill, already resampled to an even point spacing (e.g. with A3D_Resample Curve Sharp). Output quads are half that spacing
- Border Rows `Integer`: Rows of transition points between the outline and the interior grid
- Relax Iterations `Integer`: Smoothing iterations applied to the interior vertices

**Outputs**

- Mesh `Geometry`: Quad mesh filling the curves

### A3D_Adaptive Quad Fill

**Description**

Fills closed XY outlines with an adaptive mesh of square cells that grow larger toward the interior.

**Inputs**

- Curve `Geometry`: Closed curves to fill. Filled meshes (e.g. converted text) also work: their open edges are used as the outline. Holes are filled even-odd like Fill Curve
- Cell Size `Float`: Size of the smallest squares, used along the outline
- Levels `Integer`: How many times the squares may double in size towards the inside. The largest squares are Cell Size x 2^Levels
- Grading `Float`: Extra squares of each size before the next size up, measured in squares of that size. 0 gives the fewest squares; larger values give smoother size changes
- Fit Outline `Boolean`: Fill the gap between the squares and the curve with a band of quads and triangles. Off leaves a staircase of whole squares whose centres are inside the shape
- Sharp Angle `Float`: With Fit Outline, outline points that turn by more than this angle are kept as band vertices so corners stay sharp

**Outputs**

- Mesh `Geometry`: Quad-dominant mesh filling the curves, at Z = 0 with upward normals
- Level `Integer`: Face size level: 0 for the smallest squares and the outline band, n for squares of Cell Size x 2^n. Transition faces take their cell's level
- Square `Boolean`: True on whole quadtree squares, false on transition faces and the outline band

### A3D_Catenary Curve

**Description**

Shapes a curve into a hanging-chain profile.

**Inputs**

- Curve `Geometry`: Curve to relax into a catenary shape
- Selection `Boolean`: Control points to affect
- Stiffness `Float`: How rigid the hanging shape is

**Outputs**

- Curve `Geometry`: Curve with a catenary shape

### A3D_Collect Planar Outlines

**Description**

Collects curves and open mesh edges into XY outlines, with optional curve evaluation and polygon conversion.

**Inputs**

- Geometry `Geometry`: Curves, meshes and instances. Mesh edges with fewer than two faces are included; isolated points are ignored
- Evaluate Curves `Boolean`: Resample smooth curves to evaluated points before flattening
- Polygonize Curves `Boolean`: Convert curves through an edge mesh to poly splines, matching planar boolean preparation. Evaluates smooth curves and may change attributes

**Outputs**

- Curves `Geometry`: Collected curves at Z = 0. Open inputs remain open; no closing, welding, winding correction or hole classification is performed
- Edges `Geometry`: The collected outlines converted to an edge mesh at Z = 0

### A3D_Conform To Surface

**Description**

Snaps mesh vertices onto a target surface.

**Inputs**

- Mesh `Geometry`: Mesh to snap
- Selection `Boolean`: Vertices to snap
- Surface Mesh `Geometry`: Surface to snap to
- Snapping Distance `Float`: Maximum distance to search for the surface
- Surface Offset `Float`: Offset from the surface after snapping

**Outputs**

- Mesh `Geometry`: Mesh with vertices snapped to the surface

### A3D_Deform To UV Surface

**Description**

Maps a mesh from the unit XY region onto a target surface through its UV coordinates.

**Inputs**

- Mesh `Geometry`: Surface to deform
- Transfer Surface `Object`: Surface to transfer to
- Transfer Map `String`: Name of the UV transfer map to use
- Debug `Boolean`: Show UV Space Geometry
- Height `Float`: Height of instance outward from surface

**Outputs**

- Mesh `Geometry`: Mesh deformed onto the target surface

### A3D_Direction On Surface

**Description**

Projects a direction onto a surface's tangent plane.

**Inputs**

- Direction `Vector`: Direction to project
- Normal `Vector`: Surface normal

**Outputs**

- Vector `Vector`: Direction projected onto the surface tangent plane

### A3D_Grow on Surface

**Description**

Grows a point path that follows a surface.

**Inputs**

- Points `Geometry`: Starting points of the paths
- Geometry `Geometry`: Surface to grow across
- Start Direction `Vector`: Initial direction of the particles
- Rotation Angle `Float`: How much the particle can turn each step
- Step Size `Float`: Distance particle travels in one frame
- Surface Offset `Float`: Offset to keep particle from clipping through surface

**Outputs**

- Geometry `Geometry`: Grown path geometry

### A3D_Guided 2D Quad Fill

**Description**

Fills evenly resampled closed XY outlines with an all-quad mesh whose edges follow interior guide curves.

**Inputs**

- Boundary Curve `Geometry`: Closed boundary curves to fill, already resampled to an even point spacing (e.g. with A3D_Resample Curve Sharp). Output quads are half that spacing
- Guide Curve `Geometry`: Curves (or mesh edges) the quads must follow. Resampled to the boundary spacing with sharp corners kept and clipped to the boundary
- Border Rows `Integer`: Rows of transition points between the boundary and the interior grid
- Guide Rows `Integer`: Rows of points aligned with the guide on each side of it before the interior grid takes over. This is the guide's influence width in cells
- Relax Iterations `Integer`: Smoothing iterations applied to vertices that are on neither the boundary nor a guide

**Outputs**

- Mesh `Geometry`: Quad mesh filling the boundary and following the guides
- Guide Edge `Boolean`: True on edges lying on a guide curve. Also stored as the 'guide_edge' edge attribute

### A3D_Make Curve Acyclic

**Description**

Opens a closed curve while preserving its shape.

**Inputs**

- Curve `Geometry`: Curve to open

**Outputs**

- Curve `Geometry`: Curve with cyclic splines made acyclic

### A3D_N-fold Orientation Field

**Description**

Smooths tangent directions on mesh faces as an N-fold rotationally symmetric orientation field, with fixed point constraints.

**Inputs**

- Mesh `Geometry`: Surface mesh. Directions propagate over face edges; loose edges and isolated points do not contribute
- Direction `Vector`: Initial direction on each point, projected into its tangent plane
- Fixed `Boolean`: Keep the initial tangent direction at these points
- Symmetry `Integer`: Number of equivalent directions in one full turn
- Iterations `Integer`: Number of parallel neighbor-smoothing iterations

**Outputs**

- Mesh `Geometry`: Input mesh carrying the output orientation field
- Direction `Vector`: Unit tangent direction representing the N-fold orientation; zero where the normal is invalid
- Valid `Boolean`: The point has a nonzero surface normal

### A3D_Pack Curves

**Description**

Packs curves across a target surface through cost-driven path growth.

**Inputs**

- Geometry `Geometry`: Geometry to pack curves onto
- Selection `Boolean`: Parts of the geometry to pack curves onto
- Base Path Cost `Float`: Starting cost of each path
- Path Cost Increment `Float`: Cost added per step along a path
- Vertex Group `String`: Name of the vertex group that limits the packing
- Max Curves `Integer`: Maximum number of curves to generate
- Seed `Integer`: Random seed
- Panel `Boolean`: Restrict packing to the target panel
- Target Position `Vector`: Position the curves are packed toward

**Outputs**

- Curve `Geometry`: Packed curves

### A3D_Pipe

**Description**

Builds pipes along curves or mesh edges, with filleted bends, an optional inner wall, caps, separate collars and a UV map. Junctions use Manifold booleans on closed pipe solids: union the outside, union the bores, then subtract for connected interiors. All overlaps are intended connections. Individual sweeps must not self-intersect. Cut faces retain the uncut sweep's corner normals for smooth walls and crisp junction seams, including bends and tapered radii. Boolean cuts interpolate per-run UVs, not a continuous junction unwrap. Numerically short connected edges are collapsed at 1e-5 times the smallest outer radius; separate surfaces are never welded by this cleanup. The original Boolean topology is retained if collapsing edges would leave an empty or non-manifold shell, so difficult intersections can retain slivers. Coplanar sheets and negligible fragments are removed with radius-relative volume tolerances (1e-6 * area * radius and 1e-8 * radius cubed, applied to triple volume). Junctions Valid checks a nonempty shell with two faces per edge before optional free-end cap removal; it does not detect self-intersections. Collars remain separate closed shells when Merge is enabled.

**Inputs**

- Geometry `Geometry`: Curves, or a mesh whose edges are the pipe paths. Meshes split into separate runs at vertices with more than two edges
- Radius `Float`: Point field of the outer pipe radius, evaluated on the filleted path
- Resolution `Integer`: Number of vertices around the pipe
- Fill Caps `Boolean`: Close open pipe ends. Ends that meet another pipe's end are left open
- Junctions `Boolean`: Boolean-union all intersecting pipes and subtract the combined bores for connected hollow interiors. Individual sweeps must not self-intersect. Collars stay separate. Slower and changes topology; boolean seams are joined independently of Merge. Per-run UVs are interpolated at cuts
- Shade Smooth `Boolean`: Use the uncut sweep's corner normals for smooth walls, including bends and tapers. Junction seams and cap rims stay sharp; cuts interpolate the source normals
- Fillet Radius `Float`: Point field of the bend radius at the input's corners. 0 keeps sharp corners
- Fillet Segments `Integer`: Points added along each bend
- Limit Fillet `Boolean`: Shrink bends that would overlap their neighbours
- Inner Wall `Boolean`: Make the pipe hollow with an inside wall whose normals face inwards; caps become rings
- Wall Thickness `Float`: Point field of the distance between the outer and inner walls
- Merge `Boolean`: Weld coincident vertices into watertight shells: the pipe's walls, caps and touching runs, and each collar. Collars are not welded to the pipe
- Merge Distance `Float`: Vertices closer than this are welded
- Collars `Boolean`: Add collars at input joints, both ends of bends and flush with free ends. With Junctions enabled, shared branch endpoints do not spawn collars
- Collar Length `Float`: Length of each collar along the pipe
- Collar Thickness `Float`: How far collars stand out from the pipe surface
- Collar Spacing `Float`: Also split straight runs into equal segments about this long, with a collar at each split. 0 adds collars only at joints
- UV Mode `Menu`: Factor: U and V run 0 to 1 around and along each pipe. Length: U and V are in scene units
- UV Map `String`: Name of the face-corner UV attribute to store. Leave empty to only output the field

**Outputs**

- Mesh `Geometry`: Pipe mesh
- UV Map `Vector`: Face-corner field of the UV coordinates
- Inner Wall `Boolean`: Face field: faces of the inner wall
- Caps `Boolean`: Face field: cap and cap ring faces
- Collars `Boolean`: Face field: collar faces
- Junctions Valid `Boolean`: True when junctions are disabled or the boolean pipe shell is nonempty with two faces per edge before optional end-cap removal. False indicates degenerate geometry or a boolean failure. Does not test self-intersections or collar geometry

### A3D_Planarize Polygons

**Description**

Flattens horizontal polygon outlines and records one elevation reference point per curve. Restore height by source index, never by spatial proximity.

**Inputs**

- Geometry `Geometry`: Horizontal curves or mesh boundaries, optionally instanced. Each outline must have constant Z. Curves precede mesh outlines; holes remain separate outlines

**Outputs**

- Curves `Geometry`: Outlines flattened to Z = 0, in the same order as Height Reference points. Mesh edges with fewer than two faces are collected
- Height Reference `Geometry`: One point per collected curve in curve order. Position Z is the original first control point height; XY is zero. Sample by source curve index, not nearest position. Empty input produces no points

### A3D_Project To Plane

**Description**

Projects a position onto a plane.

**Inputs**

- Position `Vector`: Position to project
- Origin `Vector`: Origin of the plane
- Plane Normal `Vector`: Normal of any length; a zero normal leaves Position unchanged

**Outputs**

- Vector `Vector`: Position projected onto the plane

### A3D_Quad Tangent

**Description**

Computes the tangent vector of a quad face.

**Inputs**

- Face Index `Integer`: The face to retrieve data from. Defaults to the face from the context

**Outputs**

- Tangent `Vector`: Vector pointing along the longest axis of the face

### A3D_Resample Curve Sharp

**Description**

Resamples curves to approximately even spacing while preserving sharp corners and endpoints.

**Inputs**

- Curve `Geometry`: Curves to resample
- Length `Float`: Target distance between resampled points
- Sharp Angle `Float`: Points where the curve turns by more than this angle are kept as corners
- Tolerance `Float`: How much shorter than Length a segment may be. 0 never goes below Length, positive values allow denser sampling, negative values force sparser sampling

**Outputs**

- Curve `Geometry`: Resampled poly curves

### A3D_Roll Curve

**Description**

Curls a curve into a rolled shape.

**Inputs**

- Curve `Geometry`: Curve to roll
- Factor `Float`: Amount of roll applied
- Tightness `Float`: How tightly the roll follows the curve
- Roll Vector `Menu`: How the vector to roll about is chosen
- Free `Vector`: Roll direction used when the roll vector is free
- Flip `Boolean`: Flip the roll direction

**Outputs**

- Curve `Geometry`: Rolled curve

### A3D_Smooth Curve

**Description**

Smooths curve control points through repeated resampling and averaging.

**Inputs**

- Curve `Geometry`: Curve to smooth
- Iterations `Integer`: Number of smoothing iterations
- Mode `Menu`: How to specify the amount of samples
- Count `Integer`: Number of segments to resample to
- Length `Float`: Segment length to resample to

**Outputs**

- Curve `Geometry`: Smoothed curve

### A3D_Surface Gradient

**Description**

Computes the scalar-field gradient on triangle faces, averaged onto points without discarding its magnitude.

**Inputs**

- Value `Float`: Point-domain scalar field on a triangulated mesh; triangulate n-gons first

**Outputs**

- Vector `Vector`: Point-domain average of incident triangle gradients; magnitude is change in Value per mesh unit
- Direction `Vector`: Normalized Vector, pointing toward increasing Value; zero where the averaged gradient is zero

### A3D_Surface Normal

**Description**

Samples a mesh's surface normal at a position.

**Inputs**

- Mesh `Geometry`: Mesh to sample
- Group ID `Integer`: Splits the faces of the input mesh into groups which can be sampled individually
- Sample Position `Vector`: Position to sample the normal at
- Sample Group ID `Integer`: Group to sample from

**Outputs**

- Normal `Vector`: Surface normal at the sample position
- Is Valid `Boolean`: Whether the sampling was successful. It can fail when the sampled group is empty

### A3D_Sweep Curve

**Description**

Sweeps a changing profile along a curve to create a lofted mesh.

**Inputs**

- Curve `Geometry`: Path curve to sweep along
- Sweep Resolution `Integer`: Number of samples along the path
- Start Profile `Geometry`: Profile curve at the start of the path
- End Profile `Geometry`: Profile curve at the end of the path
- Profile Resolution `Integer`: Number of points on the profile

**Outputs**

- Mesh `Geometry`: Swept mesh

### A3D_Tangent Frame Transport

**Description**

Transports a tangent vector between surface normals by the shortest rotation. Opposite normals use a deterministic, but non-unique, half turn.

**Inputs**

- Vector `Vector`: Vector to transport; its component along Source Normal is removed
- Source Normal `Vector`: Normal of the source tangent plane
- Target Normal `Vector`: Normal of the destination tangent plane

**Outputs**

- Vector `Vector`: Transported tangent vector, preserving the length of the source-plane projection; zero if either normal is invalid
- Valid `Boolean`: Both input normals have nonzero length
- Ambiguous `Boolean`: The normals are opposite, so the half-turn axis is not unique

### A3D_UV Mapped Strip

**Description**

Sweeps a profile along a curve to create a UV-mapped strip.

**Inputs**

- Curve `Geometry`: Curve the strip follows
- Profile Curve `Geometry`: Cross-section of the strip
- Scale `Float`: Scale of the profile at each point
- Tilt `Float`: Rotation of the profile around the curve
- UV Map `String`: Name of the UV map to store
- UV Method `Menu`: How UV coordinates are generated
- Swap UV Channels `Boolean`: Swap the U and V channels
- Align To Active Camera `Boolean`: Turn the strip to face the active camera
- Fill Caps `Boolean`: If the profile spline is cyclic, fill the ends of the generated mesh with N-gons

**Outputs**

- Mesh `Geometry`: Generated strip mesh
- UVMap `Vector`: Generated UV coordinates

## Fields, Attributes & Grids

### A3D_Coordinate of Grid Index

**Description**

Converts a flat square-grid index into coordinates with Y varying fastest, matching Blender Grid.

**Inputs**

- Resolution `Integer`: Vertices per side of the square grid; Y varies fastest
- Index `Integer`: Flat index into the grid

**Outputs**

- X `Integer`: X coordinate in the grid
- Y `Integer`: Y coordinate in the grid

### A3D_Coordinate of Lattice Index

**Description**

Converts a flat lattice index into three-dimensional coordinates, with X varying fastest.

**Inputs**

- Size X `Integer`: Number of lattice points along X
- Size Y `Integer`: Number of lattice points along Y
- Index `Integer`: Flat index into the lattice

**Outputs**

- X `Integer`: X coordinate in the lattice
- Y `Integer`: Y coordinate in the lattice
- Z `Integer`: Z coordinate in the lattice

### A3D_Domain Index

**Description**

Returns element indices evaluated on a geometry domain.

**Inputs**

- Domain `Menu`: Domain to evaluate Index Field on

**Outputs**

- Index `Integer`: Index of the selected Domain type.

### A3D_Field Argmin Argmax

**Description**

Finds a field minimum or maximum and its lowest selected index, with deterministic ties and explicit empty-selection handling.

**Inputs**

- Geometry `Geometry`: One geometry component containing the requested domain; instances are not realized
- Value `Float`: Field to minimize or maximize on the chosen domain. Nonfinite values are ignored
- Selection `Boolean`: Eligible elements on the chosen domain
- Domain `Menu`: Domain on which Value and Selection are evaluated
- Mode `Menu`: Find the Minimum or Maximum selected finite value
- Tie Tolerance `Float`: Lowest index within this absolute distance of the true extremum wins; Value remains the true extremum

**Outputs**

- Index `Integer`: Lowest eligible index within Tie Tolerance of the extremum; -1 when Found is false
- Value `Float`: True selected minimum or maximum, or zero when Found is false. With nonzero Tie Tolerance, the winning index's value may differ
- Found `Boolean`: At least one finite selected value exists on the requested domain

### A3D_Gaussian Curvature

**Description**

Estimates Gaussian curvature at mesh vertices from the angles of incident faces.

**Inputs**

**Outputs**

- Curvature `Float`: Gaussian curvature at each vertex

### A3D_Grid Float Neighbors 2D

**Description**

Samples a 3-by-3 neighborhood of float values on a two-dimensional grid.

**Inputs**

- Resolution `Integer`: Vertices per side of a square Y-fast Blender grid
- Value `Float`: Point-domain field to sample at the eight neighboring grid vertices
- Index `Integer`: Index of the center cell

**Outputs**

- Row 1 `Float`: Offset (-1, 1) from the center; zero outside the square grid
- Row 2 `Float`: Offset (-1, 0) from the center; zero outside the square grid
- Row 3 `Float`: Offset (-1, -1) from the center; zero outside the square grid
- Row 1 `Float`: Offset (0, 1) from the center; zero outside the square grid
- Row 3 `Float`: Offset (0, -1) from the center; zero outside the square grid
- Row 1 `Float`: Offset (1, 1) from the center; zero outside the square grid
- Row 2 `Float`: Offset (1, 0) from the center; zero outside the square grid
- Row 3 `Float`: Offset (1, -1) from the center; zero outside the square grid

### A3D_Grid Integer Neighbors 2D

**Description**

Samples a 3-by-3 neighborhood of integer values on a two-dimensional grid.

**Inputs**

- Resolution `Integer`: Vertices per side of a square Y-fast Blender grid
- Value `Integer`: Point-domain field to sample at the eight neighboring grid vertices
- Index `Integer`: Index of the center cell

**Outputs**

- Row 1 `Integer`: Offset (-1, 1) from the center; zero outside the square grid
- Row 2 `Integer`: Offset (-1, 0) from the center; zero outside the square grid
- Row 3 `Integer`: Offset (-1, -1) from the center; zero outside the square grid
- Row 1 `Integer`: Offset (0, 1) from the center; zero outside the square grid
- Row 3 `Integer`: Offset (0, -1) from the center; zero outside the square grid
- Row 1 `Integer`: Offset (1, 1) from the center; zero outside the square grid
- Row 2 `Integer`: Offset (1, 0) from the center; zero outside the square grid
- Row 3 `Integer`: Offset (1, -1) from the center; zero outside the square grid

### A3D_Grid Laplacian 2D

**Description**

Computes the discrete Laplacian of a field across grid-connected edges.

**Inputs**

- Value `Float`: Value field to take the Laplacian of

**Outputs**

- Value `Float`: Laplacian of the value field

### A3D_Grid Selection Kernel 2D

**Description**

Selects a rectangular region of a two-dimensional grid.

**Inputs**

- Resolution `Integer`: Vertices per side of the Y-fast square grid
- Index `Integer`: Index of the grid cell the kernel is positioned at
- Width `Integer`: Width of the kernel in cells
- Height `Integer`: Height of the kernel in cells

**Outputs**

- Boolean `Boolean`: True for cells inside the kernel

### A3D_Grid Vector Neighbors 2D

**Description**

Samples a 3-by-3 neighborhood of vectors on a two-dimensional grid.

**Inputs**

- Resolution `Integer`: Vertices per side of a square Y-fast Blender grid
- Value `Vector`: Point-domain field to sample at the eight neighboring grid vertices
- Index `Integer`: Index of the center cell

**Outputs**

- Row 1 `Vector`: Offset (-1, 1) from the center; zero outside the square grid
- Row 2 `Vector`: Offset (-1, 0) from the center; zero outside the square grid
- Row 3 `Vector`: Offset (-1, -1) from the center; zero outside the square grid
- Row 1 `Vector`: Offset (0, 1) from the center; zero outside the square grid
- Row 3 `Vector`: Offset (0, -1) from the center; zero outside the square grid
- Row 1 `Vector`: Offset (1, 1) from the center; zero outside the square grid
- Row 2 `Vector`: Offset (1, 0) from the center; zero outside the square grid
- Row 3 `Vector`: Offset (1, -1) from the center; zero outside the square grid

### A3D_Harmonic Field

**Description**

Diffuses a scalar field across a mesh between source and sink points.

**Inputs**

- Mesh `Geometry`: Mesh to propagate the value across
- Starting Value `Float`: Value assigned at the sources
- Iterations `Integer`: Number of propagation iterations
- Sinks `Boolean`: Points the value flows toward
- Sources `Boolean`: Points the value flows from

**Outputs**

- Mesh `Geometry`: Mesh with the propagated value
- Gradient `Float`: Gradient of the propagated field

### A3D_Index of Grid Coordinate

**Description**

Converts square-grid coordinates into a flat index with Y varying fastest, matching Blender Grid.

**Inputs**

- Resolution `Integer`: Vertices per side of the square grid; Y varies fastest
- X `Integer`: X coordinate in the grid
- Y `Integer`: Y coordinate in the grid

**Outputs**

- Index `Integer`: Flat index of the coordinate
- In Bounds `Boolean`: True if the coordinate is inside the grid

### A3D_Index of Lattice Coordinate

**Description**

Converts three-dimensional lattice coordinates into a flat index, with X varying fastest.

**Inputs**

- Size X `Integer`: Number of lattice points along X
- Size Y `Integer`: Number of lattice points along Y
- Size Z `Integer`: Number of lattice points along Z
- X `Integer`: X coordinate in the lattice
- Y `Integer`: Y coordinate in the lattice
- Z `Integer`: Z coordinate in the lattice

**Outputs**

- Index `Integer`: Flat index of the coordinate
- In Bounds `Boolean`: True if the coordinate is inside the lattice

### A3D_Laplacian

**Description**

Returns the discrete smoothing residual Blur(Value, Iterations) minus Value for float, integer and vector fields.

**Inputs**

- Value `Float`: Float value to blur
- Integer `Integer`: Integer value to blur
- Vector `Vector`: Vector value to blur
- Iterations `Integer`: How many times to blur the values for all elements

**Outputs**

- Value `Float`: Blurred float minus original float; zero for a constant field or zero iterations
- Integer `Integer`: Blurred integer minus original integer, using integer blur rounding
- Vector `Vector`: Blurred vector minus original vector; zero for a constant field or zero iterations

### A3D_Looping Coordinates

**Description**

Generates seamlessly repeating coordinates for periodic animation.

**Inputs**

- Loop Duration `Integer`: Number of frames in one loop

**Outputs**

- XYZ `Vector`: Looping XYZ coordinates
- W `Float`: Looping W coordinate

### A3D_Normalize Field

**Description**

Remaps a float field to the zero-to-one range using its domain-wide bounds.

**Inputs**

- Value `Float`: The values the minimum and maximum will be calculated from
- Group ID `Integer`: An index used to group values together for multiple separate operations

**Outputs**

- Normalized Value `Float`: Value remapped to the 0-1 range

### A3D_Position Components

**Description**

Separates the current position into X, Y, and Z components.

**Inputs**

**Outputs**

- X `Float`: X component of the position
- Y `Float`: Y component of the position
- Z `Float`: Z component of the position

### A3D_Seam Distance

**Description**

Computes each point's distance to the nearest UV seam.

**Inputs**

- Mesh `Geometry`: Mesh to measure the seam distance on
- UVMap `String`: Name of the UV map to read seams from
- Seam Attribute `String`: Name of the attribute marking seam edges

**Outputs**

- Mesh `Geometry`: Mesh after the seam distance calculation
- Distance `Float`: Distance to the nearest UV seam

### A3D_Set Position by Attribute

**Description**

Sets mesh vertex positions from a named vector attribute.

**Inputs**

- Mesh `Geometry`: Mesh whose point positions are replaced
- Attribute `String`: Name of the vector attribute to use as positions

**Outputs**

- Geometry `Geometry`: Geometry with positions set from the attribute

## Instances & Geometry Organization

### A3D_Instance Info

**Description**

Computes the bounds and origin of the current instance.

**Inputs**

**Outputs**

- Min `Vector`: Minimum corner of the instance bounds
- Max `Vector`: Maximum corner of the instance bounds
- Origin `Vector`: Origin of the instance

### A3D_Instance Info (Legacy)

**Description**

Computes instance bounds and origins from explicitly supplied instances.

**Inputs**

- Instances `Geometry`: Instances to read the bounds from

**Outputs**

- Min `Vector`: Minimum corner of the instance bounds
- Max `Vector`: Maximum corner of the instance bounds
- Origin `Vector`: Origin of the instance

### A3D_Instance Matrix

**Description**

Fits instances to quad faces using their corner directions and surface normals.

**Inputs**

- Mesh `Geometry`: Mesh the instances are placed on
- Instance `Geometry`: Geometry to instance
- Depth `Float`: Depth of the instances
- Selection `Boolean`: Elements to place instances on
- Instance Index `Integer`: Index of the instance used for each point. This is only used when Pick Instances is on. By default the point index is used
- Pick Instance `Boolean`: Choose instances from the "Instance" input at each point instead of instancing the entire geometry

**Outputs**

- Instances `Geometry`: Generated instances

### A3D_Instance on Faces

**Description**

Places instances on mesh faces.

**Inputs**

- Mesh `Geometry`: Mesh whose faces receive instances
- Selection `Boolean`: Faces to place instances on
- Instance `Geometry`: Geometry that is instanced on the faces
- Pick Instance `Boolean`: Choose instances from the "Instance" input at each face instead of instancing the entire geometry
- Instance Index `Integer`: Index of the instance used for each face. This is only used when Pick Instance is on. By default the face index is used

**Outputs**

- Instances `Geometry`: Generated instances

### A3D_Split to Instances

**Description**

Separates geometry groups into instances with independent pivots.

**Inputs**

- Pivot Point `Menu`: Pivot point of each instance
- Domain `Menu`: Domain to split
- Geometry `Geometry`: Geometry to split into instances
- Selection `Boolean`: Elements to include
- Group ID `Integer`: Elements with the same ID go into the same instance

**Outputs**

- Instances `Geometry`: Generated instances
- Group ID `Integer`: Group ID of each instance

### A3D_Split to Instances_Edge

**Description**

Separates groups of mesh edges into instances with independent pivots.

**Inputs**

- Pivot Point Type `Integer`: Pivot: 0 element-position average, 1 bounding-box center, 2 world origin
- Geometry `Geometry`: Geometry to split into instances
- Selection `Boolean`: Elements to include
- Group ID `Integer`: Elements with the same ID go into the same instance

**Outputs**

- Instances `Geometry`: Generated instances with the selected pivot convention
- Group ID `Integer`: Group ID of each output instance

### A3D_Split to Instances_Face

**Description**

Separates groups of mesh faces into instances with independent pivots.

**Inputs**

- Pivot Point Type `Integer`: Pivot: 0 element-position average, 1 bounding-box center, 2 world origin
- Geometry `Geometry`: Geometry to split into instances
- Selection `Boolean`: Elements to include
- Group ID `Integer`: Elements with the same ID go into the same instance

**Outputs**

- Instances `Geometry`: Generated instances with the selected pivot convention
- Group ID `Integer`: Group ID of each output instance

### A3D_Split to Instances_Instance

**Description**

Regroups existing instances into instances with independent pivots.

**Inputs**

- Pivot Point Type `Integer`: Pivot: 0 element-position average, 1 bounding-box center, 2 world origin
- Geometry `Geometry`: Geometry to split into instances
- Selection `Boolean`: Elements to include
- Group ID `Integer`: Elements with the same ID go into the same instance

**Outputs**

- Instances `Geometry`: Generated instances with the selected pivot convention
- Group ID `Integer`: Group ID of each output instance

### A3D_Split to Instances_Point

**Description**

Separates groups of points into instances with independent pivots.

**Inputs**

- Pivot Point Type `Integer`: Pivot: 0 element-position average, 1 bounding-box center, 2 world origin
- Geometry `Geometry`: Geometry to split into instances
- Selection `Boolean`: Elements to include
- Group ID `Integer`: Elements with the same ID go into the same instance

**Outputs**

- Instances `Geometry`: Generated instances with the selected pivot convention
- Group ID `Integer`: Group ID of each output instance

### A3D_Split to Instances_Spline

**Description**

Separates groups of curve splines into instances with independent pivots.

**Inputs**

- Pivot Point Type `Integer`: Pivot: 0 element-position average, 1 bounding-box center, 2 world origin
- Geometry `Geometry`: Geometry to split into instances
- Selection `Boolean`: Elements to include
- Group ID `Integer`: Elements with the same ID go into the same instance

**Outputs**

- Instances `Geometry`: Generated instances with the selected pivot convention
- Group ID `Integer`: Group ID of each output instance

## Simulation & Dynamics

### A3D_2D Navier Stokes Solver

**Description**

Simulates two-dimensional fluid flow on a grid using the Navier-Stokes equations.

**Inputs**

- Resolution `Integer`: Number of vertices in the X direction
- Iterations `Integer`: Number of pressure solve iterations per-frame. Higher values produce more realistic results.
- Scale `Float`: Scale of the simulation grid
- Damping `Float`: Amount the velocity is damped each step
- Velocity `Vector`: Velocity field of the fluid
- Pressure `Float`: Pressure field of the fluid
- Density `Float`: Density field of the fluid
- Color `Color`: Color field carried along by the fluid
- External `Boolean`: Enable interaction with an external object
- External Object `Object`: Object that interacts with the fluid
- External Dampening `Float`: How much to damp the velocity
- External Collision Proximity `Float`: Distance within which the external object affects the fluid

**Outputs**

- Geometry `Geometry`: Grid geometry with the updated simulation fields

### A3D_Age Cull

**Description**

Deletes geometry elements whose age has reached their stored maximum lifetime.

**Inputs**

- Geometry `Geometry`: Geometry to remove expired elements from
- Selection `Boolean`: Elements that can be culled
- Domain `Menu`: Domain to cull on

**Outputs**

- Geometry `Geometry`: Geometry with expired elements removed

### A3D_Age Initialize

**Description**

Stores the maximum lifetime of geometry elements for age-based culling.

**Inputs**

- Geometry `Geometry`: Geometry to store the max_age attribute on
- Selection `Boolean`: Elements to initialize
- Domain `Menu`: Domain to store max_age on
- Max Age `Float`: Age at which an element is considered expired

**Outputs**

- Geometry `Geometry`: Geometry with the max_age attribute stored

### A3D_Age Update

**Description**

Advances the stored age of geometry elements by elapsed time.

**Inputs**

- Geometry `Geometry`: Geometry to update the age attribute on
- Selection `Boolean`: Elements to age
- Delta Time `Float`: Amount of time added to age
- Domain `Menu`: Domain the age attribute is stored on

**Outputs**

- Geometry `Geometry`: Geometry with the age attribute updated

### A3D_ARAP Deform

**Description**

Deforms a mesh toward handle targets while preserving local shape with an as-rigid-as-possible solver. Auto Rotate Handles lets connected handle regions turn rigidly around their target centers while pinned points remain fixed.

**Inputs**

- Mesh `Geometry`: Mesh to deform. Only points connected by faces take part in the solve
- Handles `Boolean`: Points moved to their target positions, or connected rigid regions when Auto Rotate Handles is enabled
- Target Position `Vector`: Target for each handle point. Auto Rotate Handles uses the mean target per connected handle region as its center. Ignored for non-handle points
- Pinned `Boolean`: Points that stay exactly where they are. Overrides Handles
- Auto Rotate Handles `Boolean`: Let each connected handle region rotate rigidly about its mean Target Position. Preserves its rest shape; individual target positions set only the center. Pinned points stay fixed
- Iterations `Integer`: Number of local/global ARAP iterations
- Solver Steps `Integer`: Conjugate gradient steps per iteration for the global position solve. Dense meshes need more
- Weights `Menu`: How each edge's rigidity is weighted: by the cotangents of its opposite angles, or equally

**Outputs**

- Mesh `Geometry`: The deformed mesh
- Rotation `Rotation`: Best-fit rotation of each point's neighbourhood from rest to deformed

### A3D_Derive Velocity

**Description**

Computes damped displacement per step from current and previous positions, as used by Verlet integration.

**Inputs**

- Previous Position `Vector`: Position on the previous step
- Position `Vector`: Current position
- Damping `Float`: Fraction of displacement removed: zero keeps all motion, one removes it

**Outputs**

- Vector `Vector`: Damped displacement per step, (Position - Previous Position) * (1 - Damping). Divide by elapsed seconds for velocity per second

### A3D_Geometry Motion Path

**Description**

Traces animated points into trailing motion paths.

**Inputs**

- Points `Geometry`: Animated points to trace
- Selection `Boolean`: Points to include
- Substeps `Integer`: Quality of inbetween motion estimation
- Max Trail Age `Float`: Maximum age of the trail before it is removed

**Outputs**

- Geometry `Geometry`: Generated motion path geometry

### A3D_IK Solver

**Description**

Fits a geometry chain between endpoints using inverse kinematics.

**Inputs**

- Geometry `Geometry`: Chain to solve
- Iterations `Integer`: Number of solver iterations
- Start `Vector`: Position of the chain root
- End `Vector`: Target position for the end of the chain
- Pole `Vector`: Pole target controlling the bend direction

**Outputs**

- Geometry `Geometry`: Solved chain

### A3D_Object Motion Path

**Description**

Traces an object's movement into a trailing motion path.

**Inputs**

- Object `Object`: Object to trace
- Substeps `Integer`: Quality of inbetween motion estimation
- Max Trail Age `Float`: Maximum age of the trail before it is removed

**Outputs**

- Geometry `Geometry`: Generated motion path geometry

### A3D_Particle Tracking

**Description**

Emits particles that follow varied trajectories toward a target.

**Inputs**

- Geometry `Geometry`: Geometry to emit particles from
- Selection `Boolean`: Points that emit particles
- Target Position `Vector`: (Required) world space point particles tend to follow
- Emission Delay Min `Float`: Minimum time to wait before emitting a particle
- Emission Delay Max `Float`: Maximum time to wait before emitting a particle
- Emission Velocity `Float`: Initial velocity during the launch phase, before Tracking Delay has elapsed
- Tracking Delay `Float`: Time to wait before the particle begins to seek Target Position
- Tracking Velocity `Float`: Velocity during the tracking phase, after Tracking Delay has elapsed
- Trajectory Noise Scale `Float`: Scale of noise that alters trajectory
- Trajectory Noise Strength `Float`: Strength of noise that alters trajectory

**Outputs**

- Geometry `Geometry`: Emitted particles
- Velocity `Vector`: Velocity of each particle
- Age `Float`: Current age of each particle
- Start Age `Float`: Age at which each particle starts

### A3D_Pressure Correction

**Description**

Computes a point's position correction from internal pressure.

**Inputs**

- Geometry `Geometry`: Geometry the pressure is applied to
- Delta Time `Float`: Time step of the simulation
- Pressure Coefficient `Float`: Strength of the pressure force

**Outputs**

- Vector `Vector`: Position correction for the point

### A3D_Solve XPBD Edge Constraints

**Description**

Solves mesh distance constraints with XPBD compliance and one accumulated multiplier per edge. Multipliers reset on each call, so call once per integration substep. Jacobi relaxation scales both multiplier and position increments by the inverse maximum vertex degree. Temporary attributes use the reserved _a3d_xpbd_edge_ prefix.

**Inputs**

- Geometry `Geometry`: Mesh whose topology stays fixed during the constraint solve
- Iterations `Integer`: Jacobi constraint iterations; multipliers persist between these iterations
- Delta Time `Float`: Integration substep duration in seconds
- Inverse Mass `Float`: Point field of inverse masses; zero fixes a point
- Rest Length `Float`: Edge field of target lengths, evaluated before the iteration loop
- Compliance `Float`: Edge field of inverse spring stiffness; zero is rigid

**Outputs**

- Geometry `Geometry`: Mesh after XPBD distance-constraint iterations, without temporary named attributes
- Lambda `Float`: Edge field of total constraint multipliers from the final iteration, on the returned mesh

### A3D_Sphere Collision

**Description**

Tests two point-based spheres for overlap and computes their collision response direction.

**Inputs**

- Index A `Integer`: Index of the first sphere
- Index B `Integer`: Index of the second sphere

**Outputs**

- Collided `Boolean`: True if the spheres collide
- Overlap `Float`: Amount the spheres overlap
- Normal `Vector`: Collision normal

### A3D_Velocity Simulation

**Description**

Tracks damped per-point displacement per simulation step as current minus previous position. Points are matched by index; keep point count and order stable. Divide by elapsed seconds for velocity per second.

**Inputs**

- Geometry `Geometry`: Current geometry; points are matched to the previous step by index, so keep point count and order stable
- Damping `Float`: Fraction of displacement removed: zero keeps all motion, one removes it
- Write Attribute `Boolean`: Store Named Attribute containing Velocity value
- Velocity Attribute `String`: Name of the attribute to store

**Outputs**

- Geometry `Geometry`: Geometry with the updated velocity
- Velocity `Vector`: Damped displacement per step, (current position - previous position) * (1 - Damping); zero on initialization. Divide by elapsed seconds for velocity per second

### A3D_Wiggle

**Description**

Simulates mesh jiggle driven by the host object's movement.

**Inputs**

- Geometry `Geometry`: The mesh to apply the wiggle to
- Influence `Float`: Per-point strength of the wobble
- Damping `Float`: How quickly the oscillation dies out
- Frequency `Float`: How fast the mesh oscillates, in Hz
- Gravity `Vector`: Constant acceleration in world space

**Outputs**

- Geometry `Geometry`: The input geometry with the simulated wobble applied to its point positions.

### A3D_XPBD Distance Constraint

**Description**

Evaluates one XPBD distance constraint. Returns the multiplier increment and endpoint corrections without changing geometry. Lambda is accumulated across iterations and reset for each integration substep.

**Inputs**

- Position A `Vector`: Current position of the first endpoint
- Position B `Vector`: Current position of the second endpoint
- Inverse Mass A `Float`: First endpoint inverse mass; zero makes it immobile
- Inverse Mass B `Float`: Second endpoint inverse mass; zero makes it immobile
- Rest Length `Float`: Target distance between endpoints
- Compliance `Float`: Inverse spring stiffness in m/N; zero is a rigid distance constraint
- Delta Time `Float`: Actual integration substep duration in seconds
- Lambda `Float`: Total multiplier from earlier iterations of this integration substep

**Outputs**

- Delta Lambda `Float`: Multiplier increment; add it to Lambda after consistent relaxation
- Correction A `Vector`: Position correction for endpoint A; relax by the same factor as Delta Lambda
- Correction B `Vector`: Position correction for endpoint B; relax by the same factor as Delta Lambda
- Edge Delta `Vector`: Unit direction from B to A times Delta Lambda; multiply by endpoint inverse mass and orientation

### A3D_XPBD Solver

**Description**

Simulates a constant-topology mesh in world space using compliant XPBD distance constraints, true time substeps and persistent velocity. Stretch Compliance replaces Stretch Stiffness; Substeps now divides frame time, while Solver Iterations controls projections. Previous collider geometry is retained automatically and interpolated across substeps when topology and point order are stable. Closure signatures use Geometry, Velocity and Delta Time. Pressure and contact friction remain geometric corrections, not compliant volume or Coulomb constraints.

**Inputs**

- Geometry `Geometry`: Geometry to simulate
- Substeps `Integer`: Actual integration steps per frame; each uses frame Delta Time divided by Substeps
- Solver Iterations `Integer`: XPBD distance projections per integration substep
- Fixed Points `Boolean`: Which points are fixed/immobile
- Animated `Boolean`: Are fixed points animated/updating every frame (use for rigs)
- Initial Velocity `Vector`: Initial point velocity in world-space distance units per second
- Inverse Mass `Float`: Point inverse mass for distance constraints; zero makes a point immobile
- External Force `Vector`: World-space acceleration per second squared, independent of mass
- Damping `Float`: Fraction of velocity removed per frame, distributed over Substeps
- Stretch Compliance `Float`: Edge field of inverse spring stiffness in m/N; zero is rigid, larger is softer
- Pretension `Float`: Fraction removed from initial edge lengths; zero preserves the rest shape
- Pre Solve Closure `Closure`: Before each frame: Geometry and Velocity in world space, Delta Time in seconds; keep point order and topology unchanged
- Post Solve Closure `Closure`: After each frame: Geometry and Velocity in world space, Delta Time in seconds; return Velocity when changing motion
- Pressure `Boolean`: Enable pressure forces
- Pressure Coefficient `Float`: Strength of the pressure force
- Friction `Boolean`: Enable friction
- Friction Coefficient `Float`: Tangential contact damping fraction per frame, distributed over integration substeps
- Collision `Boolean`: Enable collision
- Collision Substeps `Integer`: Surface projection passes per integration substep
- Collision Use Object `Boolean`: Collide with an object instead of a mesh
- Collision Object `Object`: Object to collide with
- Collision Mesh `Geometry`: Collider mesh in the simulated object's local space, with outward-facing normals

**Outputs**

- Geometry `Geometry`: Simulated Geometry
- Velocity `Vector`: Point field of simulated world-space velocity per second

### A3D_XPBD Solver Repeat

**Description**

Advances a constant-topology mesh through repeated XPBD time steps with persistent world-space velocity. Iterations counts time steps, Substeps divides each Time Step, and Solver Iterations controls compliant distance projections. Stretch Compliance replaces Stretch Stiffness. Pressure remains a separate geometric correction.

**Inputs**

- Geometry `Geometry`: Mesh to simulate with constant topology
- Iterations `Integer`: Number of complete Time Steps to advance
- Time Step `Float`: Duration in seconds of each outer iteration
- Substeps `Integer`: Actual integration steps per Time Step
- Solver Iterations `Integer`: XPBD distance projections per integration substep
- Fixed Points `Boolean`: Which points are fixed/immobile
- Animated `Boolean`: Are fixed points animated/updating every frame (use for rigs)
- Initial Velocity `Vector`: Initial point velocity in world-space distance units per second
- Inverse Mass `Float`: Point inverse mass; zero fixes a point
- External Force `Vector`: World-space acceleration per second squared, independent of mass
- Damping `Float`: Fraction of velocity removed per Time Step, distributed over Substeps
- Stretch Compliance `Float`: Edge field of inverse spring stiffness in m/N; zero is rigid, larger is softer
- Pretension `Float`: Fraction removed from initial edge lengths; zero preserves the rest shape
- Pressure `Boolean`: Apply geometric volume inflation after each substep's distance solve
- Pressure Coefficient `Float`: Strength of the pressure force
- Collision `Boolean`: Enable collision with a mesh
- Collision Substeps `Integer`: Surface projection passes per integration substep
- Collision Mesh `Geometry`: Collider in the simulated object's local space, with outward-facing normals

**Outputs**

- Geometry `Geometry`: Simulated mesh in the object's local space
- Velocity `Vector`: Point field of final world-space velocity per second

### A3D_XPBD Solver Step

**Description**

Advances a mesh with true time substeps, explicit velocity, and compliant XPBD distance constraints. Edge multipliers accumulate across Solver Iterations and reset for every substep. Damping and contact-friction fractions are distributed across substeps. Pressure and surface contact remain separate geometric corrections. Matching previous collider geometry is interpolated across time substeps; empty or changed-size history uses the current collider. Reserved _a3d_xpbd_step_ attributes are removed before output.

**Inputs**

- Delta Time `Float`: Total elapsed seconds; zero or negative time leaves positions unchanged
- Geometry `Geometry`: Mesh to simulate with constant topology during this step; pressure requires point rest_volume
- Velocity `Vector`: Point field of velocity in distance units per second
- Substeps `Integer`: Actual integration steps of duration Delta Time / Substeps; values below one use one step
- Solver Iterations `Integer`: Compliant distance projections per integration substep; zero skips edge constraints
- Fixed `Boolean`: Which points are fixed in place
- Inverse Mass `Float`: Point inverse mass for constraint weighting; zero makes a point immobile
- External Force `Vector`: Point field of external acceleration in distance units per second squared; independent of mass
- Damping `Float`: Fraction of velocity removed over this whole call, distributed across integration substeps
- Rest Length `Float`: Edge field of undeformed lengths; captured before integration
- Compliance `Float`: Edge inverse spring stiffness in m/N; zero is rigid, larger values are softer
- Pretension `Float`: Fraction removed from rest lengths; zero keeps the supplied rest shape
- Pressure `Boolean`: Enable pressure forces
- Pressure Coefficient `Float`: Strength of the pressure force
- Friction `Boolean`: Enable friction
- Friction Coefficient `Float`: Whole-call tangential contact damping fraction, distributed across substeps; geometric friction rather than a Coulomb contact solve
- Collision `Boolean`: Enable surface penetration projection after edge solving in each substep
- Collision Substeps `Integer`: Surface projection passes per integration substep
- Collision Mesh `Geometry`: Collider in the same coordinate space as Geometry, with outward-facing normals
- Previous Collision Mesh `Geometry`: Optional collider at the start of this call, in the same space with matching topology and point order. Interpolated toward Collision Mesh per substep; empty or changed-size history uses the current mesh

**Outputs**

- Geometry `Geometry`: Mesh after integration, XPBD edge constraints and optional geometric contact corrections
- Velocity `Vector`: Point field of final corrected velocity per second; feed into the next call

## Debugging & Visualization

### A3D_Debug Vectors

**Description**

Visualizes vector fields as arrows.

**Inputs**

- Geometry `Geometry`: Points to draw the vectors at
- Vertices `Integer`: The number of vertices on the top and bottom circles
- Vector `Vector`: Vector to visualize
- Length `Float`: Length of the arrows
- Radius `Float`: Radius of the arrows

**Outputs**

- Geometry `Geometry`: Generated debug arrow geometry

## Cameras & Transforms

### A3D_Active Camera Transform

**Description**

Returns the scene's active camera transform in world or relative space.

**Inputs**

- Mode `Menu`: Which representation of the transform to output

**Outputs**

- Transform `Matrix`: Transformation matrix containing the location, rotation and scale of the camera
- Location `Vector`: Location of the active camera
- Rotation `Rotation`: Rotation of the active camera
- Scale `Vector`: Scale of the active camera

### A3D_Camera Cull

**Description**

Removes geometry outside a camera's viewing region.

**Inputs**

- Geometry `Geometry`: Geometry to cull
- Source `Menu`: Where the camera comes from
- Camera `Object`: Camera object to cull against
- Domain `Menu`: Which type of element to Cull
- Padding `Float`: Extend bounds of frustum beyond edge of screen
- Min Distance `Float`: Minimum distance after which to begin culling

**Outputs**

- Geometry `Geometry`: Geometry with out-of-view elements removed

### A3D_Camera FOV

**Description**

Computes a camera's horizontal and vertical field of view.

**Inputs**

- Use Active `Boolean`: Use the active scene camera
- Camera `Object`: Camera object to read the field of view from

**Outputs**

- Horizontal FOV `Float`: Horizontal field of view of the camera
- Vertical FOV `Float`: Vertical field of view of the camera

### A3D_Extended Camera Info

**Description**

Returns a camera's transform, projection, and viewing properties.

**Inputs**

- Source `Menu`: Where the camera comes from
- Camera `Object`: Camera object to read

**Outputs**

- Transform `Matrix`: Transformation matrix containing the location, rotation and scale of the camera
- Location `Vector`: Location of the camera
- Rotation `Rotation`: Rotation of the camera
- Scale `Vector`: Scale of the camera
- Projection Matrix `Matrix`: Camera projection matrix
- Focal Length `Float`: Perspective camera focal length
- Sensor `Vector`: Size of the camera sensor
- Shift `Vector`: Camera shift
- Clip Start `Float`: Camera near clipping distance
- Clip End `Float`: Camera far clipping distance
- Focus Distance `Float`: Distance to the focus point for depth of field
- Is Orthographic `Boolean`: Whether the camera is using orthographic projection
- Orthographic Scale `Float`: Orthographic camera scale (similar to zoom)
- Distance `Float`: Distance from the camera to the evaluated position
- Direction `Vector`: Direction from the camera to the evaluated position
- Horizontal FOV `Float`: Horizontal field of view of the camera
- Vertical FOV `Float`: Vertical field of view of the camera

### A3D_Self Transform

**Description**

Applies the host object's transform or its inverse to geometry.

**Inputs**

- Geometry `Geometry`: Geometry to transform
- Invert `Boolean`: Apply the inverse of the transform instead

**Outputs**

- Geometry `Geometry`: Transformed geometry

### A3D_View Transform

**Description**

Transforms a position into camera view, clip, and normalized device coordinates.

**Inputs**

- Source `Menu`: Where the camera comes from
- Camera `Object`: Camera object to transform through
- Position `Vector`: Position to transform

**Outputs**

- View Space Position `Vector`: Position transformed to view space
- Clip Space Position `Vector`: Position transformed to clip space
- Clip Space W `Float`: Depth of transformed point in clip space
- NDC Position `Vector`: Position transformed to normalized device coordinates
