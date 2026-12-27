import os, re

# ==============================================================================
# 1. SECTION 01: ABSTRACT
# ==============================================================================
abstract_tex = r"""% ==============================================================================
% ABSTRACT AND INDEX TERMS
% ==============================================================================

\begin{abstract}
Selecting reliable classifiers for tabular data is challenging when training data contain unobserved quality defects, including missing values, feature noise, outliers, and label noise. Under these conditions, standard discrete model selection exhibits ranking instability across cross-validation folds. We introduce RobustSelect, an adaptive framework that formulates offline historical robustness profiling across knowledge-base datasets alongside online in-situ competence estimation via 3-fold stratified cross-validation on corrupted training folds. Candidate classifiers are weighted via temperature-scaled softmax functions and blended with historical priors through convex combination for soft-voting inference without clean validation access. Across eight knowledge-base benchmarks, six classifier families, four corruptions, and multiple severities, in-situ cross-validation weighting alone (Method M3, Macro-F1 = 0.8100) supplies the primary discriminative signal and matches clean-validation post-hoc Caruana selection (0.8099) without clean validation data, while adding the historical prior (Method M5, 0.8098) achieves empirical parity rather than statistical improvement over M3 ($p_{\text{adj}} = 1.0$). An omnibus Friedman test confirms significant ranking variance ($Q = 20.8331, df = 7, p = 0.004025$). Held-out severity evaluations show smooth monotonic interpolation, and two unseen transfer benchmarks provide descriptive evidence of out-of-domain stability.
\end{abstract}

\begin{IEEEkeywords}
Robust model selection, tabular classification, data quality, ensemble learning, classifier robustness, meta-learning, data corruption.
\end{IEEEkeywords}
"""

with open('section_01_abstract.tex', 'w', encoding='utf-8') as f:
    f.write(abstract_tex)

# ==============================================================================
# 2. SECTION 02: INTRODUCTION
# ==============================================================================
intro_tex = r"""% ==============================================================================
% SECTION I: INTRODUCTION
% ==============================================================================

\section{Introduction}
\label{sec:introduction}

Tabular classification in practical applications frequently confronts compromised data quality, including missing entries, feature noise, outliers, and label corruption~\cite{Whang2021DataCentric,Fu2024TabularDataCentric}. 
Because inductive biases vary across model families, classifiers exhibiting high accuracy on clean benchmarks often experience severe and disparate performance degradation under unobserved corruptions~\cite{Zha2025DataCentricSurvey}.

Standard model selection typically relies on validation metrics or static meta-features~\cite{Rice1976AlgorithmSelection,Tornede2023AlgorithmSelection}. 
However, discrete selection exhibits ranking instability under noisy cross-validation folds, while static meta-learning fails to predict empirical degradation under corruptions. 
Conversely, uniform ensembles combine degraded models indiscriminately. 
Selecting robust classifiers requires integrating historical robustness profiles with active validation evidence without assuming clean validation feedback.

We introduce \textbf{RobustSelect}, an adaptive framework that decouples model selection into offline historical robustness profiling and online in-situ adaptation. 
Candidate classifiers are evaluated via stratified cross-validation on corrupted training folds to derive temperature-scaled empirical weights. 
RobustSelect combines these weights with a dataset-agnostic historical prior via a convex combination, parameterizing a soft-voting ensemble for test inference without clean validation data.

Our contributions are threefold: 
(1)~formulating a validation-oracle-free, temperature-scaled soft-voting framework (M3) and its convex hybrid with offline robustness priors (M5); 
(2)~conducting a pre-registered, leak-free empirical audit across eight benchmarks, six classifier families, and four corruptions—demonstrating that in-situ CV weighting supplies the dominant signal while static meta-features and global priors yield no added gain; and 
(3)~benchmarking against discrete selection, uniform voting, and external paradigms (Caruana, KNORA) under disclosed validation-access asymmetry and complexity bounds.
"""

with open('section_02_introduction.tex', 'w', encoding='utf-8') as f:
    f.write(intro_tex)

