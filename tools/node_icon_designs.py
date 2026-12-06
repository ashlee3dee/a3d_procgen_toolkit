"""Vector constructions for the A3D node icon family, on a 64-unit grid.

Ink describes the input or reference; signal red identifies the operation,
selected component, or result. Keep drawings free of text and external assets.
"""

from math import cos, sin, pi, sqrt

from generate_node_icon_study import INK, RED, arrow, designs as study_designs, dot, path, square


def circle(x=32, y=32, r=20, color=INK, dashed=False):
    dash = ' stroke-dasharray="3 4"' if dashed else ""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>'


def rect(x=12, y=12, w=40, h=40, color=INK):
    return path(f"M{x} {y} h{w} v{h} h{-w} Z", color)


def poly(points, color=INK, close=False, dashed=False):
    return path("M" + " L".join(f"{x:g} {y:g}" for x, y in points) + (" Z" if close else ""), color, dashed=dashed)


def points(coords, color=RED, radius=2.5):
    return "".join(dot(x, y, color, radius) for x, y in coords)


def grid(x=12, y=12, step=13, n=3, color=INK):
    end = step*n
    return rect(x, y, end, end, color) + "".join(path(f"M{x+i*step} {y} v{end} M{x} {y+i*step} h{end}", color, width=1.8) for i in range(1, n))


def cube(color=INK):
    return path("M10 20 L32 8 L54 20 V44 L32 56 L10 44 Z M10 20 L32 32 L54 20 M32 32 V56", color)


def plane():
    return path("M8 40 L25 28 L56 36 L39 49 Z")


def axes():
    return path("M13 51 H54 M13 51 V10", width=1.8)


def cross(x=32, y=32, color=RED, size=4):
    return path(f"M{x-size} {y-size} l{size*2} {size*2} M{x+size} {y-size} l{-size*2} {size*2}", color)


def ring_points(n=6, r=21, phase=-pi/2):
    return [(round(32+r*cos(phase+2*pi*i/n), 3), round(32+r*sin(phase+2*pi*i/n), 3)) for i in range(n)]


def bracket(x, y, h=14, color=INK, right=False):
    dx = -4 if right else 4
    return path(f"M{x+dx} {y} H{x} v{h} h{dx}", color)


def arc_arrow(color=RED):
    return path("M17 19 A20 20 0 1 1 12 38 M10 45 L12 38 L19 40", color)


