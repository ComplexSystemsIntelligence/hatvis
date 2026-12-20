> Edges of the minimum spanning tree of a point set (Prim’s algorithm). dissim is an optional dissimilarity matrix of the points (HAT-VIS uses 1-s_ij); by default Euclidean distances are used.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.minimum_spanning_segments.html

# hatvis.plotting.minimum_spanning_segments

hatvis.plotting.minimum_spanning_segments(*points*, *dissim=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/plotting/geometry.html#minimum_spanning_segments)

Edges of the minimum spanning tree of a point set (Prim’s algorithm).

`dissim` is an optional dissimilarity matrix of the points (HAT-VIS uses $1-s_{ij}$); by default Euclidean distances are used. Pairs with infinite dissimilarity are not connected (a forest is returned).
