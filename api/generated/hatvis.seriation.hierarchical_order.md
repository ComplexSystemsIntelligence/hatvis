> Leaf order of a hierarchical clustering of the rows (or columns), optionally with optimal leaf ordering. For 0/1 data the Jaccard distance is used by default;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.seriation.hierarchical_order.html

# hatvis.seriation.hierarchical_order

hatvis.seriation.hierarchical_order(*X*, *metric='jaccard'*, *method='average'*, *axis=0*, *optimal=True*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/seriation.html#hierarchical_order)

Leaf order of a hierarchical clustering of the rows (or columns), optionally with optimal leaf ordering.

For 0/1 data the Jaccard distance is used by default; real-valued data use `metric="braycurtis"` (a weighted Jaccard-type distance) when `metric="jaccard"`.
