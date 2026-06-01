

## Tools and Query Log
Tool: Google Gemini 3 Pro (November 2025 build)

Queries:
Gemini 3 Pro: How to normalize judge scores and audience vote percentages in a dual-scoring system?

Gemini 3 Pro: What are the common methods to test the robustness of model parameters?


Outputs:
Gemini 3 Pro response: Common normalization techniques include Min-Max normalization (mapping data to the [0, 1] interval with the formula \(X_{\text{norm}} = \frac{X - X_{\min}}{X_{\max} - X_{\min}}\)) and Z-Score standardization (transforming based on mean and standard deviation with the formula \(X_{\text{std}} = \frac{X - \mu}{\sigma}\)). For a dual-scoring system, judge scores and audience vote percentages should be normalized independently to align their scales before weighted fusion, while preserving relative differences to reflect real performance.

Gemini 3 Pro response: Robustness checks typically include single-parameter perturbation analysis (adjusting one parameter within a reasonable range to observe output sensitivity), multi-parameter interaction analysis (examining joint effects via tools such as heat maps), extreme-value testing (setting parameters to boundary values to confirm model stability), and cross-validation (evaluating parameter adaptability across datasets). The key goal is to see whether parameter shifts fundamentally alter model conclusions.