# ==============================================================================
# 3. SECTION II: RELATED WORK
# ==============================================================================
rw_tex = r"""% ==============================================================================
% SECTION II: RELATED WORK
% ==============================================================================

\section{Related Work}
\label{sec:related_work}

\subsection{Ensemble Learning and Model Selection}
\label{subsec:rw_ensemble_selection}

Algorithm selection maps dataset characteristics to optimal learners~\cite{Rice1976AlgorithmSelection}. 
While single-model selection via cross-validation suffers from finite-sample variance under noisy distributions, ensemble methods combine diverse hypotheses to reduce statistical and representational vulnerabilities~\cite{Dietterich2000Ensemble}. 
Caruana et al.~\cite{Caruana2004Ensemble} introduced post-hoc greedy forward selection with replacement, iteratively aggregating models that maximize validation performance—a paradigm foundational to automated machine learning systems such as Auto-Sklearn 2.0~\cite{Feurer2022AutoSklearn}. 
Evaluating model selection across benchmarks requires non-parametric statistical tests to determine whether performance differences exceed chance expectation~\cite{Demsar2006Statistical,Garcia2008Pairwise}. 
However, standard ensemble selection assumes that validation partitions remain uncorrupted and reflect test distributions.

\subsection{Learning Under Data Corruption}
\label{subsec:rw_data_quality}

Data-centric artificial intelligence emphasizes that predictive performance depends as fundamentally on data quality as on model architecture~\cite{Whang2021DataCentric,Jarrahi2023Principles,Zha2025DataCentricSurvey}. 
Real-world tabular data routinely exhibit missing entries, outliers, additive feature noise, and label corruption~\cite{Fu2024TabularDataCentric}. 
Systematic benchmarking of model degradation under controlled perturbations~\cite{Hendrycks2019Benchmarking,Erichson2024NoisyMix} shows that algorithmic inductive biases respond disparately across corruption modalities. 
In particular, label noise severely degrades margin-sensitive classifiers~\cite{Walmsley2022LabelNoise,Xu2024MetaDiscrimination}, whereas decision trees are sensitive to split-threshold corruption. 
Nevertheless, model selection procedures are commonly evaluated on clean benchmarks, obscuring candidate vulnerability when training data are corrupted.

\subsection{Dynamic Selection and Meta-Learning}
\label{subsec:rw_dynamic_selection}

To adapt model combinations to varying input contexts, dynamic selection evaluates competence locally for each test instance~\cite{Cruz2018DESlib}. 
The $k$-Nearest Oracle (KNORA) family~\cite{Ko2008KNORA} selects classifiers based on local validation neighborhood accuracy. 
Complementarily, meta-learning predicts algorithm performance using statistical and information-theoretic dataset descriptors~\cite{Tornede2023AlgorithmSelection,Parmezan2021MetaFeature,Uddin2024MetaFeatures}, such as feature-nearest neighbor retrieval for classifier recommendation~\cite{Li2022FeatureNearest}. 
However, dynamic selection degrades when local validation references contain noise~\cite{Walmsley2022LabelNoise,Xu2024MetaDiscrimination}, and static meta-features frequently fail to correlate with empirical degradation under unobserved corruptions. 
RobustSelect bridges this gap by combining historical robustness priors with online in-situ cross-validation weighting computed directly on corrupted training partitions without clean validation feedback.
"""

with open('related_work.tex', 'w', encoding='utf-8') as f:
    f.write(rw_tex)

