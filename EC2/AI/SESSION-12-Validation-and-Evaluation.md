# Session 12 — Validation and Evaluation of AI Systems

SS ZG662 | Dr. Minati Rath | 24 October 2026 | 2h 11m 48s
[Master index](README.md) · [Session 9](SESSION-09-Learning-Systems.md) · [Session 10](SESSION-10-Representation-Learning.md) · [Session 11](SESSION-11-Transfer-Learning.md)

## Reading guide and source boundaries

Sources: October 24 transcript (50 pages) and consolidated Intro_AI_Watermarked.pdf, PDF pages 468–498 (1-based physical page numbers). [Taught] denotes classroom discussion; [PPT] denotes official slide material; all illustrative diagrams, fully specified numerical examples and reconstructed Python below are [Supplement], unless explicitly identified otherwise. The original validation notebook is not attached. Spoken output numbers are sometimes inconsistent; do not mistake illustrative tables for actual classroom results.

**Exam guidance (transcript 2:10:48–2:11:00):** no program writing is expected; given an output, students should be able to analyze it. Understand why methods are used, how results are calculated and what decisions follow.

## 0. What is the lecture really asking?

Imagine a bank has trained a loan-default prediction model. Its accuracy is 90%. Management asks whether it should deploy. Before saying yes, ask: which customers were tested? Did the model see future information? Does it work on new customers and future quarters? How many defaults are missed? Can staff process its alerts? Is the score sufficiently reliable? Is a cheaper incumbent equally useful?

Validation is the design of experiments that answer these questions before release. Evaluation measures performance against the defined task. Acceptance is the business and engineering decision based on the evidence. Runtime evaluation after deployment is Session 13.

```mermaid
flowchart TD
 A["Business problem: reduce missed loan payments"] --> B["Define evaluation contract"]
 B --> C["Construct realistic, leakage-free splits"]
 C --> D["Measure ranking, probability and decision quality"]
 D --> E["Quantify uncertainty and inspect failures"]
 E --> F["Stress tests and business constraints"]
 F --> G{"Acceptance gate"}
 G -->|"Pass"| H["Approve controlled deployment"]
 G -->|"Fail"| I["Repair, collect evidence or reject"]
```

## 1. Prediction quality versus decision quality [Taught; PDF 471–472]

A prediction unit is the object being scored (transaction, customer-month, device, document). The model returns a score; the policy takes an action; the outcome depends on both. A good score does not establish that contacting every flagged customer is economically useful. Session 9 explained this distinction; here we design evidence to test it.

**Worked example:** January default probability for customer A is .8. An agent calls A and learns payment will be made two months later. The model flags A again in February. Even if the second prediction is accurate, another call may waste scarce staff capacity. Track prior contact and agreed follow-up date in the policy; evaluate incremental recovered payments, not just monthly prediction accuracy. Do not assume intervention-free labels when decisions change outcomes.

```mermaid
flowchart LR
 A["Customer-month features"] --> B["Default score"]
 B --> C["Policy: contact or defer"]
 C --> D["Customer response"]
 D --> E["Payment / recovery outcome"]
 E --> F["Business utility and feedback"]
```

## 2. Evaluation contract, population and subgroups [Taught; PDF 473–475]

### 2.1 Establish the contract before looking at results

Suppose a score is generated on January 31 using historical activity. We predict missed payments in February. Observation window describes input history; prediction horizon describes the future outcome period; label maturity specifies when the outcome is sufficiently confirmed (perhaps after a grace period and reporting delay). If the score uses a March collection notice, it has looked into the future.

```mermaid
flowchart LR
 A["Nov–Jan: observation window"] --> B["Jan 31: prediction cutoff"]
 B --> C["Feb: prediction horizon"]
 C --> D["Mar: label matures after reporting delay"]
 D --> E["Evaluate frozen prediction against outcome"]
```

| Contract item | Example |
|---|---|
| Unit | Customer-month, one row per entity and period |
| Target | Confirmed default in next month |
| Label maturity | After agreed reporting/grace period |
| Input availability | Only fields known at prediction cutoff |
| Eligibility | Active loans with an upcoming installment |
| Exclusions | Closed accounts; unresolved labels reported separately |
| Evaluation population | Eligible customers in held-out period |
| Deployment population | Customers actually scored at launch |
| Versions | Dataset snapshot, code, features, model and policy |
| Action | Prioritized review/contact within capacity |

Model predictions are not ground truth. The professor gives cancer diagnosis and delayed fraud confirmation examples: wait for reliable evidence rather than labeling from the prediction itself. Devices also matter: a large model that works on a server may exceed memory/latency constraints on a mobile device or sensor. Knowledge distillation is mentioned, not derived.

### 2.2 Population and subgroup calculation

The professor discusses geography (agricultural loans in different regions), customer groups, time and seasons, and a slide example with overall accuracy 83.6%. The following separate worked example illustrates why an aggregate can hide a problem.

**Question:** Group A contains 900 customers, 855 correctly classified. Group B contains 100, 55 correctly classified. Calculate overall and group accuracies.
**Solution:** A=855/900=95%; B=55/100=55%; overall=(855+55)/1000=91%. The gap is 40 percentage points. Overall accuracy is weighted by group size, not a simple average of the two percentages. Report class prevalence, FP/FN rates, sample sizes, uncertainty and label availability for each slice. Test deployment representativeness by time, channel, geography, product and cohort. Define acceptable gaps before observing results. Group differences are not evidence of intrinsic demographic behavior or permission to discriminate.

