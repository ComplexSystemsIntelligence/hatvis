r"""Dynamical processes on hypergraphs.

Group interactions change dynamics qualitatively: linear diffusion on a
hypergraph is diffusion on a weighted projection, but nonlinear group
influence (consensus driven by the agreement of the *other* group members)
and threshold-type social contagion produce effects — sudden transitions,
bistability, slowed or accelerated convergence — that pairwise models cannot
(Battiston et al. 2020; Iacopini et al. 2019; Neuhäuser, Mellor and Lambiotte
2020).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import scipy.sparse.linalg as spla

from .core import Hypergraph
from .representations import laplacian

__all__ = ["diffusion", "group_consensus", "threshold_contagion", "random_walk_trajectory"]


def diffusion(H: Hypergraph, x0, times, kind: str = "randomwalk") -> pd.DataFrame:
    r"""Linear diffusion :math:`\dot{\mathbf{x}}=-\mathbf{L}\mathbf{x}` with a hypergraph Laplacian.

    ``kind="randomwalk"`` uses :math:`\mathbf{I}-\mathbf{D}_v^{-1}\mathbf{B}\mathbf{W}\mathbf{D}_e^{-1}\mathbf{B}^\mathsf{T}`
    (averaging dynamics: every vertex moves towards the mean of its hyperedges);
    ``"bolla"`` conserves the total mass. Returns a ``DataFrame`` (time x vertices).
    """
    L = laplacian(H, kind, dense=False)
    x0 = pd.Series(x0, index=H.nodes).astype(float).to_numpy() if not isinstance(x0, np.ndarray) else x0
    times = np.asarray(times, float)
    if times.size == 1:
        X = spla.expm_multiply(-L * float(times[0]), x0)[None, :]
    else:
        X = spla.expm_multiply(-L, x0, start=times[0], stop=times[-1], num=times.size, endpoint=True)
    return pd.DataFrame(X, index=times, columns=H.nodes)


def group_consensus(H: Hypergraph, x0, t_max: float = 10.0, dt: float = 0.01, lam: float = 0.0,
                    record_every: int = 10) -> pd.DataFrame:
    r"""Nonlinear group consensus (a generalization of the 3-body model of Neuhäuser et al. 2020).

    .. math::

        \dot x_i=\sum_{e\ni i}w_e\,\exp\!\big(\lambda\,\sigma_{e\setminus i}\big)\,
                 \big(\bar x_{e\setminus i}-x_i\big),

    where :math:`\bar x_{e\setminus i}` and :math:`\sigma_{e\setminus i}` are the mean and the
    standard deviation of the opinions of the *other* members of hyperedge
    :math:`e`. For :math:`\lambda=0` the model is linear consensus on the clique
    expansion with pair weights :math:`w_e/(|e|-1)`; :math:`\lambda<0` lets coherent groups
    exert more influence (a peer-pressure effect), :math:`\lambda>0` the
    opposite. Explicit Euler integration.
    """
    x = pd.Series(x0, index=H.nodes).astype(float).to_numpy().copy() if not isinstance(x0, np.ndarray) \
        else x0.astype(float).copy()
    edges = [np.array([H.node_index(v) for v in m]) for _, m in H]
    w = H.weights
    n_steps = int(round(t_max / dt))
    rec_t, rec_x = [0.0], [x.copy()]
    for step in range(1, n_steps + 1):
        dx = np.zeros_like(x)
        for k, e in enumerate(edges):
            if e.size < 2:
                continue
            xe = x[e]
            s, s2, cnt = xe.sum(), (xe ** 2).sum(), e.size - 1
            for a, i in enumerate(e):
                mean = (s - xe[a]) / cnt
                var = max((s2 - xe[a] ** 2) / cnt - mean ** 2, 0.0)
                dx[i] += w[k] * np.exp(lam * np.sqrt(var)) * (mean - xe[a])
        x = x + dt * dx
        if step % record_every == 0:
            rec_t.append(step * dt)
            rec_x.append(x.copy())
    return pd.DataFrame(rec_x, index=rec_t, columns=H.nodes)


def threshold_contagion(H: Hypergraph, beta: float = 0.1, mu: float = 0.05, theta: float = 1.0,
                        initial=0.05, n_steps: int = 200, n_runs: int = 10, random_state=None) -> pd.DataFrame:
    r"""Discrete-time SIS contagion through hyperedges with a threshold.

    In each step an infected vertex recovers with probability :math:`\mu`. A
    susceptible vertex :math:`i` is exposed through every hyperedge
    :math:`e\ni i` in which at least a fraction :math:`\theta` of the *other*
    members are infected, and gets infected through it with probability
    :math:`\beta` (de Arruda, Petri and Moreno 2020). With :math:`\theta=1` a
    group transmits only if all others are infected, the rule of simplicial
    contagion (Iacopini et al. 2019); small :math:`\theta` approaches pairwise
    spreading. ``initial`` is a fraction or a list of seed vertices. Returns the
    prevalence per step for every run.
    """
    rng = np.random.default_rng(random_state)
    edges = [np.array([H.node_index(v) for v in m]) for _, m in H if len(m) >= 2]
    n = H.n_nodes
    out = {}
    for r in range(n_runs):
        inf = np.zeros(n, dtype=bool)
        if isinstance(initial, float):
            inf[rng.random(n) < initial] = True
        else:
            inf[[H.node_index(v) for v in initial]] = True
        prev = [inf.mean()]
        for _ in range(n_steps):
            exposed = np.zeros(n)
            for e in edges:
                k = inf[e].sum()
                for i in e:
                    if inf[i]:
                        continue
                    if k / (e.size - 1) >= theta - 1e-12:
                        exposed[i] += 1
            p_inf = 1 - (1 - beta) ** exposed
            new_inf = (~inf) & (rng.random(n) < p_inf)
            rec = inf & (rng.random(n) < mu)
            inf = (inf | new_inf) & ~rec
            prev.append(inf.mean())
        out[f"run {r}"] = prev
    return pd.DataFrame(out)


def random_walk_trajectory(H: Hypergraph, start, n_steps: int = 100, kind: str = "zhou", random_state=None
                           ) -> list:
    """Simulate a random walk on the vertices (see :func:`hatvis.spectral.transition_matrix`)."""
    from .spectral import transition_matrix
    rng = np.random.default_rng(random_state)
    P = transition_matrix(H, kind).tocsr()
    i = H.node_index(start)
    path = [start]
    for _ in range(n_steps):
        row = P.getrow(i) if hasattr(P, "getrow") else P[[i], :]
        row = row.tocoo()
        if row.nnz == 0:
            break
        i = int(rng.choice(row.col, p=row.data / row.data.sum()))
        path.append(H.nodes[i])
    return path
