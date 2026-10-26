# nodebpy Algorithm Implementation Guide for LLMs

Updated: 2026-10-23

## 1. Purpose, scope, and evidence

Use this guide to translate algorithms into nodebpy Python source for Blender Geometry Nodes. The default deliverable is source; do not launch Blender, instantiate/build the group, install dependencies, or claim runtime validation unless requested.

This revision consolidates the previous guide and adds lessons from `a3d_straight_skeleton.py`. It is an implementation handoff, not an exhaustive API reference or a certification of the algorithm.

Evidence levels:

- **Source-observed:** syntax or structure present in the supplied straight-skeleton source. This proves usage in a source file, not successful execution.
- **Inherited:** guidance recorded in the previous implementation guide, including references to `NODEBPY_GUIDE.txt`, `largest_rectangle.py`, and quad-fill examples. Those underlying files are absent from this snapshot, so their claims have not been independently rechecked.
- **Recommendation:** authoring or algorithm-design practice inferred from the available material.
- **Runtime-verified:** reserve this label for actual results from a stated Blender/nodebpy version and stated test cases. No such verification was performed for this revision.

When exact signatures are uncertain, inspect the installed nodebpy reference or a Nodes-to-Code export from the target version. Do not invent an API or silently upgrade inherited observations into verified facts.

## 2. The fundamental mental model

nodebpy constructs a graph. Python expressions involving sockets create nodes and links; they do not evaluate Blender geometry in Python.

| Kind of value | Meaning | Appropriate use |
|---|---|---|
| Python constant | Construction-time number, string, tuple, or option | Labels, fixed settings, graph structure |
| Node or socket | A graph object or connection endpoint | Constructing and wiring nodes |
| Field | Expression evaluated by a consuming node on a geometry/domain | Per-point positions, masks, attributes |
| Sample/reduction output | A value derived from explicit source geometry | Indexed lookup or event selection; still not a Python value |
| Geometry socket | Runtime geometry and its attributes | State, transformations, topology |

A Python `for` creates repeated graph structure. A Repeat zone performs runtime iterations. Fields perform per-element work in parallel. Never use Python `if`, `and`, `or`, or ordinary Python iteration to evaluate runtime socket values. Use supported graph comparisons, boolean operators, switches, and zones.

Use `math` for Python constants such as `math.pi`, not as an assumed implementation of `math.sin(socket)`. Only use socket methods supported by the relevant socket type.

## 3. Choose the project construction pattern

### Reusable project groups: CustomGeometryGroup

The straight-skeleton source uses this pattern. Prefer it when extending the A3D modular project:

```python
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class A3DExample(CustomGeometryGroup):
    _name = "A3D_Example"
    _color_tag = "GEOMETRY"
    _tree_properties = {
        "description": "Describe the input contract and resulting geometry.",
        "default_group_node_width": 220,
    }

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry")
        result = tree.outputs.geometry("Result")
        geometry >> result
```

Construct nodes inside `_build_group`; do not add a nested standalone `g.tree(...)` context there. Defining a class, importing it, instantiating it, and evaluating its graph are distinct actions.

### Standalone group builders

The inherited guide also records:

```python
from nodebpy import geometry as g


def build(name="Example"):
    with g.tree(name, clear=True) as tree:
        geometry = tree.inputs.geometry("Geometry")
        geometry >> tree.outputs.geometry("Geometry")
    return tree
```

Use this when the requested artifact is a standalone builder. Helpers that create nodes must execute inside the active construction context. Do not append a call to `build()` or a direct-execution entry point unless requested. `clear=True` can replace an existing group's contents when the builder is executed; choose the target name deliberately.

## 4. Node construction, sockets, and links

| Pattern | Meaning / evidence |
|---|---|
| `g.SetPosition(geometry=geo, position=field)` | Constructor keyword wiring; source-observed |
| `node.i.socket_name` | Input endpoint; inherited |
| `node.o.socket_name` | Output endpoint; source-observed |
| `source >> destination` | Link or pipeline; source-observed |
| `g.SampleIndex.point.vector(...)` | Domain/data-type variant; source-observed |
| `g.StoreNamedAttribute.edge.integer(...)` | Domain/data-type variant; source-observed |
| `with g.Frame("Stage"):` | Visual organization during construction; source-observed |