## 3. Validation strategies and when each is appropriate [Taught; PDF 476–477]

Training estimates parameters; validation selects hyperparameters or policy; test is held untouched until selection ends. Cross-validation repeats training and validation across folds, rather than merely calculating metrics on chunks of one fixed test set. The latter is useful slice evaluation but not standard training CV.

### 3.1 Random and stratified splits
Random split assumes observations sufficiently independent for intended deployment. Stratified split preserves class proportions, not necessarily equal counts. Given 1,000 rows, 100 positive, 900 negative, 20% stratified holdout approximately contains 20 positives and 180 negatives. Training has 80 positives, 720 negatives. It is still imbalanced. Stratifying on target does not automatically balance geography or gender.

### 3.2 Five-fold cross-validation — complete dry run
**Question:** 100 independent observations, K=5. Each fold contains 20. How is every row evaluated without training on it in the same round?

| Run | Train folds (80 rows) | Validation (20 rows) | Illustrative accuracy |
|---|---|---|---:|
| 1 | 2,3,4,5 | 1 | .75 |
| 2 | 1,3,4,5 | 2 | .80 |
| 3 | 1,2,4,5 | 3 | .70 |
| 4 | 1,2,3,5 | 4 | .85 |
| 5 | 1,2,3,4 | 5 | .90 |
Mean=.80; sample standard deviation=sqrt(.025/4)=.0791. Fold variation signals sensitivity to partition. Folds' fitted models overlap in training data, so ordinary independent-sample inference on these scores needs caution. Retrain selected configuration on development data and evaluate untouched test.

### 3.3 Group split — why row independence matters
Customer A appears in January, February, March and April. Random row splitting might put January–March in train and April in validation; repeated customer structure can make evaluation optimistic for unseen customers. Group by customer ID and assign entire entities to one side. Group split and subgroup evaluation are different: one prevents shared entities across partitions, the other reports metrics for categories.

```mermaid
flowchart TD
 A["Repeated customer observations"] --> R["Random rows"]
 A --> G["Group by customer ID"]
 R --> T["Train: A-Jan, A-Feb, B-Jan"]
 R --> V["Validation: A-Mar, B-Feb"]
 T -. "same entities overlap" .-> V
 G --> T2["Train: all periods of A"]
 G --> V2["Validation: all periods of B"]
```

If deployment scores future periods of existing customers, a chronological split may be a more realistic question; group split tests unseen-entity generalization. Combine group and time restrictions if both are required.

### 3.4 Temporal, rolling and forward validation
Never train on future records to predict the past. With quarters Q1–Q4, expanding-window validation:
| Fold | Train | Validate |
|---|---|---|
| 1 | Q1 | Q2 |
| 2 | Q1,Q2 | Q3 |
| 3 | Q1,Q2,Q3 | Q4 |
Rolling fixed-width variant trains Q1,Q2 → Q3, then Q2,Q3 → Q4. Expanding retains past history; rolling can focus on recent conditions. Keep labels mature at simulated training cutoff, and purge overlapping label windows; an embargo/gap separates records where necessary. Example: a 30-day prediction horizon crossing the split boundary means some training labels use future information relative to validation cutoff. Exclude such immature training labels. A quarterly slice comparison alone is not temporal retraining CV.

### 3.5 Nested cross-validation
**Problem:** We try 50 hyperparameter settings and select the largest validation score. That maximum may reflect noise. If we report it as final performance, selection itself has overfit the validation set.

```mermaid
flowchart TD
 A["Outer fold: hold out 20%"] --> B["Remaining 80%: inner CV"]
 B --> C["Compare hyperparameters only in inner folds"]
 C --> D["Select settings"]
 D --> E["Refit on outer training partition"]
 E --> F["Evaluate once on outer held-out fold"]
 F --> G["Repeat outer folds and aggregate"]
```
Example: outer 5 folds, inner 3 folds, 4 candidate settings means 5×3×4=60 inner fits plus 5 outer refits, excluding final deployment fit. Outer folds estimate the selection procedure. Inner and outer splits must each respect group/time constraints. Split ratios mentioned in class: 60/20/20 medium, 80/10/10 large, 70/15/15 temporal; illustrative, not rules.

## 4. Leakage taxonomy and diagnostic evidence [Taught/PPT 478–480]

Leakage means information unavailable at legitimate prediction/training time reaches the model or evaluation, causing misleading performance.

| Type | Concrete example | Prevention |
|---|---|---|
| Target | Use confirmed default flag as input | Remove target-derived fields |
| Temporal | Use next month's payment history to predict it | Point-in-time cutoff |
| Entity | Same patient/customer appears in train and unseen-entity test | Group splitting |
| Aggregation | Lifetime average includes transactions after cutoff | Past-only aggregation |
| Preprocessing | Fit imputer/scaler on entire dataset before splitting | Fit inside each training fold |
| Feature store | Join latest balance to historical examples | As-of joins and availability timestamps |
| Human intervention | Collection-agent disposition recorded after action | Separate post-decision data |
| Duplicates | Same document or near-duplicate image in train/test | Deduplicate or group related records |