# ==============================================================================
# 4. SECTION III: METHODOLOGY
# ==============================================================================
method_tex = r"""% ==============================================================================
% SECTION III: METHODOLOGY
% ==============================================================================

\section{Methodology}
\label{sec:methodology}

\subsection{Overall RobustSelect Framework}
\label{subsec:framework_overview}

The RobustSelect framework decouples model selection into two operational regimes: offline profiling across historical benchmarks, and online in-situ adaptation on target datasets subject to unobserved corruptions (Fig.~\ref{fig_architecture}). 
Offline profiling evaluates candidate classifiers across canonical corruptions to construct a dataset-agnostic robustness prior, $P_{\text{global}}$. 
During operational deployment, candidate models are trained on available, potentially degraded training data. 
To adapt to the active corruption without assuming an uncorrupted validation oracle, RobustSelect computes validation scores via stratified cross-validation on corrupted training folds. 
These empirical scores are converted to temperature-scaled softmax weights and blended with the historical prior via a convex combination, parameterizing a soft-voting ensemble for test inference.

\begin{figure}[t]
\centerline{\includegraphics[width=\columnwidth]{fig1_robustselect_architecture.png}}
\caption{RobustSelect operational workflow: Offline profiling constructs historical prior $P_{\text{global}}$; deployment estimates in-situ empirical weights $\hat{\mathbf{v}}$ via 3-fold cross-validation on corrupted training folds ($\tau = 0.25$); convex combination yields adaptive weights $\mathbf{w}$ for soft-voting inference without clean validation data.}
\label{fig_architecture}
\end{figure}

\subsection{Candidate Models and Historical Robustness Priors}
\label{subsec:candidate_models_priors}

We evaluate a portfolio $\mathcal{M} = \{m_1, \dots, m_K\}$ of $K = 6$ diverse classifier families: Logistic Regression (LR, $L_2$ penalty, $C=1.0$), $k$-Nearest Neighbors (KNN, $k=5$, Euclidean metric), Decision Trees (DT, max depth $\le 10$, min samples split 5), Random Forests (RF, 100 trees), Support Vector Machines (SVM, RBF kernel, $C=1.0$, with internal 3-fold sigmoid Platt calibration), and XGBoost (100 estimators, max depth 6, learning rate 0.1). 
Preprocessing imputes missing values (median for numeric, mode for categorical attributes) and applies one-hot encoding. 
Standard scaling is fitted strictly on training partitions for scale-sensitive models (LR, KNN, SVM). 
For calibrated SVM, Platt scaling folds are partitioned strictly within training data, preserving complete isolation.

Offline profiling evaluates model degradation under perturbation $p$ at severity $s$ across five random seeds. 
Let $F_1^{\text{clean}}(m)$ and $F_1^{\text{corrupt}}(m, p, s)$ denote clean and corrupted validation Macro-F1 scores, respectively. 
The relative degradation is defined as:
\begin{equation}
\delta(m, p, s) = \frac{F_1^{\text{clean}}(m) - F_1^{\text{corrupt}}(m, p, s)}{F_1^{\text{clean}}(m)}
\label{eq:relative_drop}
\end{equation}
(for $F_1^{\text{clean}} \ge 0.05$). 
For dataset $d$ and perturbation $p$, the mean relative degradation across evaluated severities and seeds, $\bar{\delta}(m, d, p)$, is normalized via MinMax scaling across candidate models:
\begin{equation}
R(m, d, p) = 1 - \frac{\bar{\delta}(m, d, p) - \min_{j \in \mathcal{M}} \bar{\delta}(j, d, p)}{\max_{j \in \mathcal{M}} \bar{\delta}(j, d, p) - \min_{j \in \mathcal{M}} \bar{\delta}(j, d, p)}
\label{eq:robustness_score}
\end{equation}
yielding normalized robustness scores $R(m, d, p) \in [0, 1]$. 
Under Leave-One-Dataset-Out (LODO) isolation, when evaluating target dataset $D$, the perturbation-conditioned prior is computed exclusively from the remaining $N - 1 = 7$ knowledge-base datasets $\mathcal{D}_{\text{train}}$:
\begin{equation}
P(m \mid p) = \frac{\exp(\bar{R}(m, p) / \tau)}{\sum_{j=1}^K \exp(\bar{R}(j, p) / \tau)}, \quad \tau = 0.25
\label{eq:pert_prior}
\end{equation}
where $\bar{R}(m, p)$ is the mean robustness score across $\mathcal{D}_{\text{train}}$. 
Because active corruptions are unobserved during deployment, the global prior $P_{\text{global}}(m)$ represents the unweighted expectation averaged across all applicable perturbations $\mathcal{P}$:
\begin{equation}
P_{\text{global}}(m) = \frac{1}{|\mathcal{P}|} \sum_{p \in \mathcal{P}} P(m \mid p)
\label{eq:global_prior}
\end{equation}
re-normalized to sum to one. 

\subsection{In-Situ Cross-Validation Weighting (Method M3)}
\label{subsec:m3_weighting}

In operational deployment, test labels are unavailable. 
Method M3 estimates candidate model competence directly on the target dataset using 3-fold stratified cross-validation on corrupted training folds. 
Let $\mathbf{v} = [v_1, \dots, v_K]^T$ denote validation Macro-F1 scores computed on pooled out-of-fold predictions. 
To prevent numerical instability, if the validation spread is negligible ($\max(\mathbf{v}) - \min(\mathbf{v}) < 0.01$), empirical weights revert directly to a uniform distribution ($\hat{v}_m = 1/K$). 
Otherwise, scores are normalized via MinMax scaling:
\begin{equation}
\tilde{v}_m = \frac{v_m - \min(\mathbf{v})}{\max(\mathbf{v}) - \min(\mathbf{v})}
\label{eq:minmax}
\end{equation}
and continuous empirical weights $\hat{\mathbf{v}} = [\hat{v}_1, \dots, \hat{v}_K]^T$ are computed via temperature-scaled softmax:
\begin{equation}
\hat{v}_m = \frac{\exp(\tilde{v}_m / \tau)}{\sum_{j=1}^K \exp(\tilde{v}_j / \tau)}, \quad \tau = 0.25
\label{eq:v_hat}
\end{equation}
The resulting weights parameterize a soft-voting ensemble across predicted class probability vectors $\mathbf{p}_m(\mathbf{x}) \in \Delta^{C-1}$:
\begin{equation}
\hat{y} = \arg\max_{c \in \{1, \dots, C\}} \sum_{m=1}^K \hat{v}_m p_{m, c}(\mathbf{x})
\label{eq:soft_voting}
\end{equation}

\subsection{Hybrid Weighting and Model Portfolio (Method M5)}
\label{subsec:m5_hybrid}

Method M5 synthesizes historical prior knowledge with in-situ cross-validation via a linear convex combination heuristic:
\begin{equation}
\mathbf{w}^{\text{M5}} = \alpha^* \mathbf{w}^{\text{prior}} + (1 - \alpha^*) \mathbf{w}^{\text{CV}}
\label{eq:m5_convex}
\end{equation}
where $\mathbf{w}^{\text{prior}} = P_{\text{global}}$, $\mathbf{w}^{\text{CV}} = \hat{\mathbf{v}}$, and $\alpha^* \in [0, 1]$ governs reliance on offline profiling versus active empirical signals. 
Under a pre-specified protocol evaluated over $\alpha \in \{0.0, 0.25, 0.50, 0.75, 1.0\}$, nested LODO validation selected $\alpha^* = 0.25$ for seven knowledge-base datasets and $\alpha^* = 0.00$ for Sonar; across the 520 perturbed validation conditions, mean Macro-F1 remained flat for $\alpha \le 0.50$ ($0.8088, 0.8086, 0.8082$) before declining at $\alpha = 0.75$ ($0.8062$) and $\alpha = 1.0$ ($0.8033$), confirming insensitivity near $\alpha^* = 0.25$. Fixed $\tau = 0.25$ and the $0.01$ spread threshold were pre-specified to sharpen valid model separation while safely reverting near-ties to uniform weighting. For unseen transfer evaluations (Adult, Letter), $\alpha^* = 0.25$ was pre-specified corresponding to the global validation optimum across knowledge-base conditions.

We benchmark ten model selection paradigms: 
(1)~\textbf{M1 (Best Single CV):} discrete argmax selection $m^* = \arg\max_m v_m$; 
(2)~\textbf{M2 (Equal Weighting):} uniform soft voting ($w_m = 1/K$); 
(3)~\textbf{M3 (In-Situ CV Weighting):} softmax-weighted soft voting ($\alpha = 0.0$); 
(4)~\textbf{M4 (Historical Prior Baseline):} discrete selection maximizing the global prior $m^* = \arg\max_m P_{\text{global}}(m)$; 
(5)~\textbf{M5 (RobustSelect Hybrid):} convex combination of $P_{\text{global}}$ and $\hat{\mathbf{v}}$ with tuned $\alpha^*$; 
(6)~\textbf{Prior-Only Reference:} soft voting via static prior weights ($\alpha = 1.0$); 
(7)~\textbf{Oracle Reference:} non-deployable single-model ceiling selecting the best test-performing model for each condition $m^* = \arg\max_m F_1^{\text{test}}(m)$; 
(8)~\textbf{Caruana Greedy Selection:} post-hoc forward selection with replacement ($B=20$ bags)~\cite{Caruana2004Ensemble}; 
(9)~\textbf{KNORA-E (Oracle Eliminate):} dynamic selection requiring 100\% local validation accuracy among $k=7$ nearest neighbors, with relaxation down to $k=1$ and uniform fallback~\cite{Ko2008KNORA,Cruz2018DESlib}; and 
(10)~\textbf{KNORA-U (Oracle Union):} dynamic selection weighting base models by correct local neighbor counts ($k=7$)~\cite{Ko2008KNORA,Cruz2018DESlib}.

\subsection{Information Constraints, Complexity, and Separation}
\label{subsec:information_constraints}

A rigorous comparative evaluation requires disclosing two methodological asymmetries. 
First, external baselines (Caruana, KNORA-E, KNORA-U) access an \textit{uncorrupted} 20\% validation split ($D_{\text{val}} \sim P_{\text{clean}}$), whereas proposed in-situ methods (M1, M3, M5) operate strictly on corrupted training folds ($D_{\text{train}} \sim P_{\text{corrupt}}$) without clean feedback. 
Second, KNORA performs query-level dynamic selection requiring $O(N_{\text{val}} \cdot d)$ neighbor distance lookups per test point $\mathbf{x}$, and Caruana adds $O(B \cdot K \cdot N_{\text{val}})$ greedy search overhead; conversely, M3 and M5 incur 3-fold CV plus full-train fitting ($4\sum_{k=1}^K T_{\text{fit}}(m_k)$, averaging $1.17\text{ s}$ cumulative base-model training time across $K=6$ models per condition) and corpus-level $O(\sum_k T_{\text{pred}}(m_k))$ inference independent of $N_{\text{val}}$, with offline profiling ($O(|\mathcal{D}_{\text{train}}|\cdot|\mathcal{P}|\cdot K)$) amortized once. 
Test partitions remain sealed during training and cross-validation, with single-read enforcement verified by SHA-256 checksums and in-memory caching. Code, configuration manifests, and evaluation scripts will be released upon publication.
"""

