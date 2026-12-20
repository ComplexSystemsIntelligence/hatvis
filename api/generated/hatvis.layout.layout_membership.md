> Membership-aware layout (new in hatvis). Each iteration performs one SMACOF step of stress majorization towards the similarity dissimilarities δ_ij (de Leeuw 1977;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.layout.layout_membership.html

# hatvis.layout.layout_membership

hatvis.layout.layout_membership(*H*, *init='similarity'*, *n_iter=300*, *strength=0.25*, *margin=0.04*, *measure='jaccard'*, *transitive=True*, *check_every=10*, *pad=0.02*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/layout.html#layout_membership)

Membership-aware layout (new in hatvis).

Each iteration performs one SMACOF step of stress majorization towards the similarity dissimilarities $\delta_{ij}$ (de Leeuw 1977; Gansner, Koren and North 2004), followed by a projection step: for every hyperedge $e$ with centroid $\mathbf{c}_e$ and radius $\rho_e=\max_{j\in e}\|\mathbf{y}_j-\mathbf{c}_e\|+\text{margin}$, every non-member inside the disc is moved a fraction `strength` of the way to its boundary. Every `check_every` iterations the number of intrusions (non-members inside the padded convex hull of a hyperedge, see [`layout_quality()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.layout.layout_quality.html#hatvis.layout.layout_quality)) is counted, and the iterate with the fewest intrusions (ties: the later one) is returned. The positions therefore keep the meaning of the HAT-VIS layout while hulls enclose fewer foreign vertices; `init` may also be a layout dict (e.g. a Sammon mapping).