```mermaid
flowchart TD
 A["Historical row"] --> B{"Feature available at scoring cutoff?"}
 B -->|"No"| C["Leakage: exclude or reconstruct"]
 B -->|"Yes"| D{"Preprocessing fitted on train only?"}
 D -->|"No"| E["Move preprocessing inside pipeline"]
 D -->|"Yes"| F["Check entity and duplicate overlap"]
 F --> G["Valid evaluation candidate"]
```

**PPT lab:** create future-derived feature, train, observe suspicious score, remove and repeat. Supplement illustration: if feature future_default equals y, a threshold on it gives 100% accuracy, but it is unavailable in production. Not an actual measured classroom result. Review lineage and feature timestamps even if tests pass.

### 4.1 Interpretability, SHAP, permutation and ablation

Global importance summarizes behavior over many observations; local explanation attributes a single prediction. SHAP (Shapley Additive Explanations) decomposes model output relative to baseline in the explainer's output units. Example baseline .30, contributions +.20, +.12, −.05 → .57 if probability space. A positive value increases output relative to baseline; magnitude is strength, not causal effect.

Permutation importance: measure baseline score, shuffle one column on evaluation data, recompute score; drop indicates dependence on that feature. If .82 drops to .71, importance=.11 for that metric. Correlated substitute features can obscure importance. Ablation: remove a feature and retrain/evaluate with same protocol. Perturbation: vary its values in plausible ranges and inspect sensitivity. These are distinct experiments. High importance for future-derived fields is suspicious. Importance is not causal evidence, and explanation stability should be checked across folds, segments and time. Random forest Gini importance and logistic coefficients are different quantities; neither universally more interpretable.

## 5. Classification metrics from the beginning [Taught; PDF 481]

**Question:** On 100 transactions, 20 really are fraudulent. The model flags 25, of which 15 are fraud. Construct confusion matrix.

| Actual / predicted | Positive | Negative |
|---|---:|---:|
| Fraud | TP=15 | FN=5 |
| Legitimate | FP=10 | TN=70 |

TP=correct alert; FP=unnecessary alert; FN=missed fraud; TN=correct non-alert.
- Accuracy=(TP+TN)/N=85/100=.85.
- Precision=TP/(TP+FP)=15/25=.60: of alerts, how many fraud?
- Recall/TPR=TP/(TP+FN)=15/20=.75: of fraud, how many detected?
- Specificity/TNR=TN/(TN+FP)=70/80=.875.
- FPR=FP/(FP+TN)=10/80=.125.
- Balanced accuracy=(TPR+TNR)/2=.8125.
- F1=2×precision×recall/(precision+recall)=.6667.

**Transcript correction:** spoken accuracy/balanced accuracy formulas are garbled at pp.15–16; accuracy is not (TP+FP)/N and balanced accuracy is not mean precision/recall. Balanced accuracy is mean per-class recall. Undefined denominators need explicit policy.

### 5.1 ROC curve and AUC — why threshold changes matter
A score is a continuous risk estimate. At threshold t, predict positive when p≥t. Lowering t includes more cases, so TP and FP cannot decrease on the same fixed sample. ROC plots FPR (horizontal) versus TPR (vertical) over all thresholds. AUC summarizes ranking, not accuracy at one threshold.

**Complete example:**
| Case | Probability | Actual |
|---|---:|---:|
| A | .90 | 1 |
| B | .80 | 0 |
| C | .70 | 1 |
| D | .40 | 0 |
| E | .20 | 0 |

| Threshold | TP | FP | FN | TN | FPR | TPR | Precision |
|---|---:|---:|---:|---:|---:|---:|---:|
| >.90 | 0 | 0 | 2 | 3 | 0 | 0 | undefined |
| .90 | 1 | 0 | 1 | 3 | 0 | .5 | 1 |
| .80 | 1 | 1 | 1 | 2 | .333 | .5 | .5 |
| .70 | 2 | 1 | 0 | 2 | .333 | 1 | .667 |
| .40 | 2 | 2 | 0 | 1 | .667 | 1 | .5 |
| .20 | 2 | 3 | 0 | 0 | 1 | 1 | .4 |

Pairwise interpretation: two positives × three negatives = six pairs. A outranks all three negatives; C outranks D,E but not B. Five correct pairs out of six → ROC-AUC=.8333 (ties get half credit). Random ranking expected .5; 1 perfect ranking. AUC .2 suggests reversed ranking in that sample, not directly a TPR of .2.

```text
ROC (schematic; x = FPR, y = TPR)
1.0 |      +-------------+
0.5 |+-----+
0.0 |+
    +----------------------
     0    .33    .67    1
```

### 5.2 PR curve and rare events
PR plots recall versus precision. Using above table, precision initially 1 but recall .5, then drops to .5 at same recall, rises to .667 when both positives captured. PR precision need not monotonically decline. Average precision (AP) sums precision at recall increases: .5×1+.5×(2/3)=.8333. Trapezoidal PR-AUC and AP are not identical definitions; report implementation. Random ranking PR baseline roughly positive prevalence (.4 here).

Rare event example: 10 fraud and 9,990 legitimate; at TPR=.9 and FPR=.01, TP=9 and about 100 FP. Precision≈9/109=8.26%, despite attractive rates on ROC. PR highlights reviewer burden. The lecture mentions ROC-AUC .84 and PR-AUC .18 as an example: compare prevalence and task costs, not directly declare one number good and other bad.

