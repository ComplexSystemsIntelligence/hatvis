> Quality of a layout for hypergraph drawing. stress – normalized stress Σ(d_ij-αδ_ij)^2/Σ d_ij^2 after the optimal scaling α, against the similarity dissimilarities;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.layout.layout_quality.html

# hatvis.layout.layout_quality

hatvis.layout.layout_quality(*H*, *pos*, *pad=0.02*, *measure='jaccard'*, *transitive=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/layout.html#layout_quality)

Quality of a layout for hypergraph drawing.

- `stress` – normalized stress $\sum(d_{ij}-\alpha\delta_{ij})^2/\sum d_{ij}^2$ after the optimal scaling $\alpha$, against the similarity dissimilarities;

- `intrusions` – number of (vertex, hyperedge) pairs in which a non-member lies inside the padded convex hull of the hyperedge;

- `hyperedgeswithintrusions` – their number of distinct hyperedges;

- `meanhullarea` – average area of the padded hulls.