Prefer constructor keywords and explicit `.o` outputs where routing is ambiguous. A node instance may be accepted as a source through inferred outputs, but this does not establish which output every node will choose.

Source-observed explicit outputs include:

```python
position = g.Position().o.position
index = g.Index().o.index
sample = g.SampleIndex.point.vector(geometry, g.Position(), index)
value = sample.o.value
bounds = g.BoundingBox(geometry=geometry)
minimum = bounds.o.min
maximum = bounds.o.max
```

Do not confuse `.i` with `.o`, guess normalized socket names, or extrapolate a constructor's positional argument order from another node. Generated source can use compact positional forms; maintainable new source should make important arguments explicit.

## 5. Supported expression patterns and switches

The straight-skeleton source uses arithmetic, comparisons, `&`, `|`, `~`, `abs(...)`, `.min(...)`, `.max(...)`, vector components `.x`/`.y`, `.dot(...)`, `.length()`, and `.normalize()`. The inherited guide additionally records other numeric methods; verify them before use in a target installation.

Source-observed switch style:

```python
selected = condition.switch.float(false_value, true_value)
selected_geometry = condition.switch.geometry(false_geometry, true_geometry)
selected_index = condition.switch.integer(false_index, true_index)
```

The source also uses named `true=` and omitted defaults. For new code, prefer explicit branches when practical. The false/true interpretation is supported by how the source uses switches, but exact signatures and defaults remain version-dependent.

Avoid Python equality as an assumed graph comparison. The source uses explicit integer comparisons:

```python
same = g.Compare.integer.equal(a, b).o.result
```

Do not assume a Switch prevents evaluation of an unsafe expression in another branch. Protect denominators, invalid samples, and empty reductions independently.

## 6. Fields have a consuming geometry and domain

A field is not permanently bound to the geometry where its Python expression was written. Its consumer determines evaluation context.

For every important expression, track:

1. Which geometry evaluates it?
2. On which domain: point, edge, face, spline, or another domain?
3. Does an index refer to that geometry or a different source?
4. Does a topology-changing operation occur before consumption?
5. Must a value be captured or stored before that operation?

`g.NamedAttribute.integer("sk_next").o.attribute` is a lookup on the consuming geometry, not a snapshot of an earlier geometry. Explicit sampling supplies a source geometry, but its index expression can still be evaluated in the destination context.

Write state updates as deliberate stages. If several mutations must use the same old state, sample/capture their inputs from that state before writing. If later fields intentionally read updated state, preserve that ordering explicitly. Do not infer snapshot behavior from Python assignment alone.

## 7. Attributes are a state schema

Store required attributes on the geometry that will consume them. Use exact names, types, and domains consistently.

The straight-skeleton source provides this useful separation:

| Attribute family | Role |
|---|---|
| `sk_next`, `sk_prev` | Current wavefront adjacency |
| `sk_eid` | Original polygon-edge identity |
| `sk_idx` | Index mapping saved before filtering |
| `sk_dir`, `sk_vel` | Edge direction and vertex velocity |
| `sk_start`, `sk_start_t` | Start position/time for an unfinished trajectory |
| `sk_dead`, `sk_collapsed`, `sk_spike`, `sk_reflex` | Temporary status and event classification |
| `sk_tedge` | Edge-event candidate time |
| `offset` | Public point attribute: inward distance / event time |
| `facet_a`, `facet_b` | Public edge attributes: adjacent facet identities |
| `is_boundary` | Public edge attribute: outline classification |

Use a private prefix for working attributes. Do not assume attributes survive every conversion, join, extrusion, deletion, or merge with the intended meaning. Ensure every output branch initializes required public attributes. Remove temporary attributes deliberately; the source explicitly removes `sk_first_point`, which does not prove that every private attribute is removed.