## 6. Probability quality and calibration [Taught; PDF 481,485]

Two models may rank cases identically but give different probabilities. A threshold or pricing decision needs meaningful risk estimates. Calibration means among comparable cases predicted .8, roughly 80% actually positive. It does not guarantee an individual result.

**Worked reliability table (illustrative):**
| Bin | Count | Mean prediction | Actual positive rate | Absolute gap |
|---|---:|---:|---:|---:|
| 0–.2 | 100 | .10 | .08 | .02 |
| .2–.4 | 100 | .30 | .40 | .10 |
| .6–.8 | 100 | .70 | .60 | .10 |
Plot mean prediction against observed frequency; ideal line y=x. Above line underconfidence, below line overconfidence. Empty bins have no estimate. Report counts and uncertainty; bin choice matters.

```text
Observed frequency
1.0 |                  / ideal
 .8 |              /
 .6 |          /    * (.70,.60)
 .4 |      * (.30,.40)
 .2 |  /
 .0 +----------------------- predicted probability
     0                    1
```

Brier score = mean((p−y)^2). Log loss = mean(−[y ln(p)+(1−y)ln(1−p)]). Both lower better. For y=1:
| p | Brier | Log loss |
|---:|---:|---:|
| .9 | .01 | .10536 |
| .8 | .04 | .22314 |
| .5 | .25 | .69315 |
| .1 | .81 | 2.30259 |
| .01 | .9801 | 4.60517 |
Log loss strongly penalizes confident wrong predictions; probabilities exactly zero for true class give infinite theoretical loss (implementations clip). For y=0,p=.1 Brier=.01 and log loss=−ln(.9)=.10536. For two observations y=[1,0], p=[.8,.3], Brier=(.04+.09)/2=.065; log loss=(.22314+.35667)/2=.28991. A log loss .59 is not a universal acceptance threshold; compare prevalence baseline and alternatives. The spoken .1/.04 example is inconsistent; .8 versus 1 gives .04.

Calibration methods: sigmoid/Platt fits a sigmoid transformation; isotonic fits monotonic mapping. Fit calibrator using separate validation or out-of-fold predictions, not final test. Isotonic may overfit small samples; evaluate both Brier and log loss before/after on independent data. Ranking may remain similar, but isotonic ties can affect AUC.

## 7. Ranking metrics and capacity [Taught/PPT 482,495]

A team can review only top K scores. High overall AUC does not ensure best top K. Using the five ranked cases in section 5 (relevant=positive):
| K | Selected positives | Precision@K | Recall@K | Lift@K |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | .5 | 2.5 |
| 2 | 1 | .5 | .5 | 1.25 |
| 3 | 2 | .667 | 1 | 1.667 |
| 5 | 2 | .4 | 1 | 1 |
Lift=precision@K/prevalence (.4). Cumulative gain=recall@K, often plotted against fraction reviewed K/N. AP for query=(precision@1+precision@3)/2=(1+.667)/2=.8333. MAP=mean AP over queries; if another query AP=.5, MAP=.6667. Specify cutoff and handling queries with no relevant items.
NDCG handles graded relevance. DCG@K=sum((2^rel_i−1)/log2(i+1)). For grades [3,0,2] at ranks 1,2,3, DCG=7+0+3/2=8.5. Ideal [3,2,0], IDCG=7+3/log2(3)≈8.893; NDCG≈.956. A score of 1 means ideal ordering under the chosen relevance grades/cutoff. These formula examples supplement the PPT naming of MAP and NDCG.

## 8. Regression metrics and demand forecasting [Taught/PPT 483,496]

Regression predicts numbers, not class labels. Suppose actual demand [10,20,30], forecasts [12,18,24]. Errors forecast−actual=[2,−2,−6].
MAE=(2+2+6)/3=3.333 units.
RMSE=sqrt((4+4+36)/3)=3.830 units; large error weighs more.
MAPE=mean(|error|/|actual|)×100=(.2+.1+.2)/3×100=16.67%; undefined when actual zero.
sMAPE=mean(2|error|/(|actual|+|forecast|))×100≈16.98%; define zero/zero convention. R²=1−SSE/SST=1−44/200=.78, may be negative on held-out data.
Quantile pinball loss for error e=y−prediction: max(qe,(q−1)e). At q=.9, underpredict by 10 costs 9; overpredict by 10 costs 1. Asymmetric loss supports inventory decisions.
**Case:** Actual demand 100, model A forecasts 90, B forecasts 112. Absolute errors 10 and 12; understock cost ₹50/unit, overstock ₹5/unit. A cost ₹500, B ₹60. Lower MAE does not guarantee lower cost. Evaluate product/location slices and calibrate predictive intervals rather than assuming quantile forecasts guarantee coverage.

## 9. Threshold selection as business decision [Taught; PDF 484,495]

**Question:** Using the five cases earlier, FP costs 2, FN costs 10 (in arbitrary business cost units, as in notebook explanation). Review cost=1 per alert [supplement]. Capacity max 2 alerts. Which threshold minimizes feasible cost?