with open('section_03_methodology_FINAL.tex', 'w', encoding='utf-8') as f:
    f.write(method_tex)

# ==============================================================================
# 5. SECTION IV: EXPERIMENTAL SETUP AND RESULTS
# ==============================================================================
results_tex = r"""% ==============================================================================
% SECTION IV: EXPERIMENTAL SETUP AND RESULTS
% ==============================================================================

\section{Experimental Setup and Results}
\label{sec:experimental_results}

\subsection{Experimental Datasets and Configuration}
\label{subsec:datasets_config}

We evaluate RobustSelect across ten OpenML tabular benchmarks selected to span two orders of magnitude in sample size ($208$–$48,842$), dimensionality ($4$–$64$), numeric/mixed/categorical schemas, binary to $26$-class targets, and imbalance ratios ($1.03$–$68.10$; Table~\ref{tab_datasets}). 
The suite comprises eight knowledge-base (KB) datasets used for historical profiling and LODO evaluation, and two held-out transfer datasets (Adult and Letter) reserved for out-of-domain assessment.

\begin{table}[t]
\caption{Benchmark Dataset Characteristics}
\label{tab_datasets}
\centering
\resizebox{\columnwidth}{!}{
\begin{tabular}{|l|l|r|r|c|c|c|r|}
\hline
\textbf{Dataset} & \textbf{Domain} & \textbf{OpenML} & \textbf{Samples} & \textbf{Features} & \textbf{Num/Cat} & \textbf{Classes} & \textbf{Imbalance} \\ \hline
\hline
\multicolumn{8}{|l|}{\textit{Knowledge-Base Benchmarks ($N=8$)}} \\ \hline
Wine Quality & Industrial & 40691 & 1,599 & 11 & 11 / 0 & 6 & 68.10 \\ \hline
Mushroom & Biology & 24 & 8,124 & 22 & 0 / 22 & 2 & 1.07 \\ \hline
Churn & Telecom & 40701 & 5,000 & 20 & 16 / 4 & 2 & 6.07 \\ \hline
Glass & Industrial & 41 & 214 & 9 & 9 / 0 & 6 & 8.44 \\ \hline
Sonar & Sensor & 40 & 208 & 60 & 60 / 0 & 2 & 1.14 \\ \hline
Optdigits & Vision & 28 & 5,620 & 64 & 64 / 0 & 10 & 1.03 \\ \hline
Banknote & Finance & 1462 & 1,372 & 4 & 4 / 0 & 2 & 1.25 \\ \hline
Car Evaluation & Telecom & 991 & 1,728 & 6 & 0 / 6 & 2 & 2.34 \\ \hline
\hline
\multicolumn{8}{|l|}{\textit{Unseen Transfer Benchmarks ($N=2$)}} \\ \hline
Adult & Census & 179 & 48,842 & 14 & 2 / 12 & 2 & 3.18 \\ \hline
Letter & Vision & 6 & 20,000 & 16 & 16 / 0 & 26 & 1.11 \\ \hline
\end{tabular}
}
\end{table}

We consider four canonical single-factor data quality perturbations applied independently to training folds only: 
(1)~Missing Completely at Random (MCAR); 
(2)~Additive Gaussian feature noise ($\mu = 0, \sigma = \sigma_{\text{feat}}$) applied to fraction $s$ of numeric cells; 
(3)~Outlier contamination, injecting extreme values ($\mu \pm 5 \sigma_{\text{feat}}$) into fraction $s$ of numeric cells; and 
(4)~Symmetric label noise, uniformly flipping true targets on fraction $s$ of training instances. 
Numeric perturbations bypass purely categorical benchmarks (Mushroom, Car Evaluation). 
Main experimental severities span $s \in \{0.05, 0.10, 0.20, 0.30\}$, while intermediate severities $s \in \{0.15, 0.25\}$ are held out to test interpolation. 
All evaluations repeat across five random seeds (42, 123, 456, 789, 1001) using Macro-F1.

\subsection{Experimental Protocol and Scope Separation}
\label{subsec:protocol_separation}

The experimental campaign enforces strict separation across three scopes: 
(1)~\textbf{Offline Profiling (3,120 runs):} profiles candidate models across 8 KB datasets, 4 perturbations, up to 4 severities, and 5 seeds. From an unconstrained full factorial design ($8 \times 6 \times 4 \times 4 \times 5 = 3,840$), the actual database contains exactly 3,120 runs because numeric corruptions are excluded on categorical datasets (saving 480 runs) and label noise evaluates three severity tiers ($s \le 0.20$, saving 240 runs); 
(2)~\textbf{Main Evaluation (950 conditions):} comprises 520 main KB conditions ($s \in \{0.05, 0.10, 0.20, 0.30\}$), 280 held-out severity conditions ($s \in \{0.15, 0.25\}$), and 150 unseen transfer conditions (Adult, Letter); and 
(3)~\textbf{Matched External Benchmark (520 conditions):} evaluates external baselines (Caruana, KNORA) against RobustSelect on identical main KB splits. 
During deployment, models train strictly on corrupted folds ($D_{\text{train}} \sim P_{\text{corrupt}}$) with preprocessing fitted in-fold. 
External baselines access an uncorrupted 20\% validation split ($D_{\text{val}} \sim P_{\text{clean}}$), introducing an informational asymmetry favoring the baselines.

\begin{figure}[t]
\centerline{\includegraphics[width=0.88\columnwidth]{fig2_vulnerability_heatmap.pdf}}
\caption{Algorithmic Vulnerability Profiles. Cell values report mean absolute degradation $\Delta = F_1^{\text{clean}} - F_1^{\text{corrupt}}$ across five seeds on KB benchmarks. Distance/margin models degrade sharply under outliers, whereas tree ensembles show structural resilience.}
\label{fig_heatmap}
\end{figure}

\subsection{Algorithmic Vulnerabilities and Meta-Features}
\label{subsec:vulnerability_metafeatures}

Fig.~\ref{fig_heatmap} illustrates empirical degradation across classifier families and corruptions. 
Under outlier contamination, distance- and margin-sensitive classifiers suffer catastrophic degradation: KNN ($\Delta = 0.1470$), SVM ($\Delta = 0.1329$), and LR ($\Delta = 0.1122$). 
Conversely, tree ensembles display strong resistance: XGBoost ($\Delta = 0.0195$), DT ($\Delta = 0.0262$), and RF ($\Delta = 0.0309$), as recursive partitioning is invariant to extreme monotonic scaling. 
Under label noise, Decision Trees incur the steepest decline ($\Delta = 0.0619$), whereas calibrated SVM ($\Delta = 0.0239$) and RF ($\Delta = 0.0241$) remain comparatively stable. 
MCAR missingness induces modest, uniform degradation ($\Delta \in [0.0119, 0.0267]$) across models under median/mode imputation. 
Because no single classifier family dominates across perturbations, model selection must adapt dynamically to active noise.

To assess whether static dataset meta-features predict corruption vulnerability, we executed 204 valid univariate Spearman rank correlation tests (excluding 12 zero-variance continuous tests on purely categorical data) with Benjamini-Hochberg FDR control. 
Strikingly, 203 of 204 tests yielded $p_{\text{adj}} > 0.80$. 
Only a single exploratory association survived FDR control: RF degradation under label noise correlated with class imbalance ratio ($\rho = 1.0$). 
For $n = 8$ datasets, exact enumeration over all $8! = 40,320$ permutations yields $p_{\text{exact}} = 2 / 40,320 = 4.96 \times 10^{-5}$ ($p_{\text{adj}} = 0.0102$). 
However, jackknife testing confirmed this association is driven by Wine Quality's extreme imbalance ($\text{IR} = 68.10$). 
A Mantel matrix permutation test between meta-feature distances and empirical degradation revealed no significant correlation ($r = -0.2117, p = 0.4239$). 
Within these eight benchmarks, dataset summary statistics do not reliably predict degradation, motivating active in-situ adaptation.

\begin{table*}[t]
\caption{Master Performance Scorecard: Macro-F1 Across 520 Matched Knowledge-Base Conditions}
\label{tab_master_scorecard}
\centering
\small
\resizebox{\textwidth}{!}{
\setlength{\tabcolsep}{5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabular}{|l|c|c|c|c|c|c|c|}
\hline
\textbf{Model Selection Strategy} & \textbf{Dataset-Weighted} & \textbf{Condition-Weighted} & \textbf{Missing MCAR} & \textbf{Feature Noise} & \textbf{Outlier Contam.} & \textbf{Label Noise} & \textbf{Clean Val} \\
& \textbf{Macro-F1 (Grand)} & \textbf{Macro-F1 (Grand)} & ($N=160$) & ($N=120$) & ($N=120$) & ($N=120$) & \textbf{Access?} \\ \hline
\hline
\multicolumn{8}{|l|}{\textit{Theoretical Upper Bound}} \\ \hline
Oracle Ceiling (Non-deployable) & 0.8268 & 0.8047 & 0.8316 & 0.7875 & 0.7659 & 0.8248 & Yes (Test) \\ \hline
\hline
\multicolumn{8}{|l|}{\textit{External Baselines (Methodological Asymmetry)}} \\ \hline
M3 (In-Situ CV Weighting) & \textbf{0.8100} & \textbf{0.7853} & 0.8073 & 0.7594 & \textbf{0.7510} & 0.8162 & \textbf{No} \\ \hline
Caruana Greedy Selection ($B=20$)~\cite{Caruana2004Ensemble} & 0.8099 & 0.7848 & 0.8131 & \textbf{0.7617} & 0.7435 & 0.8113 & Yes (20\%) \\ \hline
M5 (RobustSelect Hybrid) & 0.8098 & 0.7851 & 0.8072 & 0.7597 & 0.7498 & \textbf{0.8164} & \textbf{No} \\ \hline
KNORA-E (Oracle Eliminate)~\cite{Ko2008KNORA,Cruz2018DESlib} & 0.8083 & 0.7831 & \textbf{0.8148} & 0.7574 & 0.7354 & 0.8144 & Yes (20\%) \\ \hline
KNORA-U (Oracle Union)~\cite{Ko2008KNORA,Cruz2018DESlib} & 0.8051 & 0.7801 & 0.8111 & 0.7583 & 0.7295 & 0.8110 & Yes (20\%) \\ \hline
\hline
\multicolumn{8}{|l|}{\textit{Internal Baselines}} \\ \hline
Prior-Only Soft Voting ($\alpha = 1.0$) & 0.8037 & 0.7789 & 0.8047 & 0.7573 & 0.7335 & 0.8116 & \textbf{No} \\ \hline
M2 (Equal Weighting Ensemble) & 0.7966 & 0.7707 & 0.8041 & 0.7495 & 0.7164 & 0.8016 & \textbf{No} \\ \hline
M4 (Historical Prior Baseline) & 0.7919 & 0.7751 & 0.7935 & 0.7674 & 0.7484 & 0.7848 & \textbf{No} \\ \hline
M1 (Best Single CV Model) & 0.7887 & 0.7682 & 0.7954 & 0.7503 & 0.7447 & 0.7735 & \textbf{No} \\ \hline
\end{tabular}
}
\end{table*}

\subsection{Primary Benchmark and Statistical Analysis}
\label{subsec:primary_benchmark}

Table~\ref{tab_master_scorecard} reports performance across 520 matched knowledge-base conditions, with low across-seed dispersion (seed SD $\pm 0.0071$–$0.0130$ across paradigms: M3 $0.8100 \pm 0.0097$, Caruana $0.8099 \pm 0.0104$, M5 $0.8098 \pm 0.0100$, KNORA-E $0.8083 \pm 0.0071$, M2 $0.7966 \pm 0.0116$, M1 $0.7887 \pm 0.0130$). 
In-situ cross-validation weighting (M3) and hybrid weighting (M5) achieve competitive parity with the leading external benchmark, Caruana selection (0.8099), despite lacking clean validation data. 
Discrete selection strategies degrade markedly: Best Single CV (M1: 0.7887) and Historical Prior Selection (M4: 0.7919) lag behind continuous soft voting by over 1.8 percentage points due to ranking instability. 
Uniform equal weighting (M2: 0.7966) incurs severe degradation under outliers (0.7164 vs. 0.7510 for M3) because corrupted models contaminate the unweighted consensus. 
Softmax temperature weighting ($\tau = 0.25$) dampens compromised candidates effectively.

\begin{table}[t]
\caption{Statistical Comparisons and 95\% Bootstrap CIs (Comparator: M5)}
\label{tab_statistical_tests}
\centering
\resizebox{\columnwidth}{!}{
\setlength{\tabcolsep}{2.2pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabular}{|l|c|c|c|c|c|c|c|}
\hline
\textbf{Comparison (vs. M5)} & \textbf{Diff.} & \textbf{95\% CI} & \textbf{W/L/T} & \textbf{$W$} & \textbf{Raw $p$} & \textbf{Holm $p$} & \textbf{$r_{rb}$} \\ \hline
\hline
M5 vs. M2 (Equal Weight) & +0.0132 & [+0.0045, +0.0260] & 8/0/0 & 0.0 & 0.0078 & 0.0547 & +1.0000 \\ \hline
M5 vs. M1 (Best Single) & +0.0211 & [+0.0015, +0.0435] & 7/1/0 & 5.0 & 0.0781 & 0.4688 & +0.7222 \\ \hline
M5 vs. KNORA-U & +0.0046 & [+0.0001, +0.0101] & 6/2/0 & 7.0 & 0.1484 & 0.7422 & +0.6111 \\ \hline
M5 vs. M4 (Hist. Prior) & +0.0179 & [-0.0027, +0.0513] & 5/3/0 & 10.0 & 0.3125 & 1.0000 & +0.4444 \\ \hline
M5 vs. Caruana Greedy & -0.0002 & [-0.0028, +0.0023] & 5/3/0 & 17.0 & 0.9453 & 1.0000 & +0.0556 \\ \hline
M5 vs. KNORA-E & +0.0015 & [-0.0026, +0.0062] & 4/4/0 & 18.0 & 1.0000 & 1.0000 & 0.0000 \\ \hline
M5 vs. M3 (In-Situ CV) & -0.0002 & [-0.0022, +0.0013] & 3/4/1 & 14.0 & 1.0000 & 1.0000 & 0.0000 \\ \hline
\end{tabular}
}
\end{table}

A Friedman omnibus test confirms significant ranking variance across paradigms ($Q = 20.8331, df = 7, p = 0.004025$). 
Post-hoc paired Wilcoxon signed-rank tests under step-down Holm-Bonferroni correction (Table~\ref{tab_statistical_tests}) mandate cautious interpretation: with $N = 8$ datasets and seven comparisons, the minimum achievable adjusted $p$-value is $0.0547$, so M5 vs. M2 (8/0/0 wins, raw $p = 0.0078, r_{rb} = +1.0$) narrowly misses formal significance at $\alpha = 0.05$. 
Rather than claiming equivalence from non-significance alone, empirical parity between M5, M3, and Caruana is supported by tight 95\% bootstrap confidence intervals ($[-0.0022, +0.0013]$ vs. M3; $[-0.0028, +0.0023]$ vs. Caruana) and near-zero rank-biserial effect sizes ($r_{rb} \le 0.0556$).

\begin{figure}[t]
\centerline{\includegraphics[width=0.88\columnwidth]{fig3_severity_trajectories.pdf}}
\caption{Macro-F1 trajectories across corruption severities on KB benchmarks. Intermediate severities ($s \in \{0.15, 0.25\}$, shaded bands) were held out during prior construction. Methods M3 and M5 maintain smooth interpolation.}
\label{fig_trajectories}
\end{figure}

\subsection{Held-Out Severity and Unseen Transfer Evaluation}
\label{subsec:heldout_transfer}

Across 280 held-out intermediate severity runs ($s \in \{0.15, 0.25\}$, Fig.~\ref{fig_trajectories}), M3 (0.8003) and M5 (0.8002) track the theoretical Oracle ceiling (0.8156) with high fidelity and empirical parity, outperforming M1 (0.7705) and M4 (0.7736). 
Continuous in-situ weighting provides stable interpolation without requiring severity-specific calibration.

On the two unseen transfer datasets (150 conditions with pre-specified $\alpha^* = 0.25$), candidate methods achieve: 
Adult ($N=48,842$): M5 = 0.7864, M3 = 0.7861, M1 = 0.7881, Oracle = 0.7889; 
Letter ($N=20,000$): M5 = 0.9367, M3 = 0.9372, M1 = 0.9274, Oracle = 0.9303; 
Descriptive Transfer Mean ($N=2$): M5 = 0.8616, M3 = 0.8617, Oracle = 0.8596. 
Continuous soft voting transfers effectively without performance collapse. 
Because the Oracle reference is a single-model ceiling ($m^* = \arg\max_m F_1^{\text{test}}(m)$), soft-voting ensembles (M3, M5) can slightly exceed it on complex multi-class tasks like Letter (0.9372 vs. 0.9303). 
Because this evaluation comprises only two datasets ($N=2$), these results represent descriptive evidence rather than an inferential claim of universal generalizability.
"""

