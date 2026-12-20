> Hypergraph analysis and visualization toolbox: representations, interchange (HIF), similarity-based (HAT-VIS) and force-directed (HyperGodot) layouts, matrix and set views, s-walk centralities, clustering, frequent patterns, motifs, null models, combinatorial problems, dynamics and learning on hypergraphs.

Source: https://complexsystemsintelligence.github.io/hatvis/

# hatvis: hypergraph analysis and visualization in Python

![hatvis](https://complexsystemsintelligence.github.io/hatvis/_images/banner.png)

**hatvis** is a Python toolbox for the analysis and visualization of hypergraphs, the natural model of interactions that join more than two entities at once. It is the Python successor of two tools of the Abonyi group at the University of Pannonia, the MATLAB-based **HAT-VIS** (similarity-based hypergraph visualization) and the interactive **HyperGodot** viewer, and it integrates the hypergraph methods of the group’s work on quality function deployment and on collaborative manufacturing spaces with the most useful methods of the wider literature. Data move to and from HyperNetX, XGI and Hypergraphx through converters and the Hypergraph Interchange Format (HIF).

Representations

Incidence matrices, weighted, fuzzy, directed and temporal hypergraphs; clique and star expansions, s-line graphs, Laplacians, tensors.

[hatvis.representations](https://complexsystemsintelligence.github.io/hatvis/api/representations.html)

Interchange

HIF, HyperGodot and SPMF files, CSV and Excel; converters to HyperNetX, XGI and Hypergraphx.

[hatvis.io](https://complexsystemsintelligence.github.io/hatvis/api/io.html)

Visualization

Seriated incidence matrices, PAOH and UpSet views, hulls, isocontours, ellipses, stars and trees; HAT-VIS, HyperGodot and membership-aware layouts; an interactive HTML viewer.

[hatvis.plotting](https://complexsystemsintelligence.github.io/hatvis/api/plotting.html)

Structure and centrality

s-walks and s-components, s-betweenness and s-closeness, tensor and nonlinear node-edge eigenvector centralities, PageRank, hyper-cores.

[hatvis.centrality](https://complexsystemsintelligence.github.io/hatvis/api/centrality.html)

Clustering and patterns

Hypergraph modularity and Louvain, spectral and co-clustering, FM partitioning; frequent itemsets, rules, validated hyperedges.

[hatvis.community](https://complexsystemsintelligence.github.io/hatvis/api/community.html)

Problems, dynamics, learning

Covering and transversals, acyclicity and join trees, directed hyperpaths, QFD; contagion and consensus; label spreading and HGNN.

[hatvis.problems](https://complexsystemsintelligence.github.io/hatvis/api/problems.html)

## Quick start

```bash
pip install hatvis

```

```python
import hatvis as hv
from hatvis.plotting import draw_hypergraph, plot_incidence

H = hv.Hypergraph({"e1": ["v1", "v2", "v3"], "e2": ["v1", "v2", "v4"], "e3": ["v3", "v4", "v5"]})
H.degrees()                         # pandas Series indexed by the vertices
hv.vertex_similarity(H, transitive=True)   # HAT-VIS similarity
hv.s_betweenness(H, s=2)            # s-walk centrality of the hyperedges

draw_hypergraph(H, layout="membership", style="smooth")
plot_incidence(H, order="barycentric")
hv.to_html(H, "my_hypergraph.html")  # interactive viewer

```

## Where to go next

- [Installation](https://complexsystemsintelligence.github.io/hatvis/installation.html): requirements and optional extras.

- [Example gallery](https://complexsystemsintelligence.github.io/hatvis/auto_examples/index.html): the **example gallery**, one runnable script per method; every example prints the numbers quoted in the book and can be opened as a Jupyter notebook.

- [The book](https://complexsystemsintelligence.github.io/hatvis/book.html): the **book***Hypergraph Analysis and Visualization in Python*: theory in one notation, algorithm boxes, and the same examples.

- [API reference](https://complexsystemsintelligence.github.io/hatvis/api/index.html): the API reference.

- [Migration guide](https://complexsystemsintelligence.github.io/hatvis/migration.html): coming from HAT-VIS, HyperGodot or another package.
