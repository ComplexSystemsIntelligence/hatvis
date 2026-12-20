> Plausibility score of a candidate vertex set as a hyperedge. "mean_jaccard": mean pairwise Jaccard similarity of the members’ hyperedge sets; "min_cooccurrence": the smallest number of hyperedges shared by a pair of members;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.hyperedge_score.html

# hatvis.learning.hyperedge_score

hatvis.learning.hyperedge_score(*H*, *candidate*, *method='mean_jaccard'*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/learning.html#hyperedge_score)

Plausibility score of a candidate vertex set as a hyperedge.

`"mean_jaccard"`: mean pairwise Jaccard similarity of the members’ hyperedge sets; `"min_cooccurrence"`: the smallest number of hyperedges shared by a pair of members; `"adamic_adar"`: mean pairwise Adamic–Adar index on the clique expansion.
