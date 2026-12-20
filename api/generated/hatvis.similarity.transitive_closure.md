> Transitive closure of a similarity matrix (strongest-chain similarity). "max-product": s^star_ik=max_Pprod_(u,v)∈ Ps_uv over all chains P from i to k — the similarity of the strongest chain, computed by a Floyd–Warshall…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.similarity.transitive_closure.html

# hatvis.similarity.transitive_closure

hatvis.similarity.transitive_closure(*S*, *method='max-product'*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/similarity.html#transitive_closure)

Transitive closure of a similarity matrix (strongest-chain similarity).

`"max-product"`: $s^\star_{ik}=\max_{P}\prod_{(u,v)\in P}s_{uv}$ over all chains $P$ from $i$ to $k$ — the similarity of the strongest chain, computed by a Floyd–Warshall recursion; this is what the HAT-VIS implementation evaluates. `"max-min"`: the classical fuzzy transitive closure, $\max_P\min_{(u,v)\in P}s_{uv}$.

The result is symmetric if `S` is, never smaller than `S` and has the same diagonal. Complexity $O(n^3)$.
