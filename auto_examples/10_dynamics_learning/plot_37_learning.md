> With labels for only a few vertices, hypergraph label spreading (Zhou et al. 2006), the same with class mass normalization, and a simplified hypergraph neural network (HGNN propagation followed by logistic regression) classify…

Source: https://complexsystemsintelligence.github.io/hatvis/auto_examples/10_dynamics_learning/plot_37_learning.html

# Semi-supervised learning and hyperedge prediction

With labels for only a few vertices, hypergraph label spreading (Zhou et al. 2006), the same with class mass normalization, and a simplified hypergraph neural network (HGNN propagation followed by logistic regression) classify the rest. The accuracy is shown against the fraction of labeled vertices. Hiding hyperedges and scoring them against random vertex sets measures how predictable the higher-order structure is.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import hatvis as hv

H, truth = [hv.models.planted_partition](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.models.planted_partition.html#hatvis.models.planted_partition)(150, 3, 400, sizes=(2, 3, 4), p_in=0.75, random_state=0)
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
rows = 
for frac in (0.02, 0.05, 0.1, 0.2, 0.4):
    for _rep in range(5):
        lab = truth.astype(float).where(rng.random(H.n_nodes) < frac)
        if lab.nunique() < 3:
            continue
        # [snippet:ssl]
        pred_ls = [hv.learning.label_spreading](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.label_spreading.html#hatvis.learning.label_spreading)(H, lab, alpha=0.9).idxmax(axis=1)
        pred_cm = [hv.learning.label_spreading](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.label_spreading.html#hatvis.learning.label_spreading)(H, lab, alpha=0.9, class_mass_normalization=True).idxmax(axis=1)
        pred_hg = [hv.learning.hgnn_classifier](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.hgnn_classifier.html#hatvis.learning.hgnn_classifier)(H, [np.eye](https://numpy.org/doc/stable/reference/generated/numpy.eye.html#numpy.eye)(H.n_nodes), lab, n_layers=2).astype(float)
        # [/snippet:ssl]
        rows.append({"labeled": frac, "label spreading": (pred_ls == truth).mean(),
                     "label spreading, class mass norm.": (pred_cm == truth).mean(),
                     "simplified HGNN": (pred_hg == truth).mean()})
acc = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows).groupby("labeled").mean()
print(acc.round(3))
# [snippet:prediction]
pred = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)({m: [hv.learning.hyperedge_prediction](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.hyperedge_prediction.html#hatvis.learning.hyperedge_prediction)(H, method=m, random_state=0)
                     for m in ("mean_jaccard", "min_cooccurrence", "adamic_adar")}).T
# [/snippet:prediction]
print(pred.round(3))

```

```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
         label spreading  label spreading, class mass norm.  simplified HGNN
labeled
0.02               0.778                              0.929            0.669
0.05               0.836                              0.927            0.851
0.10               0.713                              0.965            0.911
0.20               0.912                              0.971            0.976
0.40               0.975                              0.989            0.991
                    AUC     AP  positives  negatives
mean_jaccard      0.593  0.612       80.0       80.0
min_cooccurrence  0.525  0.521       80.0       80.0
adamic_adar       0.655  0.663       80.0       80.0

```

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6, 3.8))
acc.plot(ax=ax, marker="o", color=[hv.plotting.PALETTE](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.plotting.PALETTE.html#hatvis.plotting.PALETTE)[:3])
ax.set_xscale("log")
ax.set_xlabel("fraction of labeled vertices")
ax.set_ylabel("accuracy")
ax.legend(frameon=False)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()

```

![plot 37 learning](https://complexsystemsintelligence.github.io/hatvis/_images/sphx_glr_plot_37_learning_001.png)

**Total running time of the script:** (0 minutes 3.342 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