def all_designs():
    result = {name: (concept, body) for name, concept, body in study_designs()}

    def add(name, concept, body):
        if name in result:
            raise ValueError(f"Repeated icon design: {name}")
        result[name] = (concept, body)

    # Planar mesh construction and polygon operations.
    add("2D Boolean", "Overlapping outlines combine into one planar region.",
        rect(9, 13, 28, 28) + rect(27, 25, 28, 28) + rect(27, 25, 10, 16, RED))
    add("2D Line Cut", "A red cutting line crosses a planar face.",
        rect(12, 12, 40, 40) + path("M8 46 L56 18", RED) + points([(12, 43.67), (52, 20.33)], RED, 2))
    add("2D Shape Cut", "A closed tool shape cuts into a planar face.",
        rect(10, 10, 44, 44) + path("M24 16 L49 32 L24 48 Z", RED))
    add("2D Quad Fill", "A closed boundary contains a regular quad mesh.", grid() + rect(12, 12, 39, 39, RED))
    add("Adaptive Quad Fill", "Small boundary cells surround larger interior quads.",
        rect(10, 10, 44, 44) + rect(21, 21, 22, 22, RED)
        + path("M10 21 H54 M10 43 H54 M21 10 V54 M43 10 V54 M32 10 V21 M32 43 V54 M10 32 H21 M43 32 H54", width=1.8))
    add("Guided 2D Quad Fill", "Quad rows bend along an interior guide.",
        rect(10, 10, 44, 44) + path("M10 23 C26 34 38 12 54 23 M10 41 C26 52 38 30 54 41 M24 10 V54 M40 10 V54", width=1.8)
        + path("M10 32 C26 43 38 21 54 32", RED))
    add("Inset Faces", "A smaller face sits inside its original boundary.",
        rect(10, 10, 44, 44) + rect(22, 22, 20, 20, RED) + path("M10 10 L22 22 M54 10 L42 22 M54 54 L42 42 M10 54 L22 42"))
    add("Linear Face Subdivision", "A face splits into four planar quads.",
        path("M10 16 L50 10 L55 48 L16 54 Z") + path("M30 13 L32.75 32 L35.5 51 M13 35 L32.75 32 L52.5 29", RED))
    add("Split Quad", "A quad gains a single directional split.", rect() + path("M32 12 V52", RED))
    add("Random Triangulate", "Selected cells gain differently oriented diagonals.",
        grid(10, 10, 22, 2) + path("M10 32 L32 10 M32 32 L54 54 M10 32 L32 54", RED))
    add("Poke Faces", "Face centers connect to every surrounding corner.",
        rect(10, 10, 44, 44) + path("M10 10 L54 54 M54 10 L10 54", RED) + dot(32, 32))
    add("Poke Triangle", "A triangle divides around an interior point.",
        path("M32 9 L56 52 H8 Z") + path("M32 9 V36 L8 52 M32 36 L56 52", RED) + dot(32, 36))
    add("Patch Mesh", "A highlighted patch closes a missing mesh face.",
        grid(10, 10, 22, 2) + f'<path d="M32 10 H54 V32 H32 Z" fill="{RED}" stroke="none"/>')
    add("Collect Planar Outlines", "Separated open segments collect into a closed outline.",
        path("M9 26 V10 H26 M38 10 H54 V26 M54 38 V54 H38 M26 54 H10 V38")
        + path("M26 10 H38 M54 26 V38 M38 54 H26 M10 38 V26", RED))
    add("Planarize Polygons", "A raised polygon projects down onto a common plane.",
        path("M10 21 L32 9 L54 21 L32 33 Z") + path("M10 43 L32 31 L54 43 L32 55 Z", RED)
        + path("M10 26 V37 M54 26 V37", dashed=True))
    add("Straight Skeleton Roof", "An elevated ridge connects to the roof corners.",
        path("M8 32 L32 17 L56 32 L32 51 Z M8 32 V40 L32 58 L56 40 V32")
        + path("M8 32 L26 17 L38 17 L56 32 M26 17 L32 51 L38 17", RED))
    add("Lot Subdivision", "A parent lot divides into smaller parcels.",
        path("M10 13 L54 9 V53 L10 49 Z") + path("M32 11 V51 M10 30 H32 M32 24 H54 M32 40 H54", RED))
    add("Radial City Blocks", "Ring roads and spokes define radial parcels.",
        circle(r=23) + circle(r=12, color=RED) + "".join(poly([(32+12*cos(a),32+12*sin(a)),(32+23*cos(a),32+23*sin(a))], RED) for a in [0,pi/2,pi,3*pi/2]))
    add("Extract Graph Lots", "A road graph encloses a highlighted polygonal lot.",
        path("M8 19 H56 M8 43 H56 M19 8 V56 M45 8 V56") + rect(19, 19, 26, 24, RED) + points([(19,19),(45,19),(19,43),(45,43)], INK))
    add("Curve Frontage", "One polygon edge faces the adjacent road.",
        rect(17, 10, 34, 34) + path("M8 52 H56") + path("M17 44 H51", RED, width=4))
    add("Largest Rectangle", "A maximum interior rectangle fits a concave boundary.",
        path("M8 10 H56 V27 H45 V54 H8 Z") + rect(13, 15, 27, 34, RED))
    add("Oriented Bounds 2D", "A tilted tight rectangle bounds an irregular shape.",
        path("M17 29 L29 14 L44 24 L47 37 L30 46 L19 40 Z")
        + path("M7 30 L29 8 L57 36 L35 58 Z", RED))
    add("Fit Polygon Edge Lengths", "An edge adjusts toward a target length.",
        path("M12 15 L47 12 L54 48 L15 53 Z") + path("M12 15 L47 12", RED, width=4)
        + arrow(21, 34, 41, 32))

    # Curves, deformation and surface operations.
    add("Ballistic Arc", "A projectile follows a parabolic trajectory.",
        path("M8 53 H56", width=1.8) + path("M10 48 Q32 -20 54 48", RED) + dot(35, 17, INK, 3) + arrow(35,17,46,25,INK))
    add("Catenary Curve", "A chain hangs between two fixed supports.",
        path("M10 10 V22 M54 10 V22") + path("M10 18 C20 57 44 57 54 18", RED) + square(10,18,INK) + square(54,18,INK))
    add("Helix", "A repeating helix winds around an axis.",
        path("M32 8 V56", dashed=True, width=1.8)
        + path("M32 9 C59 9 59 24 32 24 C5 24 5 39 32 39 C59 39 59 54 32 54", RED))
    add("Resample Curve Sharp", "Samples preserve the curve's sharp corner.",
        path("M9 49 L30 12 L55 39") + points([(9,49),(16,36.67),(23,24.33),(30,12),(38.33,21),(46.67,30),(55,39)],RED,2.5))
    add("Smooth Curve", "A sharp polyline relaxes into a smooth curve.",
        path("M9 47 L22 12 L39 48 L55 16", dashed=True, width=1.8)
        + path("M9 47 C21 3 30 59 55 16", RED))
    add("Make Curve Acyclic", "An opened loop exposes two separate endpoints.",
        path("M43 13 A22 22 0 1 1 21 13") + square(43,13,RED) + square(21,13,RED))
    add("Roll Curve", "A straight tail curls into a spiral.",
        path("M8 52 H32 C61 52 61 12 35 12 C12 12 12 40 32 40 C47 40 47 23 34 23 C27 23 27 31 33 31", RED))
    add("Sweep Curve", "A profile travels through successive cross-sections.",
        path("M11 46 C26 45 30 12 53 17 M11 54 C31 53 36 20 53 25")
        + path("M11 46 L11 54 M28 34 L35 40 M45 17 L45 26", RED)
        + path("M8 47 L14 43 L17 51 L11 55 Z", RED))
    add("Noodle", "A curved path becomes a round tube.",
        path("M13 50 C51 56 10 10 49 14 M13 40 C31 46 -1 0 49 4")
        + '<ellipse cx="13" cy="45" rx="5" ry="5" fill="none" stroke="#ed3024" stroke-width="2.5"/>'
        + path("M49 4 Q59 9 49 14", RED))
    add("Pipe", "A tube bends around a rounded corner, with a collar at the joint.",
        path("M8 21 H31 Q51 21 51 41 V56 M8 33 H31 Q39 33 39 41 V56")
        + path("M27 17 V37 M33 17 V37", RED)
        + '<ellipse cx="8" cy="27" rx="3" ry="6" fill="none" stroke="#ed3024" stroke-width="2.5"/>')
    add("UV Mapped Strip", "A strip follows a curve with longitudinal UV divisions.",
        path("M10 48 C33 48 28 15 54 15 M10 56 C41 56 36 23 54 23")
        + path("M10 48 V56 M23 43 L29 50 M33 27 L41 33 M47 16 L49 24", RED))
    add("Pack Curves", "Several growing paths fill the available surface.",
        rect(8,8,48,48) + path("M15 48 V22 Q15 15 22 15 H49 M23 49 V30 Q23 23 30 23 H49 M31 49 V38 Q31 31 38 31 H49 M39 49 V39 H49",RED,width=2))
    add("Grow on Surface", "A growing path follows a curved surface.",
        path("M8 45 Q32 16 56 43 M8 54 Q32 25 56 52") + path("M15 39 Q28 32 37 34",RED) + arrow(37,34,49,39))
    add("Conform To Surface", "Source points move onto a curved target.",
        path("M8 49 Q32 27 56 49") + points([(14,15),(32,10),(50,15)],INK)
        + arrow(14,23,14,43) + arrow(32,18,32,37) + arrow(50,23,50,43))
    add("Deform To UV Surface", "A flat grid maps to a curved surface patch.",
        path("M9 15 H38 V36 H9 Z M23 15 V36 M9 25 H38",width=1.8)
        + path("M23 44 Q39 31 55 41 V55 Q39 45 23 56 Z M39 38 V50 M23 50 Q39 39 55 48",RED,width=2))
    add("Relax Positions", "Uneven points relax toward a smoother mesh row.",
        path("M9 39 L23 14 L39 49 L55 22",dashed=True,width=1.8)
        + path("M9 39 L24 31 L40 29 L55 22",RED) + points([(9,39),(24,31),(40,29),(55,22)],INK))
    add("Edge Array", "Repeated elements follow the direction of an edge.",
        path("M9 48 L55 15") + "".join(rect(x-3,y-3,6,6,RED) for x,y in [(14,44),(26,35),(38,27),(50,19)]))
    add("Junction Angular Relax", "Junction rays spread into wider angles.",
        path("M32 50 V31 L17 13 M32 31 L38 10",dashed=True,width=1.8)
        + path("M32 50 V31 L10 18 M32 31 L54 18",RED) + dot(32,31,INK,3))
    add("Cull Dead End Roads", "A terminal road branch is removed at the junction.",
        path("M10 16 H48 V49 H10 Z M29 16 V49") + path("M48 32 H57",dashed=True)
        + cross(54,32,size=3))
    add("L System Road Network", "A connected branching road graph grows from a seed.",
        path("M32 55 V34 M32 34 H13 V16 M32 34 H51 V16 M32 34 V10")
        + path("M13 16 H7 M13 16 H22 M51 16 H42 M51 16 H57 M32 10 H24 M32 10 H40",RED)
        + square(32,55,INK))

    # Geometric queries and topology.
    add("Circumcenter", "A triangle's vertices share a circle centered on the red point.",
        circle(r=23) + poly(ring_points(3,23),close=True) + cross(size=3) + dot(32,32,RED,1.6))
    add("Circumcircle Test", "A query point is tested against a triangle's circumcircle.",
        circle(r=23) + poly(ring_points(3,23),close=True) + dot(40,30,RED,3.7))
    add("Polygon Metrics 2D", "A polygon exposes its centroid and measured area.",
        path("M9 20 L38 9 L54 31 L43 53 L14 48 Z") + cross(31,32,size=4)
        + path("M17 45 L23 39 M25 48 L46 27 M15 35 L33 17",RED,width=1.7))
    add("Face Winding Direction", "Ordered face corners follow a cyclic direction.",
        path("M11 18 L48 10 L55 47 L16 54 Z") + path("M22 21 H43 V38 M38 33 L43 38 L48 33",RED)
        + points([(11,18),(48,10),(55,47),(16,54)],INK,2))
    add("Face Corner Info", "A face corner and its adjacent edges are highlighted.",
        path("M12 12 H52 V52 H12 Z") + path("M12 30 V12 H30",RED,width=3) + square(12,12,RED,6))
    add("Quad Corners", "The four corners of a quad are exposed.",
        path("M14 14 L50 9 L55 47 L10 53 Z") + "".join(square(x,y,RED,6) for x,y in [(14,14),(50,9),(55,47),(10,53)]))
    add("Quad Tangent", "A direction runs along the quad surface.",
        path("M8 40 L24 13 L56 23 L40 51 Z") + arrow(24,35,44,29))
    add("Opposite Corner of Triangle Adjacent to Edge", "A shared edge identifies the opposite triangle corner.",
        path("M10 40 L32 10 L54 40 L32 55 Z M10 40 H54",INK)
        + path("M10 40 H54",RED,width=3) + square(32,10,RED,6))
    add("Edge Info", "An edge exposes its endpoints and measured span.",
        path("M12 43 L52 18") + points([(12,43),(52,18)],INK,3)
        + path("M10 33 L43 12 M8 30 L12 36 M41 9 L45 15",RED))
    add("Mesh Boundary", "Only the outer edges of a mesh are highlighted.", grid() + rect(12,12,39,39,RED))
    # Preserve a distinct silhouette from Quad Fill: an irregular outer boundary.
    result["Mesh Boundary"] = ("Only the outer edges of a mesh are highlighted.",
        path("M11 18 L34 9 L54 24 L48 53 L16 49 Z",RED)
        + path("M11 18 L32 32 L34 9 M32 32 L54 24 M32 32 L48 53 M32 32 L16 49",width=1.8))
    add("Distance to Boundary", "Layers count edge steps from the boundary inward.",
        rect(8,8,48,48) + rect(17,17,30,30,RED) + rect(26,26,12,12,RED)
        + path("M8 32 H26",width=1.8) + points([(8,32),(17,32),(26,32)],INK,2))
    add("Seam Distance", "A point measures its nearest distance to a seam.",
        path("M9 18 L28 10 L54 22 L47 53 L15 49 Z")
        + path("M28 10 L25 32 L47 53",RED) + path("M25 32 H45",dashed=True,width=1.8) + dot(45,32,INK,3))
    add("Domain Index", "One element is addressed in an ordered set.",
        path("M10 47 H54",width=1.8) + "".join(rect(10+i*12,20,8,16,RED if i==2 else INK) for i in range(4)) + path("M38 41 V52",RED))
    star=[(10,18),(31,9),(54,20),(50,49),(17,53)]
    add("Neighbors of Vertex", "A selected vertex exposes its connected one-ring.",
        "".join(poly([(32,32),p]) for p in star) + points(star,INK) + dot(32,32,RED,4))
    add("Extended Vertex Neighbors", "One-ring vertices and their interconnections are queried.",
        poly(star,close=True) + "".join(poly([(32,32),p]) for p in star) + points(star,RED) + square(32,32,INK,6))
    add("Angular Graph Adjacency 2D", "Directed rays are ordered around their common vertex.",
        path("M11 45 L32 32 L13 13 M32 32 L51 10 M32 32 L55 43")
        + path("M22 19 A17 17 0 0 1 46 21 M40 19 L46 21 L46 15",RED) + square(32,32,RED,5))
    add("Linked Cycle Info", "Two disconnected successor cycles retain their own roots.",
        path("M9 25 L22 10 L31 30 Z M35 41 L49 28 L56 53 Z")
        + points([(9,25),(22,10),(31,30),(35,41),(49,28),(56,53)],INK,2)
        + square(22,10,RED,5) + square(56,53,RED,5))
    add("N Nearest Neighbors", "A query connects to the nearest subset of points.",
        path("M32 32 L17 22 M32 32 L43 20 M32 32 L45 42",RED)
        + points([(17,22),(43,20),(45,42),(10,50),(53,10),(26,54)],INK) + square(32,32,RED,6))
    add("Nearest Point Info", "The closest sample to a query point is identified.",
        points([(11,13),(49,12),(52,45),(16,51),(25,30)],INK)
        + path("M40 35 L25 30",RED) + square(40,35,RED,6) + circle(25,30,6,RED))
    add("Largest Island", "The largest disconnected component is selected.",
        path("M7 17 L17 10 L22 24 Z M44 43 L55 40 L53 54 Z")
        + path("M18 42 L29 19 L49 24 L39 45 Z M29 19 L39 45 M18 42 L49 24",RED))
    add("Expand Selection", "A selected center grows into its neighboring cells.",
        grid() + rect(25,25,13,13,RED) + square(31.5,31.5,RED,5)
        + path("M18.5 28 V35 M28 18.5 H35 M44.5 28 V35 M28 44.5 H35",RED,width=3))
    add("Line Intersect", "Two segments cross within their extents.", path("M10 15 L54 49 M10 49 L54 15") + circle(32,32,7,RED))
    add("Line Intersect Point", "The crossing position of two segments is exposed.", path("M10 21 L54 43 M18 54 L46 10") + square(32,32,RED,6))
    add("Line-Line Intersection", "Two segments and their common intersection are evaluated.", path("M9 16 L55 48 M12 53 L52 11") + dot(32,32,RED,4) + path("M32 39 V55",RED,dashed=True,width=1.8))
    add("Inside Rectangle", "A query is contained by a planar rectangle.", rect(10,17,44,30) + dot(32,32,RED,4))
    add("Inside Quad Face", "A query is contained by a skewed quad face.", path("M14 12 L54 22 L46 53 L9 44 Z") + dot(32,32,RED,4))
    add("Inside BBox", "A query lies within a three-dimensional box.", cube() + dot(33,35,RED,4))
    add("Inside Prism", "A query lies inside an extruded triangular region.",
        path("M10 24 L32 10 L53 28 Z M10 24 V48 L53 52 V28 M32 10 V34 L53 52 M10 48 L32 34") + dot(32,39,RED,4))
    add("Distance From Axis", "The shortest perpendicular connects a query to an axis.",
        path("M22 8 V56") + path("M22 32 H51 M22 38 H28 V32",RED) + dot(51,32,INK,3))
    add("Distance From Plane", "A signed distance runs perpendicular to a plane.",
        plane() + path("M32 13 V39 M32 33 H38 V39",RED) + dot(32,13,INK,3))
    add("Project To Plane", "A source point drops onto a projection plane.",
        plane() + arrow(32,16,32,39) + dot(32,12,INK,3) + dot(32,39,RED,3))
    add("Plane Normal", "Three reference points define a plane and its normal.",
        plane() + points([(8,40),(25,28),(56,36)],INK,2) + arrow(32,38,32,10))
    add("Surface Normal", "A sampled direction stands perpendicular to a curved surface.",
        path("M8 45 Q32 24 56 45 M8 54 Q32 33 56 54") + arrow(32,35,32,10) + dot(32,35,RED,2.5))
    add("Direction On Surface", "An incoming vector projects onto a local tangent.",
        plane() + arrow(32,38,48,17,INK) + arrow(32,38,51,34))
    add("Surface Gradient", "The field rises across a surface in the gradient direction.",
        plane() + path("M17 39 L31 30 M25 43 L40 32 M33 47 L49 35",width=1.8) + arrow(19,40,45,46))
    add("Gaussian Curvature", "A surface bends in two principal directions.",
        path("M9 21 Q32 49 55 21 M9 44 Q32 16 55 44 M18 16 Q32 35 18 50 M46 16 Q32 35 46 50")
        + path("M32 13 V51",RED))
    add("Volume of Mesh", "The enclosed interior of a mesh is measured.",
        cube() + path("M18 30 V44 M25 34 V48 M39 35 V48 M46 30 V44",RED,width=2))
    add("Tetrahedron Volume", "A tetrahedral volume is distinguished from its edges.",
        path("M32 8 L8 49 L55 49 Z M32 8 L33 39 L8 49 M33 39 L55 49")
        + path("M29 25 L21 43 H44 Z",RED,width=2))

    # Primitives, distributions and fractured geometry.
    add("Tetrahedron", "Four vertices form a regular tetrahedral primitive.",
        path("M32 8 L8 49 L55 49 Z M32 8 L33 39 L8 49 M33 39 L55 49",RED) + points([(32,8),(8,49),(55,49),(33,39)],INK,2))
    pent=ring_points(5,23)
    inner=ring_points(5,12)
    add("Dodecahedron", "Pentagonal faces describe a faceted solid.",
        poly(pent,close=True) + poly(inner,RED,close=True) + "".join(poly([a,b]) for a,b in zip(pent,inner)))
    add("Quad Sphere", "A spherical surface retains a quad grid.",
        circle(r=23) + path("M32 9 C15 20 15 44 32 55 M32 9 C49 20 49 44 32 55 M10 24 Q32 33 54 24 M10 40 Q32 49 54 40",RED,width=2))
    lattice=[(x,y) for x,y in [(12,20),(30,11),(48,20),(12,38),(30,29),(48,38),(30,47),(48,56)]]
    add("Point Lattice", "Regular point rows extend through three dimensions.",
        path("M12 20 L30 11 L48 20 V56 L30 47 L12 38 Z M12 20 L30 29 L48 20 M30 29 V47",width=1.8)
        + points(lattice,RED,2.8))
    add("Mesh to Lattice", "A solid becomes connected repeating lattice cells.",
        cube() + path("M10 32 L32 20 L54 32 L32 44 Z M21 14 L43 26 V50 M21 26 V50 M43 14 L21 26",RED,width=1.8))
    add("Octree", "A cubic cell subdivides into a nested spatial hierarchy.",
        cube() + path("M10 32 L32 20 L54 32 M32 20 V44 M21 14 L43 26 M43 14 L21 26 V50 M43 26 V50",RED,width=1.8))
    add("Plexus", "Nearby samples connect into a dense spatial network.",
        path("M11 18 L31 10 L53 25 L45 52 L17 49 Z M11 18 L45 52 L31 10 L17 49 L53 25 L11 18")
        + points([(11,18),(31,10),(53,25),(45,52),(17,49)],RED,3))
    add("Scatter Points", "Unordered samples spread across a surface patch.",
        plane() + points([(17,39),(26,35),(32,39),(41,38),(39,44),(48,37),(27,43)],RED,2))
    add("Debug Vectors", "A sampled vector field is displayed as directional arrows.",
        arrow(12,48,17,32,INK) + arrow(29,48,37,29) + arrow(46,48,55,33,INK)
        + arrow(12,25,18,10,INK) + arrow(31,23,41,9))
    add("Merge by Distance", "Nearby points weld into one shared vertex.",
        points([(11,13),(25,11),(13,27)],INK,3) + arrow(25,26,38,39)
        + path("M39 52 L46 46 L55 52 M46 46 V35") + dot(46,46,RED,4))
    add("UV Unwrap", "A folded mesh opens into a flat UV face net.",
        path("M9 12 L23 5 L36 12 V27 L23 35 L9 27 Z M9 12 L23 20 L36 12 M23 20 V35")
        + path("M29 41 H41 V29 H53 V41 H59 V53 H41 V59 H29 V53 H17 V41 Z",RED,width=2)
        + path("M29 41 V53 M41 41 V53 M41 41 H53",RED,width=1.5))
    add("Random Point In Shell", "A random point falls between concentric shell boundaries.",
        circle(r=23) + circle(r=12) + dot(48,27,RED,4))
    add("Random XY+Z", "Planar scatter has an independent vertical range.",
        plane() + points([(19,38),(31,34),(39,42),(47,37)],INK,2)
        + arrow(32,33,32,10) + path("M26 10 H38",RED))
    add("Cell Fracture", "Clean polygonal cells separate along explicit cuts.",
        path("M8 12 H29 L25 29 L8 35 Z M34 12 H55 V32 L32 27 Z M8 41 L26 34 L38 54 H8 Z M32 33 L55 38 V54 H44 Z")
        + points([(17,22),(45,21),(20,46),(45,44)],RED,2.3))
    add("Volumetric Fracture", "Irregular three-dimensional chunks occupy a fractured volume.",
        path("M10 20 L27 10 L29 27 L12 33 Z M35 11 L54 20 L51 34 L34 28 Z M12 40 L27 33 L31 54 L14 47 Z M36 34 L52 40 L36 55 Z")
        + path("M12 33 V25 M29 27 L19 22 M34 28 L44 21 M27 33 L21 43 M36 34 L44 44",RED,width=1.8))

    # Camera and transform family: shared camera silhouette with functional marks.
    camera = path("M9 24 H27 V42 H9 Z M27 28 L39 21 V45 L27 38")
    frustum = path("M9 25 L53 10 V54 L9 39 Z M9 25 V39")
    add("Active Camera Transform", "The active camera exposes its transform axes.", camera + arrow(46,43,46,18) + arrow(46,43,57,43))
    add("Extended Camera Info", "Camera properties are sampled from its viewing geometry.", camera + path("M45 18 H54 M45 31 H54 M45 44 H54",RED) + square(49,18,RED,4))
    add("Camera FOV", "The camera's viewing angle opens around its optical axis.",
        path("M10 32 L53 10 M10 32 L53 54 M10 32 H54",width=1.8) + path("M36 18 A29 29 0 0 1 36 46",RED))
    add("Camera Cull", "A point outside the camera region is culled.",
        path("M9 26 L49 13 V51 L9 38 Z") + dot(34,32,INK,2.8) + cross(54,8,size=3))
    add("Inside Frustum", "A point is tested inside the camera viewing volume.", frustum + dot(37,32,RED,4))
    add("Inside Frustum (Legacy)", "Explicit projection dimensions define a legacy containment test.", frustum + dot(37,32,RED,4) + path("M12 54 H18 M12 58 H18",RED,width=1.8))
    add("View Transform", "A camera-space point maps into a view rectangle.",
        camera + rect(45,16,12,31,RED) + arrow(33,52,51,52))
    add("Self Transform", "The object's local axes transform its own geometry.",
        path("M14 28 L30 19 L46 28 V45 L30 54 L14 45 Z M14 28 L30 37 L46 28 M30 37 V54")
        + arrow(30,19,30,7) + arrow(46,28,56,22))
    add("Mirror", "Two reflected triangles share a central mirror plane.",
        path("M32 8 V56",dashed=True,width=1.8) + path("M11 18 L25 32 L11 46 Z") + path("M53 18 L39 32 L53 46 Z",RED))
    add("Instance Matrix", "Local axes orient a fitted instance on a quad.",
        path("M9 42 L23 27 L54 37 L40 52 Z") + arrow(31,38,31,10) + arrow(31,38,49,43) + arrow(31,38,41,28))
    add("Instance on Faces", "Repeated small instances sit on neighboring mesh faces.",
        path("M8 42 L24 28 L55 37 L39 53 Z M16 35 L47 45 M24 48 L39 32",width=1.8)
        + rect(20,24,7,7,RED) + rect(38,28,7,7,RED) + rect(29,37,7,7,RED))
    add("Instance Info", "An instance exposes its bounds and pivot.",
        path("M11 23 L31 12 L51 23 V44 L31 55 L11 44 Z M11 23 L31 34 L51 23 M31 34 V55")
        + path("M7 18 V8 H17 M47 8 H57 V18 M57 47 V57 H47 M17 57 H7 V47",RED,width=1.8) + dot(31,34,RED,3))
    add("Instance Info (Legacy)", "Legacy instance queries expose bounds and supplied pivot.",
        cube() + cross(32,32,size=4) + path("M8 54 H14 M8 58 H14",RED,width=1.8))
    add("Split to Instances", "Geometry separates into independent groups with pivots.",
        rect(9,11,18,18) + rect(37,35,18,18,RED) + cross(18,20,RED,3) + cross(46,44,INK,3) + arrow(31,26,39,32))
    add("Split to Instances_Edge", "Disconnected edge groups retain independent pivots.",
        path("M9 23 L24 11 M40 53 L55 41",INK) + points([(9,23),(24,11),(40,53),(55,41)],INK,2)
        + cross(16.5,17,RED,3) + cross(47.5,47,RED,3) + arrow(28,28,37,37))
    add("Split to Instances_Face", "Face groups separate with their own pivots.",
        path("M9 12 H26 V29 H9 Z M38 36 L55 40 L51 55 L35 51 Z")
        + dot(17.5,20.5,RED,3) + dot(45,45,RED,3) + arrow(29,28,35,34))
    add("Split to Instances_Point", "Point groups separate around independent centers.",
        points([(10,13),(23,11),(17,25),(41,39),(54,41),(46,54)],INK,2.8)
        + cross(17,17,RED,3) + cross(47,45,RED,3) + arrow(28,28,36,36))
    add("Split to Instances_Spline", "Spline groups retain separate curve pivots.",
        path("M9 26 C9 9 27 8 27 22 M37 52 C37 34 55 34 55 48")
        + cross(18,17,RED,3) + cross(46,43,RED,3) + arrow(29,28,35,34))
    add("Split to Instances_Instance", "Existing instances regroup under separate parent pivots.",
        rect(8,11,20,20) + rect(36,35,20,20) + rect(12,15,6,6,RED) + rect(18,23,6,5,RED)
        + rect(40,39,6,6,RED) + rect(46,47,6,5,RED) + arrow(29,28,35,34))

    # Math: geometric constructions avoid text, equations and font dependencies.
    add("Angle Between Vectors", "Two rays define a measured angle.",
        arrow(12,51,53,51,INK) + arrow(12,51,39,10,INK) + path("M31 51 A19 19 0 0 0 22.5 35",RED))
    add("Angle to Vector", "An angular arc determines an outgoing direction.",
        path("M12 50 H54",width=1.8) + path("M30 50 A18 18 0 0 0 23 35",RED) + arrow(12,50,45,12))
    add("Vector to Angle", "An input direction resolves to its angle from the baseline.",
        path("M12 50 H54",width=1.8) + arrow(12,50,45,12,INK) + path("M36 50 A24 24 0 0 0 28 32 M28 39 L28 32 L35 34",RED))
    add("Axis Picker", "One direction is chosen from three coordinate axes.",
        path("M30 37 L10 49 M30 37 L54 48") + arrow(30,37,30,9))
    add("Axis Alignment", "A vector aligns with one coordinate direction.",
        path("M12 51 H55 M12 51 V10",width=1.8) + arrow(23,42,52,42) + path("M23 48 H52",RED,dashed=True,width=1.8))
    add("Position Components", "A position resolves into three coordinate components.",
        path("M13 50 H51 M13 50 V11 M13 50 L37 30",width=1.8) + path("M13 20 H42 V50 M42 20 L53 10",RED,dashed=True,width=1.8)
        + dot(42,20,RED,4))
    add("Clamp Vector", "A vector is restricted by a component box.",
        rect(15,15,34,34) + path("M10 54 L56 8",dashed=True,width=1.8) + arrow(15,49,49,15))
    add("Integer Clamp", "A discrete value is bounded by two limits.",
        path("M9 32 H55 M18 20 V44 M46 20 V44") + "".join(square(x,32,RED if x==46 else INK,4) for x in [10,22,34,46,54])
        + arrow(54,13,46,13))
    add("Round to Step", "A continuous ramp snaps to a staircase.",
        axes() + path("M14 48 L52 12",dashed=True,width=1.8) + path("M14 45 H24 V35 H34 V25 H44 V15 H54",RED))
    add("Midpoint Range to Min Max", "A center and half-span resolve into endpoint bounds.",
        path("M9 34 H55 M12 24 V44 M52 24 V44") + square(32,34,RED,6) + arrow(27,17,12,17) + arrow(37,17,52,17))
    add("Bell Curve", "A Gaussian profile peaks smoothly at its center.",
        axes() + path("M14 49 C27 49 22 13 33 13 C44 13 39 49 54 49",RED))
    add("Cotangent", "The adjacent leg is measured relative to the opposite leg.",
        path("M10 49 L51 14 V49 Z M45 49 V43 H51") + path("M10 49 H51",RED,width=4) + path("M24 49 A14 14 0 0 0 20 40",RED,width=1.8))
    add("Golden Ratio", "A golden rectangle subdivides into a spiral of squares.",
        rect(8,17,48,30) + path("M38 17 V47 M38 35 H56 M45 35 V47",width=1.8)
        + path("M8 47 A30 30 0 0 1 38 17 A18 18 0 0 1 56 35 A11 11 0 0 1 45 46 A7 7 0 0 1 38 39",RED))
    add("Derivative", "A tangent samples a function's local slope.",
        axes() + path("M14 44 C24 46 35 38 50 12") + path("M17 53 L51 19",RED) + dot(34,36,RED,3))
    add("Point Slope Line", "A point and rise-over-run construct a line.",
        path("M10 52 L53 11") + path("M19 43 H43 V20",RED) + dot(19,43,RED,4))
    add("Univariate Newton Solver", "A tangent step approaches a function root.",
        axes() + path("M17 11 Q21 45 53 45") + path("M18 15 L36 51 M28 35 L44 51",RED,width=2)
        + points([(36,51),(44,51)],RED,2.6))
    add("Multivariate Newton Solver", "Intersecting residual contours converge to a shared root.",
        path("M10 14 Q28 34 54 15 M10 26 Q30 47 54 30 M18 8 Q39 29 20 55 M34 8 Q53 29 39 55",width=1.8)
        + path("M12 49 L25 39 L32 32",RED) + square(32,32,RED,6))
    add("Polar Decomposition", "A sheared transform separates into rotation and stretch.",
        path("M10 11 H29 L24 28 H5 Z") + path("M11 43 L21 33 L31 43 L21 53 Z",RED)
        + rect(40,36,17,18,RED) + path("M19 31 V34 M30 19 H48 V30",width=1.8))
    add("(A op B)^n", "Inputs combine first, then the combined result is raised.",
        rect(9,13,12,12) + circle(15,44,6) + path("M21 19 H30 V32 H39 M21 44 H30 V32")
        + rect(39,25,13,14,RED) + path("M47 16 L53 10 V19",RED))
    add("A^n op B^n", "Each input is raised independently before combination.",
        rect(9,13,12,12) + circle(15,46,6) + path("M21 19 H35 V32 H53 M21 46 H35 V32")
        + path("M22 12 L27 7 V15 M22 39 L27 34 V42",RED) + square(53,32,RED,6))

    # Field and grid operators: red identifies the active sample or kernel.
    add("Accumulate to Index", "Several contributions sum into a destination bin.",
        path("M10 13 L32 35 M32 13 V35 M54 13 L32 35") + points([(10,13),(32,13),(54,13)],INK)
        + arrow(32,35,32,45) + path("M20 43 V54 H44 V43",RED))
    add("Field Argmin Argmax", "The lowest and highest field samples are identified.",
        path("M9 53 H55",width=1.8) + path("M13 48 V33 M25 48 V42 M37 48 V12 M49 48 V25")
        + square(25,42,RED,6) + square(37,12,RED,6))
    add("Normalize Field", "A varied field remaps between common lower and upper bounds.",
        path("M8 54 H56 M8 10 H56",width=1.8) + path("M14 45 V27 M25 45 V16 M37 45 V38 M49 45 V22")
        + path("M14 54 V26 M25 54 V10 M37 54 V43 M49 54 V18",RED,width=2))
    add("Boolean Grid Check", "A grid region contains an active true sample.",
        grid() + path("M29 31 L32 35 L38 26",RED,width=3))
    add("Grid Selection Kernel 2D", "A rectangular kernel selects a subset of cells.",
        grid(8,8,12,4) + rect(20,20,24,24,RED) + dot(32,32,RED,3))
    for name, mark in [
        ("Grid Float Neighbors 2D", circle(32,32,3.5,RED)),
        ("Grid Integer Neighbors 2D", square(32,32,RED,7)),
        ("Grid Vector Neighbors 2D", arrow(27,37,38,26)),
    ]:
        add(name,"A center sample queries its eight neighboring grid cells.",
            grid() + points([(18.5,18.5),(31.5,18.5),(44.5,18.5),(18.5,31.5),(44.5,31.5),(18.5,44.5),(31.5,44.5),(44.5,44.5)],INK,1.7) + mark)
    add("Grid Laplacian 2D", "A grid stencil compares a sample with its direct neighbors.",
        grid() + path("M32 19 V45 M19 32 H45",RED) + square(32,32,RED,5))
    add("Laplacian", "Neighbor differences form a smoothing residual.",
        path("M32 32 L12 16 M32 32 L52 16 M32 32 L12 49 M32 32 L52 49")
        + points([(12,16),(52,16),(12,49),(52,49)],INK) + circle(32,32,7,RED) + path("M28 32 H36",RED))
    add("Harmonic Field", "A scalar field diffuses between fixed source and sink.",
        path("M14 12 Q22 32 14 52 M24 12 Q32 32 24 52 M34 12 Q42 32 34 52 M44 12 Q52 32 44 52",width=1.8)
        + square(10,32,RED,6) + circle(54,32,4,RED))
    add("Set Position by Attribute", "An attribute drives a point to a new position.",
        path("M10 13 H27 V35 H10 Z M14 20 H23 M14 27 H20",width=1.8)
        + dot(18,50,INK,3) + arrow(24,48,49,30) + square(51,28,RED,6))
    add("Looping Coordinates", "A cyclic coordinate path wraps without a discontinuity.",
        path("M8 32 C8 8 28 8 32 32 C36 56 56 56 56 32 C56 8 36 8 32 32 C28 56 8 56 8 32")
        + arrow(45,15,53,22))
    for name, is_lattice, to_index in [
        ("Coordinate of Grid Index",False,False),
        ("Index of Grid Coordinate",False,True),
        ("Coordinate of Lattice Index",True,False),
        ("Index of Lattice Coordinate",True,True),
    ]:
        drawing = path("M11 24 L25 16 L39 24 V40 L25 48 L11 40 Z M11 24 L25 32 L39 24 M25 32 V48",width=1.8) if is_lattice else grid(9,18,9,3)
        drawing += square(25 if is_lattice else 22.5,32 if is_lattice else 31.5,RED,5)
        drawing += path("M48 18 V46 M44 18 H52 M44 46 H52",width=1.8)
        drawing += arrow(42,53,55,53) if to_index else arrow(55,53,42,53)
        add(name,"Spatial coordinates and a flat index convert in the indicated direction.",drawing)

    # Motion, simulation and iterative solvers.
    add("Age Initialize", "A lifetime clock is initialized at its starting point.",
        circle(r=21) + path("M32 32 V17",RED) + dot(32,32,RED,3) + path("M11 8 H20 M15.5 3.5 V12.5",RED,width=2))
    add("Age Update", "Elapsed time advances an element's stored age.",
        circle(r=21) + path("M32 18 V32 H43",RED) + dot(32,32,RED,3) + path("M45 9 L53 12 L51 4",RED))
    add("Age Cull", "An expired lifetime removes the element.",
        circle(r=21) + path("M32 17 V32 H42") + cross(32,44,RED,5))
    add("Derive Velocity", "Displacement between consecutive positions yields velocity.",
        circle(12,42,4) + dot(34,27,INK,4) + path("M16 39 L30 30",dashed=True,width=1.8) + arrow(34,27,54,13))
    add("Velocity Simulation", "A moving point carries its velocity through time.",
        path("M8 49 Q23 48 34 32",dashed=True,width=1.8) + dot(34,32,INK,4) + arrow(34,32,53,12)
        + path("M9 13 H20 M14.5 8 V18",RED,width=1.8))
    add("Geometry Motion Path", "Multiple moving geometry points leave parallel trails.",
        path("M9 48 Q32 48 47 17 M9 37 Q29 37 39 12 M18 54 Q43 53 55 25")
        + points([(47,17),(39,12),(55,25)],RED,3))
    add("Object Motion Path", "A moving object leaves a curved trajectory.",
        path("M8 49 C35 54 17 20 40 24") + rect(41,16,13,13,RED) + path("M41 16 L46 11 H59 V24 L54 29 M54 16 L59 11",RED,width=1.8))
    add("Particle Tracking", "Particle paths converge toward a common target.",
        path("M8 14 Q34 10 49 32 M8 32 H49 M8 50 Q34 54 49 32")
        + points([(15,14),(23,32),(34,45)],RED,2.6) + circle(51,32,5,RED))
    add("Ground Impact Solve", "A ballistic path meets a ground plane at impact.",
        path("M8 49 H56") + path("M10 40 Q29 -4 49 49",RED) + square(49,49,RED,6))
    add("Bounce Reflect", "An incoming trajectory reflects off a surface.",
        path("M8 49 H56") + arrow(13,12,31,47,INK) + arrow(32,47,51,19)
        + path("M32 12 V47",dashed=True,width=1.8))
    add("Sphere Collision", "Two overlapping spheres separate along their contact normal.",
        circle(23,32,16) + circle(43,32,16) + arrow(27,32,14,32) + arrow(39,32,52,32))
    add("Pressure Correction", "Outward corrections expand an enclosed region.",
        circle(r=15) + arrow(32,17,32,6) + arrow(47,32,58,32) + arrow(32,47,32,58) + arrow(17,32,6,32))
    add("Wiggle", "A displaced shape oscillates around its rest position.",
        path("M12 14 H36 V50 H12 Z",dashed=True,width=1.8)
        + path("M22 17 L46 11 L55 46 L32 52 Z") + path("M9 8 Q14 3 20 8 M43 56 Q50 61 56 56",RED))
    add("IK Solver", "A joint chain bends to reach a target handle.",
        path("M10 50 L23 25 L44 33 L53 13") + points([(10,50),(23,25),(44,33)],INK,3)
        + cross(53,13,RED,5) + circle(53,13,7,RED))
    add("Solve XPBD Edge Constraints", "A network solves its compliant edge lengths together.",
        path("M11 15 L32 10 L53 16 L48 49 L17 53 Z M11 15 L48 49 M53 16 L17 53")
        + points([(11,15),(32,10),(53,16),(48,49),(17,53)],INK,2.3)
        + path("M17 53 L48 49",RED,width=4) + arrow(27,40,38,39))
    cloth = path("M12 17 H52 M12 17 V43 Q32 58 52 43 V17 M12 31 Q32 41 52 31 M25 17 V49 M39 17 V49",width=2)
    add("XPBD Solver", "A constrained mesh sags between fixed supports.",
        cloth + square(12,17,RED,6) + square(52,17,RED,6) + arrow(32,25,32,42))
    add("XPBD Solver Repeat", "A compliant mesh advances over repeated time steps.",
        cloth + path("M13 9 H47 M42 4 L47 9 L42 14",RED) + path("M51 54 H17 M22 49 L17 54 L22 59",RED))
    add("XPBD Solver Step", "One time step advances the compliant mesh state.",
        cloth + arrow(20,8,43,8) + path("M49 4 V12",RED))
    add("Iterate Over Edges", "A sequential cursor visits connected mesh edges.",
        path("M10 43 L22 16 L42 45 L54 18") + points([(10,43),(22,16),(42,45),(54,18)],INK,3)
        + path("M22 16 L42 45",RED,width=3.5) + arrow(19,54,44,54))
    add("2D Navier Stokes Solver", "A planar flow curls around a fluid vortex.",
        rect(8,8,48,48) + path("M14 44 C47 51 51 17 33 17 C17 17 17 36 31 36 C40 36 40 26 33 26",RED)
        + path("M14 14 H23 M44 50 H51",width=1.8))
    # Planar fracture and grid utility additions.
    add("2D Cell Fracture", "A planar boundary splits into seed-defined Voronoi cells.",
        path("M10 14 L45 10 L55 28 L49 51 L14 54 L8 36 Z")
        + path("M10 14 L30 30 L8 36 M30 30 L45 10 M30 30 L49 51",RED)
        + points([(17,28),(40,27),(25,44)],INK,2.5))
    add("N-fold Orientation Field", "Equivalent tangent directions align across a surface.",
        path("M8 46 L20 14 L54 20 L44 53 Z M20 14 L44 53 M8 46 L54 20", width=1.8)
        + arrow(22,32,42,32) + arrow(32,42,32,22)
        + arrow(32,32,22,32) + arrow(32,32,32,42))
    add("Tangent Frame Transport", "A tangent vector rotates between two surface planes.",
        path("M7 38 L23 31 L32 44 L16 51 Z M35 16 L49 10 L57 25 L43 31 Z")
        + arrow(13,42,26,39) + arrow(41,24,50,18)
        + path("M22 25 Q29 9 39 13", RED)
        + path("M34 8 L39 13 L33 17", RED))
    return result