## 8. Repeat zones: name-first items and explicit state

Use the name-first pattern observed directly in the straight-skeleton source. This supersedes the conflicting value-first examples in the previous guide.

```python
repeat = g.RepeatZone(iterations)
wavefront = repeat.items.geometry("Wavefront", initial_geometry)
history = repeat.items.geometry("Skeleton")
time = repeat.items.float("Offset")

# Construct next_geometry, next_history, and next_time here.
next_geometry >> wavefront.next
next_history >> history.next
next_time >> time.next

result_geometry = wavefront.result
```

| Handle | Role |
|---|---|
| `.initial` | Initial-state endpoint, as recorded in the inherited guide |
| `.current` | State read during the iteration |
| `.next` | State written for the next iteration |
| `.result` | Final state consumed outside the zone |

The source initializes some items by omission. Verify defaults before relying on them; use explicit initial values where supported and useful.

Carry all sequential dependencies through zone items. Read `.result` after the zone. A fixed iteration count is a budget, not proof of convergence. Define behavior after exhaustion, after no valid event, and after empty state. No-event iterations must not generate invalid geometry or advance time spuriously.

## 9. Process independent elements with the correct zone

The source processes each input curve independently:

```python
for_each = g.ForEachGeometryElementZone(
    geometry=prepared_curves,
    domain="CURVE",
)
polygon = for_each.input.o.element

# Construct polygon_result from this element.
polygon_result >> for_each.generation.input
combined_result = for_each.generation.output
```

This is a source-observed API shape. Do not replace it with unverified `.main_items` or `.generated_items` syntax from another API version.

Store original index offsets before isolating elements when results must refer back to the original input. Independent polygons are not equivalent to polygons with holes: separate per-curve processing does not model interactions between boundaries.

## 10. Stable identity versus current index

An element index is its location in a particular geometry at a particular stage. It is not a permanent identity.

For topology-changing algorithms, distinguish:

- Original input IDs used for output attribution.
- Current compact indices used for sampling and adjacency.
- Filtered candidate indices used for event search.
- Generated element indices introduced by splitting or joining.

The source saves `sk_idx` before filtering reflex vertices so a selected candidate can map back to the wavefront. It also computes remapped adjacency using a trailing accumulation of survivor flags before deleting points.

Recommended deletion sequence:

1. Mark removed elements on the old geometry.
2. Compute old-to-new indices for survivors.
3. Resolve references that point at removed elements according to the algorithm.
4. Sample and store remapped adjacency while the old indexing still exists.
5. Delete elements.
6. Use the new indexing only on the compacted geometry.

A prefix sum maps surviving indices; it does not by itself repair a link to a deleted element. For splits, update reciprocal links, allocate the new index consistently with join order, and initialize every required attribute on the new point.

## 11. Parallel candidate search and deterministic selection

The source generates a product-sized point cloud to evaluate reflex-vertex/edge pairs. For a conceptual table with `columns` entries per row:

```python
row = index // columns
column = index - row * columns
```

These are runtime fields, not Python loops. Protect the zero-column case. Candidate indices belong to the candidate geometry; map them back before editing state.

Separate candidate validity, candidate score/time, reduction, and winner identity. The source uses large finite sentinels, minimum statistics, and lowest-index selection among minima. Treat sentinel magnitudes as implementation choices, not universal constants.

Recommendations:

- Define the no-candidate result before consuming a reduction.
- Select deterministically among ties.
- Distinguish exact equality, tolerance-based coincidence, and simultaneous-event handling.
- Do not claim that deterministic one-at-a-time processing proves correct handling of simultaneous geometric events.
- Avoid floating-point encoding of large integer IDs; precision can destroy uniqueness.

For `r` reflex vertices and `n` edges, a product candidate set has `r*n` points per iteration. Repeated across many events, this can dominate runtime and memory. Python source length is not a useful estimate of graph evaluation cost.

## 12. Event-driven geometry: structure and invariants

The straight-skeleton source illustrates this architecture:

1. Isolate a polygon, project positions to XY, and normalize traversal from signed area.
2. Initialize adjacency, edge identities, directions, and trajectory starts.
3. Compute wavefront velocities, reflex classification, and spike status.
4. Compute edge and split candidates, then select an event.
5. Advance the wavefront by the selected time increment.
6. Apply the edge-collapse or split topology update.
7. Emit completed skeleton segments and handle collapsed components.
8. Remap links, delete dead elements, and carry geometry/history/time onward.
9. Emit remaining trajectories, optionally join the boundary, merge, and restore original facet indexing.

Recommended invariants to design and inspect:

- Every live adjacency index is in range.
- Reciprocal next/previous links agree within each live cycle.
- Current topology and original edge identity remain distinct.
- Event times and cumulative offset have defined finite behavior.
- Generated points have complete state attributes.
- Emitted segments use the intended start/end times and facet identities.
- No-event and exhausted-budget states have explicit output semantics.

The source description says closed planar XY polygons, concavity supported, no holes. These are its declared contract, not runtime-verified guarantees. Do not generalize this implementation to arbitrary 3D curves, holes, self-intersections, or exact robust computational geometry without additional work.

## 13. Numerical safeguards and source-specific cautions

Use separate tolerances for quantities with different units: distances, times, dot products, and determinants. Document whether each threshold is absolute or scale-relative.

Guard zero-length edges, normalization, nearly parallel lines, near-opposite edge directions, empty geometry, invalid indices, and zero denominators. Clamping a denominator with `.max(epsilon)` is appropriate only when its expected sign permits it; signed denominators may require a sign-preserving policy.

Do not copy these source details without review:

- `math_2 = tolerance.max(diagonal * 0.00001)` is followed by `math_2.node.mute = True`. The mute setting means the apparent scale-aware expression is not reliable evidence of the effective runtime tolerance. Inspect the target graph before asserting its behavior.
- Some potentially singular expressions are placed behind switches. This alone does not establish safe evaluation.
- Large finite sentinels and float-based index selection depend on numeric range and precision.
- The repeat budget is `4 * point_count + 4`; the source provides no proof that this is sufficient for all supported inputs.
- Final Merge by Distance can change topology and combine attributes. Proximity alone does not prove that merged vertices share compatible facet/time semantics.

These are review points, not confirmed runtime failures. Do not silently reproduce a suspicious generated expression as a recommended algorithm.

## 14. Output interfaces are part of the algorithm

Expose clear names, descriptions, defaults, and supported interface metadata. The source uses `min_value=0.0` and `subtype="DISTANCE"` for Tolerance.

Public geometry and field outputs must agree. A named-attribute field output must be evaluated on the corresponding output geometry and intended domain. Merely declaring a field output does not attach data to arbitrary downstream geometry.

For the straight skeleton, document:

| Output | Intended interpretation |
|---|---|
| Skeleton | Mesh edges representing trajectories, plus optional outline |
| Offset | Point-domain inward distance/event time; usable as roof height under the stated model |
| Facet A / Facet B | Edge-domain identities of adjacent original polygon edges |
| Is Boundary | Edge-domain outline flag |

The source uses `-1` as an outside facet sentinel and adjusts nonnegative local facet indices using each curve's original point offset. Preserve the sentinel when remapping. Verify orientation and identity conventions for reversed curves and multiple splines.

Where supported by the target API, declare field-output domains explicitly. The existing source's descriptions convey intended domains, but its output declarations do not explicitly set all of them.

## 15. Reusable dependencies and capture items

Inherited modular-group examples import custom group classes and instantiate them with exact interface names:

```python
from .a3d_resample_curve_sharp import A3DResampleCurveSharp

# Inside _build_group:
resampled = A3DResampleCurveSharp(Curve=curve, Length=length)
```

A relative import requires an appropriate package layout. Class import does not prove automatic group building, dependency ordering, or lookup of an existing Blender datablock. Verify dependency outputs rather than guessing names such as `.o.mesh`.

The previous guide also records capture-item syntax:

