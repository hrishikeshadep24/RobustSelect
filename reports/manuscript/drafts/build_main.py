import os

discussion_content = r"""% ==============================================================================
% SECTION V: DISCUSSION (COMPRESSED FINAL DRAFT)
% Target Length: ~0.5-0.75 page (~250-330 words, 3 compact subsections)
% ==============================================================================

\section{Discussion}
\label{sec:discussion}

\subsection{Adaptation and Weighting Dynamics}
\label{subsec:adaptation_dynamics}

The experimental results demonstrate that continuous in-situ weighting mitigates the failure modes of discrete selection and uniform averaging under data quality variations. 
Discrete selection (M1: 0.7887) suffers from validation ranking instability, while uniform weighting (M2: 0.7966) permits degraded models to pollute predictions, particularly under outliers (0.7164). 
In-situ cross-validation weighting (M3: 0.8100) and the hybrid combination (M5: 0.8098) achieve competitive near-parity with post-hoc Caruana selection (0.8099), despite lacking clean validation data. 
Temperature-scaled softmax weighting ($\tau = 0.25$) dampens compromised models smoothly without manual pruning thresholds.

\subsection{Algorithmic Vulnerabilities and Statistical Interpretation}
\label{subsec:vulnerabilities_statistics}

Vulnerability profiles confirm disparate responses across corruption modalities: distance- and margin-based models (KNN, SVM, Logistic Regression) degrade sharply under outliers, whereas tree ensembles (XGBoost, Random Forest) maintain structural resilience. 
Conversely, label noise induces widespread degradation, with Decision Trees declining most steeply. 
While an omnibus Friedman test establishes significant ranking variance ($Q = 20.8331, df = 7, p = 0.004025$), post-hoc testing under Holm-Bonferroni correction confirms empirical parity rather than statistical superiority: M5 misses formal significance against M2 ($p_{\text{adj}} = 0.0547 > 0.05$) and matches M3 ($p_{\text{adj}} = 1.0, r_{rb} = 0.0000$) and Caruana selection ($p_{\text{adj}} = 1.0$).

\subsection{Transfer Stability and Limitations}
\label{subsec:transfer_limitations}

Held-out severity evaluations ($s \in \{0.15, 0.25\}$) confirm smooth monotonic interpolation (M3: 0.8003, M5: 0.8002). 
On the two unseen transfer datasets (Adult and Letter), soft voting achieves stable out-of-domain transfer (mean Macro-F1 = 0.8616); because $N = 2$, this evidence remains descriptive rather than inferential. 
Key boundaries include the eight-dataset knowledge base, synthetic stationary corruptions, and a Macro-F1 metric scope.
"""

with open('section_05_discussion.tex', 'w', encoding='utf-8') as f:
    f.write(discussion_content)

conclusion_content = r"""% ==============================================================================
% SECTION VI: CONCLUSION AND FUTURE WORK (COMPRESSED FINAL DRAFT)
% Target Length: ~100-140 words, 2 concise paragraphs
% ==============================================================================

\section{Conclusion and Future Work}
\label{sec:conclusion}

Selecting tabular classifiers under unobserved quality variations is impeded by the ranking instability of discrete selection and the vulnerability of uniform ensembles. 
RobustSelect addresses this by combining offline historical robustness priors with in-situ cross-validation weighting on corrupted training folds via convex combination. 
Across eight benchmarks and four corruptions, in-situ weighting (M3: 0.8100) and hybrid weighting (M5: 0.8098) achieve competitive parity with clean-validation post-hoc selection; however, statistical testing confirms empirical parity rather than statistical superiority over in-situ weighting or external baselines.

Our findings are bounded by an eight-dataset knowledge base, two descriptive transfer benchmarks, and stationary synthetic corruptions. 
Promising future directions include expanding historical repositories, evaluating compound corruptions, and exploring instance-adaptive prior calibration. 
In deployments lacking clean validation data, continuous in-situ adaptation provides a grounded foundation for robust tabular classification.
"""

with open('section_06_conclusion.tex', 'w', encoding='utf-8') as f:
    f.write(conclusion_content)

preamble = r"""\documentclass[conference]{IEEEtran}
\IEEEoverridecommandlockouts
% The preceding line is only needed to identify funding in the first footnote. If that is unneeded, please comment it out.
% Reduce vertical spacing around figures and tables
\setlength{\textfloatsep}{6pt plus 1pt minus 2pt}
\setlength{\floatsep}{5pt plus 1pt minus 2pt}
\setlength{\intextsep}{6pt plus 1pt minus 2pt}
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

print("Updated build_main.py, section files, and main.tex!")