| Threshold | FP | FN | Alerts | FP×2+FN×10+alerts | Feasible? |
|---|---:|---:|---:|---:|---|
| >.9 | 0 | 2 | 0 | 20 | Yes |
| .9 | 0 | 1 | 1 | 11 | Yes |
| .8 | 1 | 1 | 2 | 14 | Yes |
| .7 | 1 | 0 | 3 | 5 | No |
| .4 | 2 | 0 | 4 | 8 | No |
| .2 | 3 | 0 | 5 | 11 | No |

Without capacity, .7 minimizes cost in this example. With capacity, .9 wins. If management increases review capacity, optimum may change without retraining. Cost per error comes from business/domain analysis; threshold changes counts, not automatically unit cost. For review workloads count TP+FP (predicted positives), not FP+FN (errors). The professor's spoken threshold output .14 includes inconsistent counts, so original notebook needed. Select threshold on validation, report locked policy on untouched test. When scores are calibrated and costs only FP/FN, expected positive-action cost=(1−p)C_FP, negative-action cost=p C_FN, so threshold C_FP/(C_FP+C_FN)=2/12≈.167; real capacity/review costs alter this rule.

```mermaid
flowchart TD
 A["Validation probabilities"] --> B["Sweep thresholds"]
 B --> C["Count TP, FP, FN, TN"]
 C --> D["Compute costs and review volume"]
 D --> E{"Capacity and risk constraints pass?"}
 E -->|"No"| F["Discard threshold"]
 E -->|"Yes"| G["Compare feasible costs"]
 G --> H["Lock selected policy"]
 H --> I["Evaluate on independent test"]
```

## 10. Statistical uncertainty and paired bootstrap [Taught; PDF 486]

Point estimate .75 is not the exact population performance. Another sample could yield .72 or .78. A bootstrap samples evaluation observations with replacement, repeats metric computation, and uses empirical percentiles for interval estimates. Sample size remains N; duplicates and omissions are expected.

**Miniature dry run:** original correctness indicators [1,1,0,1], accuracy=.75. Resample indices [0,0,1,3] → 1; [2,2,1,3] → .5; [0,1,2,3] → .75. Thousands of replicates, not just three, provide a useful percentile approximation. 95% percentile interval uses 2.5th and 97.5th percentiles. Classroom mentions about 3,000 bootstrap replicates and 95% confidence. Skip resamples with undefined ROC-AUC (one class) and report valid count. If customer rows dependent, resample entities rather than independent rows; temporal dependence may require block bootstrap. CI describes sampling uncertainty under assumptions, not a guarantee about future OOD performance.

**Paired comparison:** same test cases, same sampled indices for models A and B. Compute delta=metric(B)−metric(A) for higher-is-better metrics. Example hypothetical A=.75, B=.76, delta=.01, CI [−.015,.035]. Includes zero: insufficient evidence to conclude superiority, not proof of equality. If [ .01,.03 ] entirely positive, evidence favors B; if [−.03,−.01], A. Practical significance: even a reliable .01 gain may not justify doubled latency/cost. Probability of B better across bootstrap replicates is a descriptive bootstrap fraction, not automatically posterior probability.

```mermaid
flowchart TD
 A["Same held-out examples"] --> B["Resample identical indices"]
 B --> C["Metric for model A"]
 B --> D["Metric for model B"]
 C --> E["Delta B minus A"]
 D --> E
 E --> F["Repeat thousands of times"]
 F --> G["Percentile CI and effect size"]
 G --> H["Combine with operational costs"]
```

## 11. Error analysis, slices and hard-case mining [Taught; PDF 487–489]

Metrics tell us how much failure occurs, not why. Examine false negatives, false positives, confident errors (positive y but p near 0), boundary cases near threshold, label errors, bad data, missing or invalid features, insufficient model capacity and long-tail failures. Preserve row IDs and evidence. Do not treat all errors as model defects.

Example: y=1,p=.02 is a high-confidence FN at .5; y=0,p=.98 high-confidence FP. A y=1,p=.49 is a boundary FN. Prioritize expensive/high-risk cases and investigate why. Group errors into taxonomy (e.g. missing income, stale device feature, new geography, label disputed). Verify labels independently; use findings to improve training data and features, not train on final test failures then report unchanged test as independent.

Slice analysis reports n, prevalence, ROC/AP if defined, precision/recall, mean score, uncertainty by geography, product, device, risk bands. Small n can produce extreme scores by noise. If 2 of 3 correct, accuracy 66.7%; one changed outcome shifts it by 33 points. Compare with large slices and pre-agreed gaps. Intentional label flips discussed in lecture: distinguish label-noise sensitivity experiment (copy data, preserve clean ground truth) from actual correction; evaluate against clean labels when assessing model quality.

## 12. ID/OOD and robustness [Taught; PDF 490]

ID = in-distribution, OOD = out-of-distribution. ID test resembles training-generating population but is independent; OOD changes meaningful conditions. The professor gives umbrella demand across seasons and discusses a comparison of many tabular classifiers; exact screen table unavailable. Session 11's darkened CIFAR images are a concrete OOD-style controlled shift.

| Stress test | What is varied | What to examine |
|---|---|---|
| Missingness | Drop plausible feature values | Recall, failure handling |
| Noise | Perturb measured values realistically | Probability and error changes |
| Population | New geography/channel | Slice quality and calibration |
| Temporal | Later period | Drift and decision cost |
| Rare cases | Low-frequency expensive events | Recall, uncertainty |
| Label noise | Corrupt a copy of labels | Training/evaluation sensitivity |
| Runtime constraint | CPU/mobile versus server | Latency, memory, failures |

