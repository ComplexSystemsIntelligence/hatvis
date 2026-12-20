> Distance between two hypergraphs. "jaccard": 1-|E_1cap E_2|/|E_1cup E_2| on the sets of hyperedges (as vertex sets; multiplicities ignored);

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.hypergraph_distance.html

# hatvis.similarity.hypergraph_distance

hatvis.similarity.hypergraph_distance(*H1*, *H2*, *kind='jaccard'*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/similarity.html#hypergraph_distance)

Distance between two hypergraphs.

`kind`

- `"jaccard"`: $1-|E_1\cap E_2|/|E_1\cup E_2|$ on the sets of hyperedges (as vertex sets; multiplicities ignored);

- `"hamming"`: normalized Hamming distance of the clique-expansion adjacency patterns on the union of the vertex sets;

- `"spectral"`: Euclidean distance between the sorted spectra of the normalized Laplacians, padded to equal length (cf. Surana, Chen and Rajapakse 2023);

- `"degree"`: $\ell_1$ distance of the normalized degree distributions.

## Examples using `hatvis.similarity.hypergraph_distance`

!

[Comparing two versions of a production system](https://complexsystemsintelligence.github.io/hatvis/auto_examples/11_temporal/plot_39_comparing_systems.html)

Comparing two versions of a production system