```python
capture = g.CaptureAttribute.point(geometry=geometry)
item = capture.items.vector("Tangent", tangent_field)
captured_geometry = capture.o.geometry
captured_tangent = item.output
```

This is inherited, not newly observed in the straight-skeleton source. Capture items and Repeat-zone items have different semantics; do not exchange `.output` and `.current`/`.next`/`.result`.

## 16. Authoring workflow and validation levels

Before coding, specify the input contract, output schema, index spaces, field domains, algorithm stages, state invariants, degeneracy policy, and runtime budget. Choose graph APIs from evidence. Organize complex stages with helpers and frames; prefer meaningful names over generated names such as `switch_17` in newly authored code.

Review source for unresolved API assumptions and dataflow errors without building the tree. Report validation precisely:

- **Source review:** inspected code and references only.
- **Python syntax check:** parsed source; does not establish import/API correctness.
- **Construction check:** built the graph in a named Blender/nodebpy version.
- **Runtime check:** evaluated stated inputs and inspected output geometry/attributes.
- **Algorithm comparison:** compared against stated expected results or an independent implementation.

Perform construction/runtime checks only when requested. If authorized, useful straight-skeleton cases include both windings of a triangle and rectangle, symmetric simultaneous collapses, a concave polygon requiring a split, multiple independent curves, Include Boundary on/off, very small/large scales, near-collinear edges, repeated points, and empty inputs. Check topology, time values, and facet IDs as well as appearance. Unsupported inputs should follow a declared policy.

## 17. Final LLM checklist

- [ ] Use the requested CustomGeometryGroup or standalone-builder form.
- [ ] Construct every graph-producing helper in the active context.
- [ ] Ground node variants, socket names, and argument order in evidence.
- [ ] Use name-first Repeat items; wire every next state and consume final results.
- [ ] Identify the consumer geometry/domain for every important field.
- [ ] Preserve values before topology changes when a snapshot is required.
- [ ] Keep original IDs, compact indices, and candidate indices distinct.
- [ ] Repair and remap adjacency before deleting or reordering elements.
- [ ] Initialize attributes on all generated branches and output components.
- [ ] Define ties, no-event behavior, empty geometry, and budget exhaustion.
- [ ] Guard numerical operations independently of branch selection.
- [ ] Review muted nodes, sentinels, defaults, and float-encoded indices.
- [ ] Document public attribute domains and sentinel meanings.
- [ ] Distinguish declared support, source observations, and runtime verification.
- [ ] Return source without unsolicited execution or claims of testing.

## 18. Reusable implementation prompt

> Implement my algorithm as nodebpy Python source for Blender Geometry Nodes, following this implementation guide and supplied project examples. For reusable A3D groups, use CustomGeometryGroup and _build_group(self, tree: TreeBuilder[GeometryNodeTree]). Treat Python as graph construction and socket expressions as runtime fields. Use evidenced typed variants, explicit outputs where ambiguous, and exact custom-group interface names. Track each field's consuming geometry/domain. Use name-first Repeat items with current/next/result state and the evidenced ForEachGeometryElementZone API when needed. Keep stable IDs separate from mutable indices; preserve snapshots and remap topology deliberately. Specify numerical tolerances, invalid/empty cases, ties, termination, and output attribute semantics. Do not invent signatures or treat generated source as proof of algorithm correctness. Flag unsupported assumptions. Output source only unless I ask for explanation. Do not launch Blender, build/evaluate the tree, install dependencies, or claim runtime validation unless I explicitly request it.

## Sources and limitations

Directly reviewed for this revision:

- `sources/NODEBPY_LLM_IMPLEMENTATION_GUIDE.md` — previous guide, including inherited references and conflicting Repeat examples.
- `sources/a3d_straight_skeleton.py` — current source-observed API usage and event/topology architecture.

Earlier references named in the previous guide are not present in this local project snapshot. This revision does not claim access to the project's entire historical conversation or to all previously developed implementations. No Blender execution, node-tree construction, or runtime algorithm validation was performed. Synced files under `sources/` were left unchanged.