Hypothetical model A ID .95, OOD .60; B ID .90, OOD .82. B may be better for expected changed conditions, not simply because OOD is higher in one test. Define plausible deployment stresses and compare evidence. No need to perform every conceivable test; choose risks relevant to project. Keep clean baseline and version transformations.

## 13. Benchmark harness and model acceptance [Taught; PDF 491–494,497–498]

Benchmark = standardized evaluation process, not just a dataset. Incumbent is existing model/policy, challenger candidate replacement. Use identical evaluation cases, preprocessing contract, metric definitions, threshold selection procedure, dataset/code/model/feature/config versions; record mean and fold variability, training and inference cost, latency, resource consumption, retraining frequency and operational complexity. Avoid repeatedly selecting on final holdout.

```mermaid
flowchart TD
 A["Versioned evaluation dataset"] --> B["Incumbent"]
 A --> C["Challenger"]
 B --> D["Same metrics, split and policy protocol"]
 C --> D
 D --> E["Paired comparison and slice evidence"]
 E --> F["Acceptance: utility, risk, latency, cost, provenance"]
 F --> G{"Decision"}
 G --> H["Promote"]
 G --> I["Canary / collect more evidence"]
 G --> J["Reject"]
```

PPT challenger case: better AP, higher inference cost, degraded critical segment, overlapping CIs and tight latency budget. Do not automatically promote. Investigate paired delta and slice uncertainty, check hard requirements, consider controlled canary only if safety gates pass; otherwise collect evidence or reject. Overlap of individual CIs is not the definitive paired comparison.

Model card/acceptance record: intended use, training/evaluation populations, version lineage, performance and uncertainty, calibration and slice results, threshold rationale, robustness, known limitations/residual risks, responsible owner and approvals. Marketplace model without evidence should not be assumed production ready. Mark, validate, approve, monitor, improve (course workflow). Deployment plan requires monitoring and rollback; Session 13 covers runtime.

Accuracy/latency/cost trade-off: end-to-end latency includes networking, retrieval, tool calls and inference. Example supplementary: 40+80+120+260=500 ms sequential total; parallel calls may differ. LLM token cost and retries affect cost per successful task. Compare quality, reasoning/format correctness, output length, caching/routing, streaming vs batch and resource budget; feasible candidates satisfy hard limits first.

## 14. Notebook walkthrough — reconstructed from spoken demonstration [Taught pp.28–50; original code pending]

Class uses 6,000 customers × four periods (0,1,2,3) =24,000 rows, x1–x4 normally distributed, hidden customer-specific effect shared across observations, period-dependent relationship, binary outcome generated by binomial(1,p), missingness. Transcript gives coefficients .9 x1, −.7 x2, .4 x3 and a period-related x4 term, but exact intercept, coefficient and missingness settings are unclear. The original notebook also includes evaluation contract checks, row split and GroupKFold, temporal validation, bootstrap and paired model comparison (logistic regression vs random forest), threshold grid .01–.99, top fractions 1/5/10/20%, calibration with isotonic, unified metrics, slices, hard cases, OOD, benchmark and regression. Last topics briefly shown or assigned for self-reading.

### 14.1 Independent teaching implementation
Install numpy pandas scikit-learn. Code is a reconstructed illustrative equivalent, not verbatim professor code. Outputs are generated when run locally; no classroom result fabricated. Purpose: understand each stage and its output.

```python
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, GroupKFold, cross_val_score
from sklearn.metrics import (roc_auc_score, average_precision_score,
    accuracy_score, balanced_accuracy_score, confusion_matrix,
    precision_score, recall_score, brier_score_loss, log_loss)
rng = np.random.default_rng(42)
n = 6000
ids = np.repeat(np.arange(n), 4)
period = np.tile(np.arange(4), n)
X = rng.normal(size=(4*n,4))
hidden = np.repeat(rng.normal(size=n),4)
z = -.5 + .9*X[:,0] - .7*X[:,1] + .4*X[:,2] + .2*period*X[:,3] + hidden
p = 1/(1+np.exp(-z))
y = rng.binomial(1,p)
X[rng.random(X.shape)<.03] = np.nan
df = pd.DataFrame(X,columns=['x1','x2','x3','x4'])
df['customer_id'],df['period'],df['target'] = ids,period,y
features=['x1','x2','x3','x4']
assert len(df)==24000
assert not df.duplicated(['customer_id','period']).any()
assert set(df.target.unique()) <= {0,1}
def lr():
    return make_pipeline(SimpleImputer(strategy='median'),
                         StandardScaler(), LogisticRegression(max_iter=1000))
# Compare row and group splits; neither is a substitute for temporal test.
tr,va=train_test_split(np.arange(len(df)),test_size=.25,
                      stratify=df.target,random_state=42)
m=lr().fit(df.iloc[tr][features],df.iloc[tr].target)
print('Row AUC',roc_auc_score(df.iloc[va].target,
                             m.predict_proba(df.iloc[va][features])[:,1]))
print('Shared customers',len(set(ids[tr]) & set(ids[va])))
cv=GroupKFold(n_splits=4)
scores=cross_val_score(lr(),df[features],df.target,groups=ids,
                       cv=cv,scoring='roc_auc')
print('Group AUC',scores.mean(),scores.std(ddof=1))
for t in [1,2,3]:
    train=df[df.period<t]; val=df[df.period==t]
    model=lr().fit(train[features],train.target)
    pred=model.predict_proba(val[features])[:,1]
    print('Period',t,'ROC',roc_auc_score(val.target,pred),
          'AP',average_precision_score(val.target,pred))
```

