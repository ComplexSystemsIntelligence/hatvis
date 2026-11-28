r"""
Threshold contagion through groups
==================================

In threshold SIS contagion a group transmits the infection only if a fraction
:math:`\theta` of its other members is infected. Pairwise-like spreading
(:math:`\theta` small) has a smooth dependence on the infection probability;
for :math:`\theta=1` (simplicial contagion) the final prevalence depends on
the initial seed and the transition becomes abrupt.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

import hatvis as hv

H = hv.models.random_hypergraph(150, [3] * 500 + [2] * 150, random_state=0)
betas = np.linspace(0.02, 0.4, 10)
curves = {}
for theta in (0.5, 1.0):
    for init in (0.05, 0.4):
        prev = []
        for b in betas:
            # [snippet:contagion]
            run = hv.dynamics.threshold_contagion(H, beta=b, mu=0.2, theta=theta, initial=init, n_steps=120,
                                                  n_runs=3, random_state=0)
            # [/snippet:contagion]
            prev.append(run.iloc[-30:].to_numpy().mean())
        curves[(theta, init)] = prev
        print(f"theta={theta}, initial={init}: final prevalence {np.round(prev, 2)}")

# %%
fig, ax = plt.subplots(figsize=(6.5, 4))
for (theta, init), prev in curves.items():
    ax.plot(betas, prev, "o-" if init < 0.1 else "s--", color=hv.plotting.PALETTE[int(theta == 1.0)],
            label=rf"$\theta={theta}$, seed {int(init * 100)}%")
ax.set_xlabel(r"infection probability per group $\beta$")
ax.set_ylabel("stationary prevalence")
ax.legend(frameon=False, fontsize=8)
plt.tight_layout()
