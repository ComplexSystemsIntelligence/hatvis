# 6 Walks, connectivity, and centrality

> Which hyperedges are strongly connected, which vertices hold a system together, and which elements would disconnect it if they failed? This chapter answers these questions with three families of tools.

Source: https://complexsystemsintelligence.github.io/hatvis/book/06-walks-connectivity-and-centrality.html

## Chapter 6
Walks, connectivity, and centrality

Which hyperedges are strongly connected, which vertices hold a system together, and which elements would disconnect it if they failed? This chapter answers these questions with three families of tools. The s-walks of Aksoy et al. measure connectivity at a chosen strength of overlap and yield s-components, s-distances, and the s-betweenness and s-closeness centralities that Nagy et al. used to find the critical elements of a manufacturing space. Random walks on hypergraphs lead to stationary distributions and PageRank. Eigenvector centralities defined on the adjacency tensor and the nonlinear node–edge centralities of Tudisco and Higham make the importance of a group depend on all of its members, and the hyper-core decomposition identifies the densely interacting nucleus of a hypergraph. The examples compare these measures on the wire-harness space and on synthetic hypergraphs.

### 6.1 Problem and idea

In a graph, two edges either share a vertex or not, and a path is a sequence of edges that share vertices. In a hypergraph two hyperedges may share one vertex or ten, and the difference matters. Two production activities that share only the AGV are connected in a weak sense: material passes from one to the other. Two activities that share an operator, a robot, a tool, and a sensor are connected in a strong sense: they form a cell, and a disturbance in one propagates immediately to the other. A path through the hypergraph that uses only single shared vertices is a chain of weak contacts; a path that uses large overlaps is a chain of strong ones. A graph-based distance on the clique expansion or on the ordinary line graph cannot tell them apart.

The idea of Aksoy et al. [[21]] is to make the required overlap a parameter. An s-walk is a sequence of hyperedges in which consecutive hyperedges share at least s vertices (fig. [6.1]). For s=1 this is the usual notion of connectivity; as s grows, only strong overlaps count, the hypergraph falls apart into s-components, and distances and centralities computed at several values of s describe the system at several strengths of interaction. The same idea applies to vertices, which are s-adjacent when they share at least s hyperedges.

