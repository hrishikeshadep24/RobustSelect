============================================================================================================
PHASE 7 PILOT REPORT — VALIDATION-ONLY DEMONSTRATION
============================================================================================================
STATUS: COMPLETED (VALIDATION-ONLY PILOT)
NOTE: This pilot evaluates a 56-condition representative sub-grid strictly on validation data.
      Untouched test splits remain unread; zero test partition reads were spent.
------------------------------------------------------------------------------------------------------------
Pre-Registered Frozen Plan Hash : 2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700 (Verified Intact)
Conditions Evaluated           : 56/56 conditions
Test Partition Reads Consumed  : 0 (0 of 50 spent)
Total Execution Time           : 5286.61s
------------------------------------------------------------------------------------------------------------

DATASET-LEVEL VALIDATION MACRO-F1 PERFORMANCE:
Dataset          | Category       | N    | M1 (Best) | M2 (Equal) | M3 (CV-W) | M4 (Hist) | M5 (Adapt) | Oracle  
------------------------------------------------------------------------------------------------------------
wine-quality     | knowledge_base | 16   | 0.3036    | 0.2955     | 0.3007    | 0.3044    | 0.3019     | 0.3210  
churn            | knowledge_base | 16   | 0.8674    | 0.8229     | 0.8700    | 0.8730    | 0.8678     | 0.8758  
car-evaluation   | knowledge_base | 8    | 0.8164    | 0.9226     | 0.9318    | 0.8293    | 0.9316     | 0.9407  
letter           | unseen         | 8    | 0.9318    | 0.9292     | 0.9405    | 0.9274    | 0.9406     | 0.9342  
adult            | unseen         | 8    | 0.7962    | 0.7881     | 0.7927    | 0.7969    | 0.7927     | 0.7969  
------------------------------------------------------------------------------------------------------------
OVERALL KB (3)   | KnowledgeBase  | 40   | 0.6625    | 0.6803     | 0.7008    | 0.6689    | 0.7004     | 0.7125  
OVERALL UNSEEN   | Unseen         | 16   | 0.8640    | 0.8587     | 0.8666    | 0.8621    | 0.8666     | 0.8656  
OVERALL PILOT    | All 5 Datasets | 56   | 0.7431    | 0.7517     | 0.7671    | 0.7462    | 0.7669     | 0.7737  
------------------------------------------------------------------------------------------------------------

PERTURBATION-LEVEL VALIDATION MACRO-F1 PERFORMANCE:
Perturbation     | N    | M1 (Best) | M2 (Equal) | M3 (CV-W) | M4 (Hist) | M5 (Adapt) | Oracle  
------------------------------------------------------------------------------------------------------------
missing_mcar     | 16   | 0.7480    | 0.7284     | 0.7453    | 0.7224    | 0.7451     | 0.7600  
feature_noise    | 12   | 0.6765    | 0.6653     | 0.6823    | 0.6868    | 0.6824     | 0.6912  
outlier          | 12   | 0.6788    | 0.6488     | 0.6824    | 0.6786    | 0.6811     | 0.6812  
label_noise      | 16   | 0.6788    | 0.7244     | 0.7344    | 0.7078    | 0.7344     | 0.7434  
------------------------------------------------------------------------------------------------------------

PRE-REGISTERED DECISION RULE EVALUATION (PILOT VALIDATION DEMONSTRATION):
  * M5 (Adaptive) vs M2 (Equal-Weight): 0.7669 vs 0.7517 (Diff: +0.0152)
  * M5 (Adaptive) vs M3 (CV-Weighted):  0.7669 vs 0.7671 (Diff: -0.0002)
  * Verdict on Validation Data: M3 (CV-Weighted) matches or exceeds M5; adaptive prior does not improve upon pure CV.
============================================================================================================

PILOT LIMITATIONS & RESEARCH INTEGRITY DISCLAIMERS:
  * Evaluated strictly on validation partitions (Phase 2 & Phase 5 unseen splits).
  * Zero held-out test split reads performed; all 50 authorized test reads remain unspent.
  * Sub-grid demonstration (56 conditions); does not constitute completion of the full 950-condition research plan.
  * Descriptive validation demonstration only; does not claim out-of-sample test superiority.
============================================================================================================