**Walkthrough:** np.repeat repeats customer ID four times; np.tile repeats sequence 0–3 for each customer. X has shape (24000,4). Hidden effect is generated but not supplied as feature. Sigmoid turns latent score z into probability. Binomial draws a binary outcome; identical probabilities need not produce identical labels. Missingness injected after target generation. Median imputer, scaler and classifier in pipeline fit on training only. Random split returns 18,000 train and 6,000 validation rows; group CV holds entities out; temporal loop trains earlier periods only. Shared hidden effects create dependence, but row-split AUC need not be higher because ID is excluded and overlap alone does not guarantee exploitation. Match split to deployment rather than maximize score. Original reported approximate .75 AUC values; exact values/metric names inconsistent in transcript.

### 14.2 Compare models and quantify uncertainty
Use periods 0–1 to train, 2 to choose policy/calibration, 3 for final evidence. This supplementary example uses one row per customer in each evaluation period so row bootstrap is appropriate under independent customer assumption; it is conditional on fixed fitted models.

```python
train=df[df.period<2]
valid=df[df.period==2]
test=df[df.period==3]
a=lr().fit(train[features],train.target)
b=make_pipeline(SimpleImputer(strategy='median'),
    RandomForestClassifier(n_estimators=100,random_state=42,n_jobs=-1))
b.fit(train[features],train.target)
yv=valid.target.to_numpy()
yt=test.target.to_numpy()
pa_v=a.predict_proba(valid[features])[:,1]
pb_v=b.predict_proba(valid[features])[:,1]
pa=a.predict_proba(test[features])[:,1]
pb=b.predict_proba(test[features])[:,1]
def paired_bootstrap(y,pa,pb,n_boot=3000):
    rng=np.random.default_rng(42)
    ds=[]
    for _ in range(n_boot):
        ix=rng.integers(0,len(y),len(y))
        if len(np.unique(y[ix]))<2: continue
        ds.append(roc_auc_score(y[ix],pb[ix])-roc_auc_score(y[ix],pa[ix]))
    ds=np.array(ds)
    return {'delta_b_minus_a':roc_auc_score(y,pb)-roc_auc_score(y,pa),
            'ci_lower':np.quantile(ds,.025),'ci_upper':np.quantile(ds,.975),
            'prob_b_better_bootstrap':np.mean(ds>0),'valid_replicates':len(ds)}
# Only compare on final test after candidates and policies fixed;
# use validation for selection instead.
print(paired_bootstrap(yv,pa_v,pb_v))
```
Read delta sign, interval relative to zero, effect size and valid replicates. If interval inconclusive, consider cost, explainability and latency. Do not tune models on final test output.

### 14.3 Thresholds, top K, unified metrics and calibration

```python
def report(y,p,t=.5):
    pred=(p>=t).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return dict(n=len(y),prevalence=y.mean(),roc_auc=roc_auc_score(y,p),
        ap=average_precision_score(y,p),accuracy=accuracy_score(y,pred),
        balanced_accuracy=balanced_accuracy_score(y,pred),
        precision=precision_score(y,pred,zero_division=0),
        recall=recall_score(y,pred,zero_division=0),
        brier=brier_score_loss(y,p),logloss=log_loss(y,p,labels=[0,1]),
        tn=tn,fp=fp,fn=fn,tp=tp,alerts=tp+fp,cost=2*fp+10*fn)
grid=pd.DataFrame([{'threshold':t,**report(yv,pa_v,t)}
                   for t in np.linspace(.01,.99,99)])
feasible=grid[grid.alerts<=300]
print(feasible.sort_values('cost').head())
# For a fixed review fraction, rank rather than use a fixed threshold.
def topk(y,p,fraction):
    k=max(1,int(len(y)*fraction))
    ix=np.argsort(-p,kind='stable')[:k]
    hits=y[ix].sum()
    return dict(k=k,precision=hits/k,recall=hits/y.sum(),
                lift=(hits/k)/y.mean())
print(pd.DataFrame([topk(yv,pa_v,f) for f in [.01,.05,.10,.20]]))
from sklearn.isotonic import IsotonicRegression
cal=IsotonicRegression(out_of_bounds='clip').fit(pa_v,yv)
pa_cal=cal.predict(pa)
# Independent test: assess fixed before/after calibration
print('Brier',brier_score_loss(yt,pa),brier_score_loss(yt,pa_cal))
print('Log loss',log_loss(yt,pa),log_loss(yt,pa_cal))
```

Interpretation: report includes threshold-independent ranking and probability metrics alongside threshold-dependent decisions. Grid varies policy without model refitting; cost values are illustrative business assumptions. If no feasible threshold, explicit no-review policy or top K may be needed. Top K ties need documented rule; undefined prevalence/recall for no positives must be handled in production. With 6,000 cases, fractions yield 60,300,600,1200. Class transcript describes precision falling and recall rising as review depth grows; recall is nondecreasing for nested top-K sets, precision need not monotonically decline. Exact displayed precision values garbled. Isotonic fit uses validation only, test compares locked mappings. For actual policy selection, recalibrate then choose threshold using appropriate separate validation or out-of-fold protocol. Do not select best variant after inspecting final test.