![Figure 6.1](https://complexsystemsintelligence.github.io/hatvis/book/main_web9x.svg)

Figure 6.1. s-walks and s-components. Five hyperedges form a chain; consecutive hyperedges share two vertices excepte3and e4, which share one. All five form one 1-component, but the 2-walks stop at the weak link, and the chain splits into two 2-components. The weak link is invisible in the clique expansion, where every overlap produces the same kind of edge.

### 6.2 Theory

#### 6.2.1 Degrees and distributions

The simplest centralities are local. The degree di of a vertex, weighted or not, counts its hyperedges; the strength of a hyperedge, we∑ibie, is its weighted size. Their distributions, together with the distribution of the overlaps |e∩f| of intersecting hyperedges, are the first fingerprint of a hypergraph (fig. [2.5](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#degree-and-size-distributions-of-the-production-example)); empirical hypergraphs typically have heavy-tailed degree distributions, a few typical hyperedge sizes, and overlaps concentrated on one or two vertices [[29], [85]].

#### 6.2.2 s-walks, s-distances, and s-components

An s-walk of length ℓ is a sequence of hyperedges e0,e1,…,eℓ with |et−1∩et|≥s for t=1,…,ℓ; equivalently, a walk in the s-line graph Ls(H) of ([2.3](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-20003r3)). The s-distanceds(e,f) is the length of the shortest s-walk from e to f (infinite if there is none), the s-components are the connected components of Ls(H), and the s-diameter is the largest finite s-distance [[21]]. Only hyperedges of size at least s take part. The vertex versions use the s-line graph of the dual: vertices vi and vj are s-adjacent when cij≥s in ([2.1](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-19001r1)).

The s-components are nested: every (s+1)-component lies inside an s-component, so increasing s refines the partition. hatvis summarizes the refinement in two ways. The s-component profile lists, for s=1,2,…, the number of elements that take part, the number of components, the size and diameter of the largest one, and the number of links of Ls(H); it is a compact fingerprint of how strong the overlaps of a hypergraph are. The s-profile plot draws one column per value of s and one row per hyperedge, colored by the s-component the hyperedge belongs to, with the rows in an order that keeps components contiguous at every level; the plot reads like a dendrogram in which the merging height is the overlap strength.

#### 6.2.3 s-centralities

Any centrality of the s-line graph is an s-centrality of the hypergraph [[21]]. Three are used here. The s-betweenness of a hyperedge is the share of shortest s-walks between other hyperedges that pass through it,

| BCs(e)=∑f≠e≠gσfgs(e)σfgs, | (6.1) |
|---|---|

with σfgs the number of shortest s-walks from f to g and σfgs(e) the number of those through e [[86]], normalized by the number of pairs. The s-closeness is the reciprocal mean s-distance to the reachable elements. Because a hypergraph usually becomes disconnected for s≥2, the harmonics-closeness

| HCCs(e)=1\|Es\|−1∑f∈Es,f≠e1ds(e,f),Es={e:\|e\|≥s}, | (6.2) |
|---|---|

is preferable: unreachable elements contribute zero instead of making the measure undefined [[87]]. The s-eigenvector centrality is the principal eigenvector of the weighted adjacency of Ls(H). Applied to the dual, all three rank vertices.

Nagy et al. [[4]] proposed to rank the elements of a manufacturing space by averaging an s-centrality over the strengths of interaction,

| C¯smax(v)=1smax∑s=1smaxCs(v), | (6.3) |
|---|---|

with C the s-betweenness or the harmonic s-closeness. An element that is central only at s=1 is a broker of weak contacts (a shared transport resource); an element that remains central at s=2 and s=3 is embedded in strongly overlapping activities (a shared competence of a cell). The average rewards both, and the individual values tell them apart. Algorithm [6.1] summarizes the computation.

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/hatvis/book/main_web10x.svg)

#### 6.2.4 Random walks and PageRank

A random walk on a hypergraph moves between vertices through hyperedges. In the walk of Zhou et al. [[35]], a walker at vertex u chooses one of its hyperedges with probability proportional to the weight, we∕du, and then a vertex of that hyperedge uniformly at random. The transition matrix is

| 𝐏=𝐃v−1𝐁𝐖𝐃e−1𝐁𝖳, | (6.4) |
|---|---|

the operator of the random-walk Laplacian ([2.5](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-25002r5)). The walker may stay at its vertex (it can choose itself in the second step), and on a connected hypergraph the stationary distribution is proportional to the weighted degree, πi=di∕∑jdj. Two generalizations matter in practice. Chitra and Raphael [[40]] let the second step depend on edge-dependent vertex weightsγe(v), so that a vertex can be more important in one hyperedge than in another (an author’s contribution to a paper, the relationship score of a requirement in a QFD hyperedge); they showed that with edge-independent weights every hypergraph walk is equivalent to a walk on a weighted clique expansion, so that only edge-dependent weights add genuinely higher-order information. Carletti et al. [[88]] weight the step from u to v by ∑e∋u,v(|e|−1), which favors moves inside large hyperedges. hatvis provides all of them and the simple walk on the clique expansion.

The PageRank [[89]] of a hypergraph walk is the stationary distribution of the walk that follows 𝐏 with probability α and teleports to a random vertex (or to a personalization distribution) with probability 1−α. With the Zhou walk on an unweighted hypergraph, PageRank is close to the normalized degree; with edge-dependent weights it can differ substantially, because a vertex with a high weight in a few important hyperedges collects more probability than a vertex with low weights in many.

#### 6.2.5 Eigenvector centralities

An eigenvector centrality declares a vertex important if it is connected to important vertices. On a graph the definition is the Perron vector of the adjacency matrix; on a hypergraph there are several choices, and they differ in how the importance of the co-members of a hyperedge is combined [[83], [90]].

Clique-expansion eigenvector centrality (CEC). The Perron vector of the clique adjacency 𝐀 of ([2.2](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-19002r2)), 𝐀𝐱=λ𝐱, adds the importance of the co-members: in a hyperedge {u,v,w}, vertex u receives xv+xw.

Z- and H-eigenvector centralities (ZEC, HEC). Benson [[90]] used the adjacency tensor of a k-uniform hypergraph ([2.8](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-26002r8)). The tensor–vector product ([2.9](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-26003r9)) multiplies the importance of the co-members, so in {u,v,w} vertex u receives xvxw, and a hyperedge contributes only if all its other members are important. The Z-eigenvector centrality solves

| 𝒜𝐱k−1=λ𝐱,‖𝐱‖1=1,𝐱>0, | (6.5) |
|---|---|

and the H-eigenvector centrality solves

| 𝒜𝐱k−1=λ𝐱[k−1],𝐱>0, | (6.6) |
|---|---|

where 𝐱[k−1] is the entrywise power. The H-eigenvector of a connected hypergraph is unique by the Perron–Frobenius theory of nonnegative tensors and is found by the iteration of Ng, Qi, and Zhou [[91]], 𝐱←(𝒜𝐱k−1)[1∕(k−1)], normalized. Z-eigenvectors need not be unique; hatvis computes one with the shifted symmetric higher-order power method of Kolda and Mayo [[92]], 𝐱←(𝒜𝐱k−1+α𝐱)∕‖⋅‖1, from the uniform start. Both are defined for uniform hypergraphs; hatvis evaluates ([2.9](https://complexsystemsintelligence.github.io/hatvis/book/02-representations-and-interchange.html#x4-26003r9)) from the incidence lists without forming the tensor.

Nonlinear node and edge centralities. Tudisco and Higham [[83]] rank vertices and hyperedges simultaneously. With positive vectors 𝐱∈ℝn (vertices) and 𝐲∈ℝm (hyperedges) and four positive maps f,g,φ,ψ applied entrywise, they look for

| λ𝐱=g(𝐁𝐖f(𝐲)),μ𝐲=ψ(𝐁𝖳φ(𝐱)). | (6.7) |
|---|---|

A vertex is important if it belongs to important hyperedges, and a hyperedge is important if it contains important vertices; the maps decide how. With all maps the identity, ([6.7]) is the pair of leading singular vectors of 𝐁𝐖1∕2, the hypergraph analogue of the hubs and authorities of HITS (kind="linear"). With φ=ln⁡ and ψ=exp⁡ the importance of a hyperedge is the geometric mean of its members, so a single unimportant member pulls the whole hyperedge down ("log-exp"); with φ(x)=xp, ψ(x)=x1∕p and large p it approaches the maximum, so a hyperedge is as important as its most important member ("max"). Tudisco and Higham prove that, under conditions on the homogeneity degrees of the maps, the positive solution of ([6.7]) is unique and a nonlinear power iteration converges to it; hatvis uses the damped form 𝐱←𝐱⊙g(𝐁 𝐖f(𝐲)), 𝐲←𝐲⊙ψ(𝐁𝖳φ(𝐱)) with normalization. The linear version was used for the electric-car house of quality in section [5.4](https://complexsystemsintelligence.github.io/hatvis/book/05-similarity-based-visualization.html#examples3), where the vertex and the hyperedge centralities rank the requirements and the specifications at the same time.

#### 6.2.6 Hyper-cores

The k-core of a graph is its largest subgraph in which every vertex has degree at least k. Mancastroppa et al. [[93]] generalized it to hypergraphs with a second parameter that controls the size of the interactions. The (k,m)-hyper-core is the maximal subhypergraph in which every vertex belongs to at least k hyperedges that have at least m members inside the core; it is found by repeatedly removing vertices that violate the condition, shrinking the hyperedges accordingly, and discarding hyperedges with fewer than m remaining members. The m-core number Cm(i) is the largest k for which vertex i belongs to the (k,m)-hyper-core, and the hyper-coreness

| R(i)=∑m=2MCm(i)kmax(m),kmax(m)=maxjCm(j), | (6.8) |
|---|---|

combines the core numbers over all interaction sizes. Mancastroppa et al. showed that higher-order processes such as threshold contagion localize in the hyper-cores and that seeding a process in the vertices of highest hyper-coreness is more efficient than seeding by degree.

In a nutshell: Connectivity and centrality

- s-walks: consecutive hyperedges share at least s vertices; s-distance, s-components (nested in s), s-diameter; s-component profile and s-profile plot.
- s-centralities: betweenness ([6.1]), harmonic closeness ([6.2]), eigenvector of Ls(H); averages over s ([6.3]) (Nagy et al.); vertices via the dual.
- Random walks: Zhou ([6.4]) (π∝d), edge-dependent (Chitra–Raphael), Carletti; PageRank.
- Eigenvector family: CEC (sum of co-members), ZEC and HEC (product of co-members, uniform hypergraphs), nonlinear node–edge ([6.7]) (linear, log-exp, max).
- Hyper-cores: (k,m)-cores and hyper-coreness ([6.8]).

### 6.3 Using it in hatvis

s_betweenness(H, s=1, edges=True, normalized=True)

edges

True ranks hyperedges, False ranks vertices (through the dual).

Related

s_closeness, s_harmonic_closeness, s_eigenvector, average_s_centrality(H, func, s_max, edges), s_centrality_table(H, s_values, edges); s_connected_components, s_distance, s_distance_matrix, s_diameter, s_component_profile; plots plot_s_profile, plot_s_walks, plot_ranking.

node_edge_eigenvector(H, kind="linear", p=10)

kind

"linear", "log-exp", "max"; returns the vertex and the hyperedge centralities as two Series.

Related

degree_centrality, edge_strength, clique_eigenvector, z_eigenvector, h_eigenvector, pagerank(H, alpha=0.85, edge_dependent=False), hypercore_numbers(H, m), hypercoreness(H); spectral.transition_matrix(H, kind), spectral.stationary_distribution.

### 6.4 Examples

How strongly are the activities connected? The s-component profile of the wire-harness space is computed for hyperedges and for vertices.

```
print(hv.s_component_profile(H, s_values=range(1, 5)))
print(hv.s_component_profile(H, s_values=range(1, 5), edges=False))

```

Table 6.1. s-component profile of the wire-harness space: number of participating elements (size or degree at leasts), number of s-components, size and diameter of the largest component, and number of links of thes-line graph.

activities (hyperedges)

resources (vertices)

|  |  |  |
|---|---|---|
|  |  |
|  |  |
| s | elem. | comp. | largest | diam. | links | elem. | comp. | largest | diam. | links |
| 1 | 70 | 1 | 70 | 2 | 1031 | 31 | 1 | 31 | 3 | 141 |
| 2 | 70 | 4 | 24 | 3 | 253 | 29 | 1 | 29 | 4 | 73 |
| 3 | 56 | 17 | 12 | 1 | 143 | 28 | 1 | 28 | 5 | 47 |
| 4 | 40 | 29 | 4 | 1 | 14 | 28 | 1 | 28 | 5 | 35 |

Table [6.1] shows two very different behaviors. The activities are all 1-connected, with diameter 2: any two activities are linked through at most one intermediate activity, because the sensors and the AGV touch almost everything. At s=2 they split into four components, the largest with 24 activities, and at s=3 into seventeen, so the strong overlaps are local: the stations are cells, connected to each other only through single shared resources. The resources, in contrast, stay connected for all four values of s while their diameter grows from 3 to 5: they are linked by chains of resources that share several activities, but these chains become long. The s-profile plot of fig. [6.2] shows the refinement for every activity; the vertex s-line graphs of fig. [6.3] show how the links between resources thin out from s=1 to s=2 while the sensors and the crimping competence become the brokers of the remaining strong links.

![Figure 6.2](https://complexsystemsintelligence.github.io/hatvis/book/figures/05_structure/plot_17_s_walks_1.png)

Figure 6.2. s-profile of the 70 activities of the wire-harness space fors=1,…,4. Each row is an activity, each column a value ofs; the color identifies the s-component, and white means that the activity is smaller thansor isolated at that level.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/hatvis/blob/gh-pages/notebooks/auto_examples/05_structure/plot_17_s_walks.ipynb)[Example `plot_17_s_walks.py` in the gallery](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_17_s_walks.html)

![Figure 6.3](https://complexsystemsintelligence.github.io/hatvis/book/figures/05_structure/plot_17_s_walks_2.png)

Figure 6.3. Vertex s-line graphs of the wire-harness resources for s=1(left) and s=2(right): two resources are linked if they share at leastsactivities. Vertex sizes show the betweenness in the line graph, edge widths the number of shared activities.

Critical elements of the manufacturing space. Following Nagy et al. [[4]], the resources are ranked by s-betweenness and harmonic s-closeness for s=1,2,3 and by their averages.

```
table = hv.s_centrality_table(H, s_values=(1, 2, 3), edges=False)
avg_bc = hv.average_s_centrality(H, hv.s_betweenness, s_max=3, edges=False)
avg_hc = hv.average_s_centrality(H, hv.s_harmonic_closeness, s_max=3, edges=False)

```

At s=1 the two sensors S3 and S2 have by far the largest betweenness (0.185 and 0.177), followed by the operators of the assembly stations; the handling sensor S1, although it takes part in 24 activities, has a small betweenness at this level, because it is adjacent to almost every other resource and therefore rarely needed as an intermediary. At s=2 the ranking changes: S2 rises to 0.395, and the crimping competence C7 jumps from rank 11 to rank 2 (0.287), followed by S1 (0.266). The competence is not a broker of weak contacts; it is the element through which the strongly overlapping crimping activities of the four stations are connected. The averages over s=1,2,3 rank S2, C7, S1, and S3 highest by betweenness and S2, S1, C7, S3 by harmonic closeness (fig. [6.4]). The result agrees with the conclusion of the original study that the information and competence elements, not the physical machines, hold the collaborative space together; it also shows why the analysis must be done at several values of s, since C7 would have been missed at s=1.

![Figure 6.4](https://complexsystemsintelligence.github.io/hatvis/book/figures/05_structure/plot_18_wire_harness_centrality_1.png)

Figure 6.4. Critical elements of the wire-harness space:s-betweenness of the resources for s=1(left) and s=2(middle), and harmonic s-closeness averaged over s=1,2,3(right). The crimping competence C7is marginal at s=1and second at s=2.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/hatvis/blob/gh-pages/notebooks/auto_examples/05_structure/plot_18_wire_harness_centrality.ipynb)[Example `plot_18_wire_harness_centrality.py` in the gallery](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_18_wire_harness_centrality.html)

A family of centralities. The eight vertex centralities of sections 6.2.4 to 6.2.6 are compared on a 3-uniform Chung–Lu hypergraph (section [9.2.1](https://complexsystemsintelligence.github.io/hatvis/book/09-higher-order-structure-and-null.html#random-hypergraph-models)) with 40 vertices of heterogeneous expected degree and 70 hyperedges.

```
C = pd.DataFrame({
    "degree": hv.degree_centrality(H),
    "CEC": hv.clique_eigenvector(H),
    "ZEC": hv.z_eigenvector(H),
    "HEC": hv.h_eigenvector(H),
    "linear NEC": hv.node_edge_eigenvector(H, "linear")[0],
    "max NEC": hv.node_edge_eigenvector(H, "max")[0],
    "PageRank": hv.pagerank(H),
    "hyper-coreness": hv.hypercoreness(H),
})
corr = C.corr(method="spearman")

```

The Spearman correlations in fig. [6.5] show three groups. Degree, PageRank, and hyper-coreness agree almost perfectly (degree–PageRank 0.99, degree–hyper-coreness 0.97): on a uniform hypergraph the Zhou walk has the degree as stationary distribution, and PageRank only adds teleportation. CEC, HEC, and the two node–edge centralities form a second group (pairwise correlations 0.93–0.99). ZEC stands apart: its correlation with PageRank is only 0.70 and with degree 0.77. Because ZEC multiplies the importance of the co-members, a vertex of moderate degree whose hyperedges contain other central vertices can outrank a vertex of high degree whose hyperedges are formed with peripheral ones. Which centrality is “right” depends on the process: if a hyperedge contributes only when all its members act (a team that needs everyone, a reaction that needs all reactants), the multiplicative ZEC or the log-exp node–edge centrality is the appropriate model; if any member can transmit (gossip in a group), CEC or PageRank is.

![Figure 6.5](https://complexsystemsintelligence.github.io/hatvis/book/figures/05_structure/plot_19_centrality_family_1.png)

Figure 6.5. Spearman correlations of eight vertex centralities on a 3-uniform Chung–Lu hypergraph with 40 vertices and 70 hyperedges.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/hatvis/blob/gh-pages/notebooks/auto_examples/05_structure/plot_19_centrality_family.ipynb)[Example `plot_19_centrality_family.py` in the gallery](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_19_centrality_family.html)

Hyper-cores. The last example plants a nucleus: eight core vertices c0,…,c7 form 25 hyperedges of three to five members among themselves, and 60 further hyperedges of two or three members are drawn from the core and forty peripheral vertices p0,…,p39.

```
cores = pd.DataFrame({f"m={m}": hv.hypercore_numbers(H, m) for m in range(2, 6)})
R = hv.hypercoreness(H)

```

The core numbers separate the two groups at every interaction size (fig. [6.6]). For m=2 most core vertices have core number 14 (two of them 9 and 10), and the peripheral vertices at most 4; for m=5 only the core vertices remain, with core number 4, because no peripheral vertex takes part in hyperedges of five members. The hyper-coreness ranks exactly the eight core vertices at the top. A degree ranking would mix in peripheral vertices that happen to take part in many small hyperedges; the hyper-core decomposition distinguishes many small interactions from fewer large ones.

![Figure 6.6](https://complexsystemsintelligence.github.io/hatvis/book/figures/05_structure/plot_20_hypercores_1.png)

Figure 6.6. Hyper-core numbers of all vertices form=2,…,5, sorted (left), and the twelve vertices of largest hyper-coreness (right) in a hypergraph with a planted core of eight vertices.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/hatvis/blob/gh-pages/notebooks/auto_examples/05_structure/plot_20_hypercores.ipynb)[Example `plot_20_hypercores.py` in the gallery](https://complexsystemsintelligence.github.io/hatvis/auto_examples/05_structure/plot_20_hypercores.html)

### 6.5 Further reading

Aksoy et al. [[21]] develop the s-walk framework with many applications; HyperNetX [[20]] implements it. Nagy et al. [[4]] apply s-centralities to the analysis and design of manufacturing spaces. Benson [[90]] compares the clique, Z-, and H-eigenvector centralities, and Tudisco and Higham [[83]] introduce the nonlinear node and edge centralities with their existence and uniqueness theory. Random walks on hypergraphs are studied by Zhou et al. [[35]], Chitra and Raphael [[40]], Carletti et al. [[88]], and Hayashi et al. [[39]]. Mancastroppa et al. [[93]] introduce hyper-cores and their role in higher-order processes. Estrada and Rodríguez-Velázquez [[94]] defined early subgraph centralities and clustering coefficients for hypernetworks.