with open('section_04_experimental_results_FINAL.tex', 'w', encoding='utf-8') as f:
    f.write(results_tex)

# ==============================================================================
# 6. SECTION V: DISCUSSION
# ==============================================================================
discussion_tex = r"""% ==============================================================================
% SECTION V: DISCUSSION
% ==============================================================================

\section{Discussion}
\label{sec:discussion}

The experimental findings demonstrate that continuous in-situ weighting effectively resolves the trade-off between discrete selection instability and uniform ensemble contamination under corrupted tabular data. 
Discrete selection (M1: 0.7887) exhibits ranking flips across noisy cross-validation folds, while uniform voting (M2: 0.7966) allows degraded models to pollute predictions, particularly under extreme outliers (0.7164). 
In contrast, in-situ cross-validation weighting (M3: 0.8100) and the hybrid combination (M5: 0.8098) achieve competitive near-parity with post-hoc Caruana selection (0.8099), despite operating without the clean validation data available to external baselines. 
Temperature-scaled softmax weighting ($\tau = 0.25$) dampens compromised models smoothly without requiring manual exclusion thresholds.

The near-identical performance of M3 and M5 ($95\%$ CI $[-0.0022, +0.0013]$) indicates that 3-fold cross-validation on corrupted training folds captures active perturbation dynamics with sufficient fidelity, rendering the global historical prior largely redundant on in-domain benchmarks. 
Importantly, statistical testing confirms empirical parity rather than superiority: with $N=8$ datasets, M5 narrowly misses formal significance against M2 after Holm correction ($p_{\text{adj}} = 0.0547 > 0.05$) and matches M3 ($p_{\text{adj}} = 1.0, r_{rb} = 0.0000$) and Caruana ($p_{\text{adj}} = 1.0$). 
Furthermore, because external baselines received clean validation access while M3/M5 did not, matched corrupted-validation comparisons for Caruana and KNORA remain an essential next step. 
While held-out severities interpolate smoothly and unseen transfer indicates out-of-domain stability, the transfer evaluation is restricted to two datasets ($N = 2$) and must be interpreted as descriptive evidence. 
Broader evaluations across larger repositories, $\tau$/fold-count ablations, and non-stationary or compound corruptions remain priority future work.
"""

