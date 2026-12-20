> Simplified HGNN: hgnn_features() + multinomial logistic regression trained on the labeled vertices. The propagated features are standardized before the regression. Returns the predicted class of every vertex.

Source: https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.hgnn_classifier.html

# hatvis.learning.hgnn_classifier

hatvis.learning.hgnn_classifier(*H*, *X*, *labels*, *n_layers=2*, *C=1.0*)[[source]](https://complexsystemsintelligence.github.io/hatvis/_modules/hatvis/learning.html#hgnn_classifier)

Simplified HGNN: [`hgnn_features()`](https://complexsystemsintelligence.github.io/hatvis/api/generated/hatvis.learning.hgnn_features.html#hatvis.learning.hgnn_features) + multinomial logistic regression trained on the labeled vertices.

The propagated features are standardized before the regression. Returns the predicted class of every vertex.

## Examples using `hatvis.learning.hgnn_classifier`

!

[Semi-supervised learning and hyperedge prediction](https://complexsystemsintelligence.github.io/hatvis/auto_examples/10_dynamics_learning/plot_37_learning.html)

Semi-supervised learning and hyperedge prediction
