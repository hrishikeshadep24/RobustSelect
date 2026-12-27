# Section I: Introduction

Tabular classification in practical applications frequently confronts compromised data quality, including missing entries, feature noise, outliers, and label corruption [1], [2]. Because inductive biases vary across model families, classifiers exhibiting high accuracy on clean benchmarks often experience severe and disparate performance degradation under unobserved corruptions [3].

Standard model selection typically relies on validation metrics or static meta-features [4], [5]. However, discrete selection exhibits ranking instability under noisy cross-validation folds, while static meta-learning fails to predict empirical degradation under corruptions. Conversely, uniform ensembles combine degraded models indiscriminately. Selecting robust classifiers requires integrating historical robustness profiles with active validation evidence without assuming clean validation feedback.

We introduce **RobustSelect**, an adaptive framework that decouples model selection into offline historical robustness profiling and online in-situ adaptation. Candidate classifiers are evaluated via stratified cross-validation on corrupted training folds to derive temperature-scaled empirical weights. RobustSelect combines these weights with a dataset-agnostic historical prior via a convex combination, parameterizing a soft-voting ensemble for test inference without clean validation data.

Our contributions are threefold: 
1. Formulating the RobustSelect framework combining historical robustness priors with in-situ cross-validation weighting via convex combination;
2. Conducting controlled empirical evaluations across eight benchmarks, six classifier families, and four corruption modalities; and
3. Benchmarking against discrete selection, uniform voting, and external selection paradigms under disclosed validation-access asymmetry.
