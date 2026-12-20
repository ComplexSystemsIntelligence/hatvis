> Draw a hypergraph as vertices with hyperedge outlines. Vertex positions; otherwise the named layout is computed ("similarity" = HAT-VIS, "force" = HyperGodot, "membership", "circular", "spectral", "radial", "bipartite", "grid").

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.draw_hypergraph.html

# hatvis.plotting.draw_hypergraph

hatvis.plotting.draw_hypergraph(*H*, *pos=None*, ***, *layout='similarity'*, *style='hull'*, *ax=None*, *node_color=None*, *node_size=None*, *size_by='degree'*, *edge_color=None*, *edge_width=None*, *width_by='weight'*, *group=None*, *group_styles=None*, *fill=True*, *alpha=0.13*, *pad=0.03*, *pad_step=0.45*, *labels=True*, *label_size=9*, *edge_labels=False*, *legend=None*, *edges=None*, *highlight=None*, *random_state=0*, *title=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/nodelink.html#draw_hypergraph)

Draw a hypergraph as vertices with hyperedge outlines.

Parameters:

**H**`Hypergraph`

**pos**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

Vertex positions; otherwise the named `layout` is computed (`"similarity"` = HAT-VIS, `"force"` = HyperGodot, `"membership"`, `"circular"`, `"spectral"`, `"radial"`, `"bipartite"`, `"grid"`).

**style**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

`"hull"` – padded convex hulls with concentric padding per vertex (HyperGodot); `"smooth"` – the same with rounded corners; `"bubble"` – implicit isocontours that avoid non-members; `"ellipse"` – minimum-volume enclosing ellipses; `"polygon"` – filled convex polygons of the members (no padding); `"star"` – spokes from a hyperedge hub (the extra-node / star-expansion drawing); `"mst"` – minimum spanning tree of the members.

**node_color, node_size, size_by**`vertex``colors` (`value`, `mapping`, `Series` or `a`

`node_data` column) and sizes (`size_by="degree"` scales with the degree).

**edge_color, edge_width, width_by**`hyperedge``colors` (`None`: `palette`, `or``an`

`edge_data` column for categorical colors) and line widths (`width_by="weight"` or a Series such as a centrality).

**group**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

`edge_data` column whose values select the line style (solid, dashed, …), the comparative view of HyperGodot.

**edges**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Draw only these hyperedges (vertices are all drawn).

**highlight**`vertex``label`, `optional`

Draw only the hyperedges that contain this vertex in color, the others in light gray (the vertex filter of HyperGodot / ego view of HAT-VIS).

## Examples using `hatvis.plotting.draw_hypergraph`

!

[A first hypergraph: incidence matrix, dual and degrees](https://complexsystemsintelligence.github.io/hatvis/auto_examples/01_representations/plot_01_quickstart.html)

A first hypergraph: incidence matrix, dual and degrees

!

[What the clique expansion forgets](https://complexsystemsintelligence.github.io/hatvis/auto_examples/01_representations/plot_02_projection_loss.html)

What the clique expansion forgets

!

[Six layouts of the same hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/03_node_link/plot_09_layouts.html)

Six layouts of the same hypergraph

!

[Seven ways to draw a hyperedge](https://complexsystemsintelligence.github.io/hatvis/auto_examples/03_node_link/plot_10_hyperedge_styles.html)

Seven ways to draw a hyperedge

!

[Comparing groups: human and machine work](https://complexsystemsintelligence.github.io/hatvis/auto_examples/03_node_link/plot_11_groups.html)

Comparing groups: human and machine work

!

[Membership-aware layout: similarity with fewer intrusions](https://complexsystemsintelligence.github.io/hatvis/auto_examples/04_similarity/plot_16_membership_layout.html)

Membership-aware layout: similarity with fewer intrusions

!

[Frequent itemsets as a hypergraph](https://complexsystemsintelligence.github.io/hatvis/auto_examples/07_patterns/plot_25_itemset_hypergraph.html)

Frequent itemsets as a hypergraph

!

[Covering and hitting: minimal monitoring sets](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_31_sensor_placement.html)

Covering and hitting: minimal monitoring sets

!

[Acyclic hypergraphs and join trees](https://complexsystemsintelligence.github.io/hatvis/auto_examples/09_problems/plot_32_acyclicity.html)

Acyclic hypergraphs and join trees

!

[Comparing two versions of a production system](https://complexsystemsintelligence.github.io/hatvis/auto_examples/11_temporal/plot_39_comparing_systems.html)

Comparing two versions of a production system