### 14.4 Slices, hard cases, robustness and benchmark output

```python
ev=test.copy()
ev['score']=pa
ev['risk_band']=pd.cut(ev.score,[0,.25,.5,.75,1],include_lowest=True)
ev['pred']=(ev.score>=.5).astype(int)
for band,g in ev.groupby('risk_band',observed=True):
    print(band,len(g),g.target.mean(),g.score.mean(),
          (g.pred==g.target).mean())
fn=ev[(ev.target==1)&(ev.pred==0)].sort_values('score')
fp=ev[(ev.target==0)&(ev.pred==1)].sort_values('score',ascending=False)
print(fn[['customer_id','period','score']].head())
print(fp[['customer_id','period','score']].head())
# Illustrative feature shift, same underlying held-out labels.
shifted=test[features].copy()
shifted['x1']+=1.0
p_shift=a.predict_proba(shifted)[:,1]
print('Clean vs shifted AUC',roc_auc_score(yt,pa),roc_auc_score(yt,p_shift))
```
Risk band rows show n, actual prevalence, mean predicted probability, accuracy. A slice containing only one class cannot have defined ROC-AUC. Hard FN lowest scores, hard FP highest scores; inspect actual records and feature lineage. Synthetic x1 shift is a stress test, not evidence of real geography. Benchmark should record same split, metrics, versions and measured timing. Regression practical is mentioned briefly; original notebook needed for exact code. Supplementary examples above are not executed for this publication.

## 15. Exam-style output interpretation (complete model answers)

**Q1.** Random CV AUC .82, grouped CV .74. New customers are deployment population. Which evidence matters? **Answer:** grouped evaluation better matches unseen customers; investigate entity overlap and uncertainty rather than choosing higher score.

**Q2.** Overall accuracy 91%, critical group 55%, group size 100. Promote? **Answer:** aggregate hides gap. Evaluate subgroup FP/FN, sample size and CI against pre-defined gates; investigate before promotion.

**Q3.** Model A ROC .86, B .84, B has higher AP and top-50 recall; only 50 reviews/day. **Answer:** compare precision/recall@50, missed loss and review costs, calibration and uncertainty on same cases; B may better serve actual operating point, not automatically.

**Q4.** Delta B−A=.012, CI [−.008,.031], B doubles inference cost. **Answer:** no conclusive superiority; check minimum business improvement and latency budget, retain incumbent or collect evidence.

**Q5.** Accuracy unchanged after isotonic, Brier falls .20→.17. **Answer:** probability quality improved on held-out data without necessarily changing classifications; check log loss, reliability bins, slices and locked policy cost.

**Q6.** Model performs well with a feature recorded after default. Removing it collapses AUC. **Answer:** target/temporal leakage; rebuild point-in-time features and repeat validation. Not evidence that production model is intrinsically poor or good until honest test.

**Q7.** Forecast A RMSE lower but incurs high stockout cost. **Answer:** evaluate asymmetric loss, quantile predictions, location/product slices and operational outcome.

**Q8.** Why does precision@1=.96 not imply excellent coverage? **Answer:** precision is fraction of selected cases positive, recall fraction of all positives captured. Small K may capture very few total events; examine lift and capacity together.

**Q9.** Why bootstrap paired scores? **Answer:** both models tested on same rows, resample common indices to preserve pairing; delta interval addresses uncertainty of difference. Group/block resampling if dependence.

**Q10.** A model passes average metrics but no OOD testing, no model card, no latency evidence. **Answer:** do not claim production readiness. Identify relevant stress tests, acceptance constraints, artifact provenance, residual risks and owners; approve only with adequate evidence.

## 16. Coverage audit and missing material

| PDF pages | Topics | Coverage |
|---|---|---|
| 468–475 | Goals, decision, evaluation contract/population | Sections 0–2; taught |
| 476–480 | Splits, nested CV, leakage, interpretability and invalid-model lab | Sections 3–4; lab design PPT, original execution unconfirmed |
| 481–486 | Classification/ranking/regression, cost, calibration, uncertainty | Sections 5–10; MAP/NDCG/quantile details supplemented |
| 487–490 | Errors, slices, hard cases, ID/OOD | Sections 11–12 |
| 491–498 | Benchmark, acceptance, challenger/fraud/demand cases | Sections 7–9,13,15 |
| Transcript pp.28–50 | Synthetic customer notebook and Q&A | Section 14; reconstructed, not verbatim |

**Most important missing reference:** professor's Session 12 validation/evaluation Jupyter notebook (or Python PDF with displayed outputs). Search course portal for 6,000 customers × four periods, GroupKFold, temporal validation, bootstrap CI, paired bootstrap, top-K, isotonic calibration, Brier/log loss, error analysis and ID/OOD. The twelve DATA303 labs previously supplied do not replace it. No need to resend slides; full-course PDF now available. Session 13 runtime evaluation was explicitly deferred. Official deck pages 499 onward support subsequent chapters but are not evidence of classroom coverage until matching transcript reviewed.
