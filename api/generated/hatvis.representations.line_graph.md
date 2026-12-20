> The s-line graph L_s(H) of the hyperedges (Aksoy et al. 2020). Its vertices are the hyperedges with |e|≥ s; two hyperedges are adjacent if they share at least s vertices. The edge attribute weight is |ecap f| (weighted=True).

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.representations.line_graph.html

# hatvis.representations.line_graph

hatvis.representations.line_graph(*H*, *s=1*, *weighted=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/representations.html#line_graph)

The $s$-line graph $L_s(H)$ of the hyperedges (Aksoy et al. 2020).

Its vertices are the hyperedges with $|e|\ge s$; two hyperedges are adjacent if they share at least $s$ vertices. The edge attribute `weight` is $|e\cap f|$ (`weighted=True`). For $s=1$ it is the ordinary line graph of the hypergraph.
