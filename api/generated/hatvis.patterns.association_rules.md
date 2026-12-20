> Association rules ARightarrow C from a table of frequent itemsets. Metrics: support s(Acup C), confidence s(Acup C)/s(A), lift conf/s(C), leverage s(Acup C)-s(A)s(C), conviction (1-s(C))/(1-conf) and Zhang’s metric (values in…

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.patterns.association_rules.html

# hatvis.patterns.association_rules

hatvis.patterns.association_rules(*itemsets*, *min_confidence=0.5*, *max_consequent=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/patterns.html#association_rules)

Association rules $A\Rightarrow C$ from a table of frequent itemsets.

Metrics: support $s(A\cup C)$, confidence $s(A\cup C)/s(A)$, lift $\mathrm{conf}/s(C)$, leverage $s(A\cup C)-s(A)s(C)$, conviction $(1-s(C))/(1-\mathrm{conf})$ and Zhang’s metric (values in $[-1,1]$, positive for association). The table must contain all frequent itemsets (not only closed ones), so that every subset is available.