with open('section_05_discussion.tex', 'w', encoding='utf-8') as f:
    f.write(discussion_tex)

# ==============================================================================
# 7. SECTION VI: CONCLUSION
# ==============================================================================
conclusion_tex = r"""% ==============================================================================
% SECTION VI: CONCLUSION AND FUTURE WORK
% ==============================================================================

\section{Conclusion and Future Work}
\label{sec:conclusion}

Selecting tabular classifiers under unobserved quality defects is hindered by the ranking instability of discrete selection and the vulnerability of uniform ensembles. 
RobustSelect formulates offline historical robustness priors alongside in-situ cross-validation weighting on corrupted training folds via convex combination. 
Across eight benchmarks and four corruptions, in-situ weighting alone (M3: 0.8100) supplies the primary discriminative signal and matches clean-validation post-hoc selection (Caruana: 0.8099) without clean validation data, while hybrid weighting (M5: 0.8098) yields empirical parity rather than statistical superiority over M3.

Our findings are bounded by an eight-dataset knowledge base, two descriptive transfer benchmarks, stationary single-factor synthetic corruptions, and fixed $\tau = 0.25$. 
Future research should expand historical repositories, benchmark matched corrupted-validation external baselines, evaluate $\tau$ and fold-count sensitivity alongside calibration/latency metrics, and test compound or MNAR corruptions. 
In deployments lacking clean validation data, continuous in-situ adaptation provides a grounded foundation for robust tabular classification.
"""

