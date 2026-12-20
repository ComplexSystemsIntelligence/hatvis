> Sammon mapping (Sammon 1969) of a dissimilarity matrix. Minimizes E=frac1Σ_i<jδ_ijΣ_i<jfrac(δ_ij-d_ij)^2δ_ij with Sammon’s diagonal Newton step and step halving;

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.layout.sammon.html

# hatvis.layout.sammon

hatvis.layout.sammon(*D*, *dim=2*, *init=None*, *max_iter=500*, *tol=1e-09*, *max_halves=20*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/layout.html#sammon)

Sammon mapping (Sammon 1969) of a dissimilarity matrix.

Minimizes $E=\frac{1}{\sum_{i<j}\delta_{ij}}\sum_{i<j}\frac{(\delta_{ij}-d_{ij})^2}{\delta_{ij}}$ with Sammon’s diagonal Newton step and step halving; small dissimilarities are preserved more faithfully than by classical MDS. Returns the configuration and the final stress.
