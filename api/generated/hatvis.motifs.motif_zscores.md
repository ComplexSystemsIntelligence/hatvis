> Compare motif counts with a null model. null="configuration" uses degree- and size-preserving reshuffles (hatvis.models.configuration_model()), "random" keeps only the size sequence.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.motifs.motif_zscores.html

# hatvis.motifs.motif_zscores

hatvis.motifs.motif_zscores(*H*, *counter=<functionh_motifs>*, *n_samples=20*, *null='configuration'*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/motifs.html#motif_zscores)

Compare motif counts with a null model.

`null="configuration"` uses degree- and size-preserving reshuffles ([`hatvis.models.configuration_model()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.models.configuration_model.html#hatvis.models.configuration_model)), `"random"` keeps only the size sequence. Returns observed counts, null mean and standard deviation, the z-score and the normalized significance profile $z_k/\|\mathbf{z}\|$ (Milo et al. 2004).

## Examples using `hatvis.motifs.motif_zscores`

!

[h-motifs and their significance](https://complexsystemsintelligence.github.io/hatvis/auto_examples/08_higher_order/plot_28_h_motifs.html)

h-motifs and their significance