with open('section_06_conclusion.tex', 'w', encoding='utf-8') as f:
    f.write(conclusion_tex)

# ==============================================================================
# 8. MAIN DOCUMENT PREAMBLE & ASSEMBLY
# ==============================================================================
preamble = r"""\documentclass[conference]{IEEEtran}
\IEEEoverridecommandlockouts
% Reduce vertical spacing around figures and tables
\setlength{\textfloatsep}{5pt plus 1pt minus 2pt}
\setlength{\floatsep}{4pt plus 1pt minus 2pt}
\setlength{\intextsep}{5pt plus 1pt minus 2pt}
\usepackage{cite}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{algorithmic}
\usepackage{graphicx}
\usepackage{textcomp}
\usepackage{xcolor}
\usepackage{url}
\usepackage{hyperref}
\def\BibTeX{{\rm B\kern-.05em{\sc i\kern-.025em b}\kern-.08em
    T\kern-.1667em\lower.7ex\hbox{E}\kern-.125emX}}
\begin{document}

\title{RobustSelect: Adaptive Model Selection Under Data Quality Variations}

\author{

\IEEEauthorblockN{Nilam Sahebrao Honmane}
\IEEEauthorblockA{\textit{Department of Computer Engineering} \\
\textit{Vishwakarma Institute of Technology}\\
Pune, Maharashtra, India \\
nilam.honmane@vit.edu}

\and

\IEEEauthorblockN{Abhay Raju Gunjal}
\IEEEauthorblockA{\textit{Department of Computer Engineering} \\
\textit{Vishwakarma Institute of Technology}\\
Pune, Maharashtra, India \\
raju.abhay24@vit.edu}

\and

\IEEEauthorblockN{Abhishek Eknath Jadhav}
\IEEEauthorblockA{\textit{Department of Computer Engineering} \\
\textit{Vishwakarma Institute of Technology}\\
Pune, Maharashtra, India \\
abhishek.jadhav24@vit.edu}

\and

\IEEEauthorblockN{Hrishikesh Sanjay Adep}
\IEEEauthorblockA{\textit{Department of Computer Engineering} \\
\textit{Vishwakarma Institute of Technology}\\
Pune, Maharashtra, India \\
hrishikesh.adep241@vit.edu}

\and

\IEEEauthorblockN{Prem Amit Ashtekar}
\IEEEauthorblockA{\textit{Department of Computer Engineering} \\
\textit{Vishwakarma Institute of Technology}\\
Pune, Maharashtra, India \\
prem.ashtekar24@vit.edu}

}

\maketitle
"""

postamble = r"""\section*{Acknowledgment}

The authors used OpenAI ChatGPT to draft the initial layout of Fig.~\ref{fig_architecture}, which was revised, verified, and approved by the authors. All research contributions, technical content, methodology, experimental results, and conclusions are attributable solely to the authors.

\bibliographystyle{IEEEtran}
\bibliography{references}

\end{document}
"""

with open('main.tex', 'w', encoding='utf-8') as out:
    out.write(preamble + '\n\n')
    for fname in [
        'section_01_abstract.tex',
        'section_02_introduction.tex',
        'related_work.tex',
        'section_03_methodology_FINAL.tex',
        'section_04_experimental_results_FINAL.tex',
        'section_05_discussion.tex',
        'section_06_conclusion.tex'
    ]:
        with open(fname, 'r', encoding='utf-8') as inp:
            out.write(inp.read() + '\n\n')
    out.write(postamble)

print("build_six_page_manuscript.py generated all revised files.")
