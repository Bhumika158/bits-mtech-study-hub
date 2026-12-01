# Session 14 — Model Selection and Trade-offs

SS ZG662 | Dr. Minati Rath | November 28, 2026 | 2h 5m 58s

[Master index](README.md) · [Session 12: Evaluation](SESSION-12-Validation-and-Evaluation.md) · [Session 13: Monitoring](SESSION-13-Runtime-Evaluation-and-Monitoring.md) · [Session 15: Deployment](SESSION-15-Deployment-Architecture-and-MLOps.md)

## Sources and examination guidance

Primary sources: November 28 transcript, 57 pages; Intro_AI_Watermarked.pdf physical pages 526–557. Session 14 was taught after Session 15, explicitly confirmed at 6:07. The last ~24 minutes revisit Session 12 metrics. [PPT] identifies original slide examples; [Taught] identifies lecture discussion; [Supplement] denotes added worked explanations, diagrams, assumptions or code. All diagrams below are supplementary. No original notebook demonstrated in this session.

Exam discussion (0–6 min, 1:27–1:42, 2:03–end): 30 marks; questions can integrate pre-mid and post-mid modules, no separated weightage specified; duration set by examination department. Professor permits highlighting/pencil marking without added writing, selective printing of watermarked slides, warns against extra tabs/indexes. Follow official examination instructions. At 1:27: she explicitly says merely naming the winning model receives no credit; explain multi-objective analysis, Pareto comparison, constraints and costs. At 1:41: approach is evaluated rather than a universal final model. This document is for preparation, not an authorized exam attachment.

## 0. Why model selection is an enterprise decision

Imagine you manage a bank's loan-default system. Three data science teams propose models. A ranks risky borrowers exceptionally well but costs more and needs powerful hardware. B ranks slightly less well but estimates probability reliably and explains its decisions. C is fast and inexpensive but deteriorates in economic stress. Which should be deployed?

A model is a mathematical function; a production system includes features, hardware, serving, rules, people and consequences. Selecting maximum accuracy alone ignores the actual problem. The same score might support different policies: a predicted risk of .70 and .80 both trigger review under a .60 cutoff. A small ranking gain may not change any decision. Conversely, improved calibrated probabilities could change pricing or capital estimates even if ranking is identical.

```mermaid
flowchart TD
 A["Business decision and error consequences"] --> B["Candidate models and serving designs"]
 B --> C["Mandatory safety, cost and latency gates"]
 C --> D["Compare feasible trade-offs"]
 D --> E["Validate economic benefit, uncertainty and robustness"]
 E --> F["Approve champion with explicit conditions"]
 F --> G["Monitor, compare challenger, reconsider"]
```

Stakeholders: data science seeks predictive evidence; technology seeks latency, throughput and scalability; finance seeks total cost and ROI; risk seeks explainability, auditability and controlled losses; business seeks customer experience and sustained utility. The manager must integrate rather than maximize one team's metric.

## 1. Multi-objective optimization [PPT 530; taught pp.7–11]

Notation from slides:
- A(M): predictive performance (e.g., AUC, recall, or other justified metric).
- L(M): inference latency; smaller better.
- C(M): operating cost; smaller better.
- I(M): interpretability; larger better if scored consistently.
- S(M): scalability; larger better under a defined workload.
- R(M): relevant risk measure; smaller better.

Maximize A(M), I(M), S(M); minimize L(M), C(M).
Feasible set M* = {M : L(M) ≤ Lmax, C(M) ≤ Cmax, R(M) ≤ Rmax}.

This set notation means keep only candidate models whose measured latency, cost and risk are within permitted limits. A hard constraint is not a weight. A weighted score can rank feasible models if units are normalized and weights justified, but cannot authorize a model that fails a mandatory gate.

PPT discussion: AUC .89→.91, operating cost increases 300%. AUC increases .02 (2 percentage points); an increase **by** 300% means final cost 4× original, not 3×. Transcript says .81 at one point; use slide value for this question. If baseline ₹1 lakh/month, new cost ₹4 lakh, incremental ₹3 lakh. Need expected improvement in decisions, not just the AUC increase. AUC measures ranking, not proportion of extra defaults prevented.

## 2. Pareto optimality — full original classroom question [PPT 531–532]

### 2.1 Given and ask
A manager must compare four models using AUC (maximize), P95 latency (minimize), monthly cost (minimize). Determine dominated candidates and the Pareto frontier.

| Model | AUC ↑ | P95 ms ↓ | Monthly cost ₹ lakh ↓ |
|---|---:|---:|---:|
| A | .92 | 300 | 8 |
| B | .90 | 100 | 4 |
| C | .88 | 180 | 6 |
| D | .91 | 250 | 9 |

### 2.2 What domination means
X dominates Y if X is at least as good in EVERY included objective and strictly better in at least one. Winning two out of three does not suffice. A frontier is the set of models not dominated by any other model. It narrows choices without arbitrarily combining incomparable units.

### 2.3 Every pair compared

| Pair | Comparison | Conclusion |
|---|---|---|
| A,B | A better AUC; B faster and cheaper | Neither dominates |
| A,C | A better AUC; C faster and cheaper | Neither dominates |
| A,D | A better AUC and cost; D faster | Neither dominates |
| B,C | B better AUC, latency, cost | B dominates C |
| B,D | D better AUC; B faster and cheaper | Neither dominates |
| C,D | D better AUC; C faster and cheaper | Neither dominates |

**Important source correction:** slide 532 says A dominates D and frontier A,B. The table contradicts that statement: A latency 300 ms is worse than D's 250 ms. The professor even notes D is better on one criterion in transcript p.13 but uses a majority comparison. Under the actual Pareto definition, **frontier = A, B, D**. C is dominated by B. D is not dominated unless another constraint excludes it or the table is corrected. In an exam show the exact inequalities and explain discrepancy if using the slide.

```mermaid
flowchart LR
 B["B: .90 / 100 ms / ₹4L"] -->|"Dominates on all three"| C["C: .88 / 180 ms / ₹6L"]
 A["A: .92 / 300 ms / ₹8L"] ---|"Trade-off"| B
 A ---|"Trade-off"| D["D: .91 / 250 ms / ₹9L"]
 B ---|"Trade-off"| D
```

### 2.4 Why a frontier does not decide for us
If maximum latency is 200 ms and cost budget ₹7 lakh, only B,C feasible, then B dominates C. If latency ceiling 300 ms and cost ceiling ₹9 lakh, A,B,D remain non-dominated. Choose using decision economics, risk and constraints. If another objective is introduced (e.g. interpretability), recompute dominance using measured values; do not assume omitted objectives equal.

## 3. Hard constraints versus soft preferences [PPT 533]

Hard constraints: P95 below 100 ms, cost within approved budget, subgroup risk limits, security/privacy and auditable output. Soft preferences: higher AUC, cheaper infrastructure, easier maintenance, better calibration, lower complexity. A preference can become a gate if business requires it.

**Supplement question:** models X,Y,Z have AUC .97,.90,.92; P95 120,80,95 ms; monthly costs ₹4L,₹3L,₹6L. Mandatory latency <100 ms and cost ≤₹5L. X fails latency, Z fails cost, Y passes both. Y is the only feasible model even though its AUC is lowest. Check remaining risk gates before approval.

```mermaid
flowchart TD
 A["All models"] --> B{"Hard requirements met?"}
 B -->|"No"| C["Exclude or remediate"]
 B -->|"Yes"| D["Feasible set"]
 D --> E["Pareto and soft preferences"]
 E --> F["Sensitivity to changed costs / volume / limits"]
 F --> G["Conditional recommendation"]
```

Strict inequality matters: 100 ms fails a requirement **below** 100 ms but passes **at most** 100 ms. Sensitivity analysis changes plausible assumptions and recomputes the decision, not the data to force preferred results.

## 4. Expected business loss — original slide calculation [PPT 534]

### 4.1 Problem and given
Bank decides whether to approve an applicant. p=P(default)=.08, loss if approved borrower defaults ₹2,00,000; opportunity loss if rejected borrower would repay ₹30,000; manual review costs ₹500. Compare automatic approval and rejection.

ExpectedLoss(Approve)=p×Cdefault = .08×200000=₹16,000.
ExpectedLoss(Reject)=(1−p)×Creject=.92×30000=₹27,600.
Approve has lower expected loss by ₹11,600 under the two-action assumptions.

What does expected mean? Across many comparable applicants, average modeled loss per decision, not a guaranteed bill for this applicant. The ₹500 review fee does not mean total review loss ₹500: downstream decisions may still be wrong. Need expected residual loss after review.

### 4.2 Derive decision threshold [Supplement]
Approve when p×200000 ≤ (1−p)×30000.
230000p ≤ 30000 → p≤.1304348. At 13.04% indifferent under these costs. At p=.20, approve loss ₹40,000; reject loss ₹24,000, so reject is lower. This threshold is not necessarily .5, and p must be calibrated. Include interest, recoveries, capital, other cash flows, regulatory constraints and fairness in real decisions.

```mermaid
flowchart TD
 P["Calibrated default probability p=.08"] --> A["Approve: .08 × ₹200,000 = ₹16,000"]
 P --> R["Reject: .92 × ₹30,000 = ₹27,600"]
 A --> D["Approval lower expected loss"]
 R --> D
 P --> H["Review: ₹500 + expected residual decision loss"]
```

### 4.3 Value of review [Supplement]
If review could reduce expected loss from ₹16,000 to ₹14,000 before fee, total ₹14,500, net benefit ₹1,500. If reduction only ₹200, review total ₹16,300, not economically beneficial under those assumptions. Review effectiveness, capacity, delayed response and safety constraints must be evaluated.

## 5. Selective prediction and rejection option [PPT 535; taught pp.15–17]

Reject option means abstaining from automated prediction/decision, not automatically rejecting a loan. The slide uses P(default) as score.

| Application | Probability | Illustrative action with uncertainty band .45–.55 |
|---|---:|---|
| A | .02 | Low-risk automated processing |
| B | .08 | Low-risk automated processing |
| C | .48 | Abstain / review |
| D | .51 | Abstain / review |
| E | .94 | High-risk flag under approved policy |

Original probabilities preserved from slide; transcript mixes values and action directions. With a .5 classification boundary C,D are close. The band is illustrative, not the economic threshold from section 4. Confidence and risk differ: .94 indicates high estimated default risk, not 94% certainty the estimate is valid. Out-of-distribution inputs can yield overconfident scores.

```mermaid
flowchart TD
 A["Score and uncertainty evidence"] --> B{"Within approved automated scope?"}
 B -->|"Low risk, reliable"| C["Automatic processing"]
 B -->|"Ambiguous / unfamiliar"| D["Additional features or human review"]
 B -->|"High risk, reliable"| E["Flag under approved policy"]
 C --> F["Outcome ledger"]
 D --> F
 E --> F
```

Coverage = automated predictions / all eligible cases. Selective risk = errors among automated cases / automated cases. Here coverage=3/5=60%; cannot compute risk without mature labels.

Original slide coverage/risk example, converted to counts for 2,000 cases [Supplement]:
| Coverage | Automated | Manual | Selective error rate | Automated errors |
|---:|---:|---:|---:|---:|
| 100% | 2000 | 0 | 8% | 160 |
| 90% | 1800 | 200 | 5% | 90 |
| 80% | 1600 | 400 | 3% | 48 |
| 70% | 1400 | 600 | 1.5% | 21 |

If manual capacity 400, 70% coverage infeasible. At 80% coverage, 48 automatic errors remain; manual errors unknown. Cannot call 3% overall error. More abstention does not guarantee improvement unless uncertainty identifies difficult cases. Plot risk-coverage curve, monitor by subgroup and maturity. The class discusses obtaining additional financial features at later stages rather than every feature for every applicant.

## 6. Probability calibration [PPT 536; taught pp.17–20]

Discrimination asks whether higher-risk borrowers rank above lower-risk borrowers. Calibration asks whether predicted probabilities match observed frequencies. AUC unchanged under strictly increasing score transformation, but probability quality may worsen.

**Supplement calculation:** 100 borrowers in a group, 20 default. Model A assigns .20 to all; B assigns .05 to all. A Brier=(20×.8²+80×.2²)/100=.16. B Brier=(20×.95²+80×.05²)/100=.1825. A better probability estimates here. A score .95 is not evidence of calibration just because it is extreme. In lecture, student prefers B's extreme scores; professor discusses implications; the technically sound rule is choose validated reliable probabilities, not unsupported confidence.

Reliability diagram plots mean predicted probability versus observed frequency by bin; ideal diagonal. Brier and log loss explained in Session 12. Calibration intercept/slope: fit logistic calibration logit(P(Y=1))=a+b logit(p), ideal a=0,b=1 (when both fitted, under appropriate assumptions). Intercept detects systematic shift and slope over/under-confidence; b<1 often indicates overly extreme predictions. Platt scaling fits sigmoid on scores, isotonic fits monotonic function, temperature scaling divides logits by positive T before softmax. Fit on separate calibration/validation data; evaluate independent test and subgroups/time. Not all methods preserve ranking exactly (ties from isotonic).

### 6.1 Temperature scaling from scratch [Taught; Supplement math]
Logits are raw class scores. For logits [2,1,0], softmax probability exp(z_i/T)/sum exp(z_j/T). T=1 gives [.665,.245,.090]; T=2 gives [.506,.307,.186]; T=.5 gives [.867,.117,.016]. Larger T softens, smaller sharpens. Positive T preserves class order for a fixed input. Choose T using validation loss, not an arbitrary desire for confidence. Calibration temperature differs from sampling temperature for generated text.

### 6.2 Off-slide CLIP contrastive learning [Taught pp.19–20]
Professor describes 5,000 images with 5 captions each, matching image-caption pairs positive, other captions negative. Total captions 25,000. For one image: 5 positive, 4,999×5=24,995 nominal negatives. Across all images: 125,000,000 possible pairs, 25,000 annotated positives. Other captions might actually describe similar scenes (false negatives). This is a conceptual all-pairs example; common training uses batches and must handle multiple positives appropriately.

```mermaid
flowchart TD
 I["Image"] --> E["Image encoder"]
 T["Matching and other captions"] --> F["Text encoder"]
 E --> S["Cosine similarity matrix"]
 F --> S
 S --> D["Scale similarity logits by temperature"]
 D --> L["Contrastive objective favors matching pairs"]
 L --> U["Update encoder / projection parameters"]
```

Temperature controls sharpness and relative weight of hard negatives; it does not change the count of positive/negative examples or automatically balance classes. CLIP-style models use learned/selected logit scaling. Distinguish training temperature from post-hoc calibration. See Session 10 for projection and cosine.

## 7. Statistical uncertainty [PPT 537]

Original table: A ROC-AUC .892, PR-AUC .412; B ROC-AUC .898, PR-AUC .418. Differences .006 each. Both evaluated on same cases, so errors correlated.

Question: is B definitely better? No. Estimate paired difference using common bootstrap indices, confidence interval, DeLong test for correlated ROC-AUC where appropriate, temporal stability and practical significance. Illustrative paired delta CI [−.004,.016] includes zero; evidence insufficient, not proof equal. If CI [.003,.009] excludes zero, gain may be reliable yet not justify cost. DeLong applies to ROC-AUC, not automatically AP/PR-AUC. For dependent records use appropriate cluster/block resampling.

```mermaid
flowchart LR
 A["Same evaluation records"] --> B["Resample common indices"]
 B --> C["AUC A"]
 B --> D["AUC B"]
 C --> E["Delta B − A"]
 D --> E
 E --> F["Repeat; CI and effect size"]
 F --> G["Decision economics and gates"]
```

If incremental prevented loss ₹50,000/month but cost increases ₹2L/month, statistically better model may be economically inferior. A small gain on millions of high-value events can also be valuable. Do not infer savings from AUC alone; measure actual operating point and outcomes.

## 8. Advanced validation and stress testing [PPT 538–539]

Temporal: train 2021–2023, validate 2024, test 2025. Rolling: train Jan–Dec of prior year, validate next Jan–Mar; shift window forward three months, validate Apr–Jun. Group: keep same customer/machine/hospital together when testing unseen entities. OOD: evaluate changed deployment population. Stress: specifically adverse conditions. These are different questions, not interchangeable. Prevent time leakage and label immaturity. See Session 12 for complete splits.

Original robustness table:

| Condition | A AUC | B AUC |
|---|---:|---:|
| Normal | .92 | .90 |
| Moderate stress | .82 | .88 |
| Severe stress | .73 | .85 |

A severe drop .19; B .05. B gives .12 higher severe AUC. B is more robust in shown scenarios, even though A wins normal. Supplement: assumed scenario probabilities .70/.20/.10 give weighted illustrative AUC summaries A=.881, B=.891; not pooled AUC and not business utility. Actual deployment frequency uncertain; use sensitivity and hard severe-risk criteria. The transcript has a contradictory spoken model name after confirming B; table establishes comparison.

Stress tests: perturb plausible inputs (income decreases); missing feature (salary absent); outlier (very large amount); distribution shift (new region); adversarial manipulation (strategic inputs); subgroup stress (underrepresented group). Simulated inputs alone don't establish real future labels; use credible historical stresses, appropriate simulations and outcome evidence. Report performance, calibration, uncertainty and service failures.

## 9. Fairness-aware selection [PPT 540; taught pp.23–25]

Original overall accuracy 90%, group A 94%, B 82%, gap 12 points. Could reflect sample size, prevalence, data quality, relationship differences, historical bias or error rates. Aggregate hides group disparity. No universal requirement to remove protected fields from audit; lawful and privacy-preserving auditing may require them. Do not infer intrinsic group behavior.

### 9.1 Full numerical example [Supplement]
Positive = qualified applicant, same definition across groups.
| Group | TP | FP | FN | TN | Total |
|---|---:|---:|---:|---:|---:|
| A | 40 | 10 | 10 | 40 | 100 |
| B | 20 | 10 | 20 | 50 | 100 |

Demographic parity: positive prediction rate A=(40+10)/100=.50, B=.30; gap .20.
Equal opportunity: TPR A=40/50=.80, B=20/40=.50; gap .30.
Equalized odds: require comparable TPR and FPR. FPR A=10/50=.20, B=10/60=.1667; gap .0333. Both criteria need checking.
Calibration by group: for cases given .7 probability, observed positive fraction should be near .7 in each group. Cannot calculate from confusion matrix alone, need scores.

```mermaid
flowchart TD
 A["Group-level data and model scores"] --> B["Positive selection rates"]
 A --> C["TPR and FPR"]
 A --> D["Probability reliability"]
 B --> E["Demographic parity"]
 C --> F["Equal opportunity / equalized odds"]
 D --> G["Calibration by group"]
 E --> H["Applicable fairness requirements and uncertainty"]
 F --> H
 G --> H
```

Criteria can conflict with unequal prevalence and imperfect models. Investigate sample sizes, confidence intervals, data and label quality. Choose relevant lawful criteria before model selection, not after seeing results.

## 10. Model stability and operational fragility [PPT 541]

A uses 50 features and 500 engineered interactions, complex preprocessing. B uses 15 simpler features. Interactions are derived features such as income×debt ratio; they can encode useful relationships but introduce dependencies. Feature count alone does not prove fragility.

Stability dimensions:
| Type | What to test |
|---|---|
| Prediction | Small legitimate perturbation → reasonable score change |
| Parameter | Refits under samples/seeds → stable parameters or explanations as appropriate |
| Performance | Metrics across time and cohorts |
| Feature | Availability, importance, semantics and distributions |
| Operational | Entire pipeline reliability, latency and fallback |

If critical feature available in only 70% of production requests, 30% need fallback/imputation/review. A model's test performance on complete rows is not sufficient. With 10,000 requests, 3,000 affected. Validate missingness patterns and fallback quality. Simpler model often easier to govern but may miss important interactions.

## 11. Tail latency and throughput [PPT 542]

Original fraud service processes 10,000 transactions/s.
| Model | P50 | P95 | P99 |
|---|---:|---:|---:|
| A | 15 ms | 80 ms | 250 ms |
| B | 25 ms | 55 ms | 90 ms |

A typical request faster; B tail better. At 10,000/s, 1% corresponds roughly 100 requests/s in tail (ties and window definitions matter). Under P99≤120 ms, B passes A fails. Measure concurrent throughput, CPU/GPU, memory, cold start, retrieval/network, peak traffic, errors. End-to-end latency = feature retrieval + preprocessing + inference + postprocessing + network for sequential nonoverlapping spans; quantiles cannot generally be added.

Supplement: retrieval 70 ms, preprocess 10, inference 20, postprocess 5, network 15 →120 ms. Halving inference saves 10 ms; improving retrieval to 30 saves 40 ms. Select complete serving system not just fast algorithm.

## 12. Queueing theory — original calculation [PPT 543; taught p.26]

### 12.1 Why waiting time rises near capacity
Customers arrive randomly; a server completes requests at finite rate. Even when average arrival below capacity, bursts create queues. M/M/1 is simplified: Poisson arrivals, exponential service time, one server, stationary rates, stable λ<μ. First M describes memoryless interarrival, second service, 1 server.

λ = arrival rate (requests/s); μ = service rate (requests/s); ρ=λ/μ utilization; W=1/(μ−λ) mean total time in system including service; Wq=W−1/μ mean waiting time; L=λW average number in system by Little's law.

**Given:** μ=100/s; λ increases 80→95/s. Calculate utilization and response time.

| λ | ρ | W seconds | W ms | Wq ms | L |
|---:|---:|---:|---:|---:|---:|
| 80 | .80 | 1/20=.05 | 50 | 40 | 4 |
| 95 | .95 | 1/5=.20 | 200 | 190 | 19 |

Traffic increase=(95−80)/80=18.75%; response time becomes 4× (300% increase). Service time remains 10 ms; waiting increases. At λ=μ, no finite stationary mean; λ>μ overload. These are theoretical average values, not P95/P99.

```mermaid
flowchart LR
 A["Arrival λ requests/s"] --> Q["Queue: waiting time Wq"]
 Q --> S["One server: μ requests/s"]
 S --> O["Completion"]
```

| Utilization with μ=100 | 50% | 80% | 90% | 95% | 99% |
|---|---:|---:|---:|---:|---:|
| Mean W ms | 20 | 50 | 100 | 200 | 1000 |

```text
Mean response (ms) grows nonlinearly
50%     20  |
80%     50  |#
90%    100  |##
95%    200  |####
99%   1000  |####################
```

Design implication: capacity headroom, realistic load tests, queue limits, scaling and fallback. Multi-server, batching and non-exponential traffic need different models; do not apply M/M/1 blindly.

## 13. TCO and break-even [PPT 544]

Total cost of ownership includes infrastructure, engineering maintenance, monitoring/data infrastructure, retraining, governance, incident recovery and other relevant costs over lifecycle. Original monthly example:
| Cost | A gradient boosting | B logistic regression |
|---|---:|---:|
| Infrastructure | ₹4L | ₹1L |
| Maintenance | ₹2L | ₹1L |
| Monitoring/data | ₹1L | ₹.5L |
| Total | ₹7L | ₹2.5L |

Incremental cost=₹4.5L/month. A prevents 10 additional defaults, net loss avoided per default ₹75,000. Incremental benefit=₹7.5L; incremental net benefit=₹3L/month. Incremental ROI relative to added recurring cost=3/4.5=66.7% (supplement). Break-even defaults=450000/75000=6/month. At 4 defaults net=−₹1.5L; at 6 zero; at 10 +₹3L. If one-time migration ₹12L, simple payback=12/3=4 months under constant assumptions; distinguish recurring break-even from payback. Risk and discounting matter for longer horizon.

```mermaid
flowchart TD
 A["Extra monthly cost ₹4.5L"] --> B["Break-even: 6 × ₹75,000"]
 C["10 extra prevented defaults"] --> D["Benefit ₹7.5L"]
 D --> E["Net incremental benefit ₹3L"]
 A --> E
```

## 14. Compression and inference optimization [Taught pp.26–27; PPT 545 onward]

**Problem:** large model meets quality, fails storage/latency. Optimize candidate then retest same gates.

| Technique | Mechanism | Trade-off |
|---|---|---|
| Quantization | Represent weights/activations at reduced precision, e.g. FP32→INT8 | Lower storage/bandwidth; error and hardware support |
| Pruning | Remove less useful weights/structures | Sparsity may not speed runtime without support |
| Knowledge distillation | Train student using teacher soft targets and labels | Smaller architecture may lose critical behavior |
| Hardware-aware optimization | Choose kernels, precision, compilation, batching for actual CPU/GPU/device | Throughput/latency, compatibility and engineering costs |

Supplement: 10M FP32 weights=40MB decimal; INT8=10MB raw, 4× smaller, not necessarily 4× faster; scales and metadata add overhead. Simple quantization example scale .1, zero point 0: weight .34 → round(3.4)=3 → .30, error −.04; clip to supported integer range. Quantization calibration estimates suitable ranges (different from probability calibration). Pruning 30% of 10M leaves 7M nonzero weights; dense zeroed tensor may still occupy same memory. Structured pruning can reduce dimensions. Validate precision/recall, calibration, critical slices and end-to-end performance. Distillation details Session 13, LoRA Session 11: LoRA reduces trainable updates, not necessarily inference size.

## 15. Model cascades and dynamic routing [Taught p.28]

A lightweight first stage scores every transaction; complex model handles selected ambiguous/high-risk cases; human investigates unresolved cases. Goal: allocate expensive computation where it improves decisions. Routing is part of policy, not purely classifier training.

```mermaid
flowchart TD
 T["All transactions"] --> A["Fast lightweight model"]
 A -->|"Clear and approved scope"| D["Decision"]
 A -->|"Ambiguous / elevated risk"| B["Complex second-stage model"]
 B -->|"Reliable"| D
 B -->|"Uncertain"| H["Human review"]
 H --> D
 D --> L["Outcome and monitoring"]
```

Supplement calculation: one million transactions, stage 1 cost ₹.01 each, stage 2 ₹.10 each, 10% routed. Cost=1M×.01+100k×.10=₹20,000, versus ₹100,000 if stage 2 alone handles all. Savings ₹80,000 before other costs. If stage 1 takes 10 ms, additional stage 2 takes 90 ms sequential, 90% requests 10 ms and 10% 100 ms, mean 19 ms, nearest-rank P95=100 ms. Averages hide second-stage tail. Missed fraud at stage 1 may never be recovered; evaluate entire routed policy, second-stage population, capacity and fallback. Dynamic routing can also choose one specialized model based on region/product rather than sequentially score with both.

## 16. Interpretability and counterfactual explanations [Taught p.28]

Global explanation describes overall model behavior; local explains one decision. SHAP attributes output relative to baseline, not causal effect (Session 12/15). Counterfactual explanation asks what feasible change to input would alter model result. Supplement: applicant risk .18; approved threshold .13; model suggests lower debt burden could reduce score to .12. Need validate feasible, lawful and actionable changes, avoid impossible attributes and don't claim guaranteed approval or causal effect. Distinguish explaining model from explaining actual business policy; both need audit.

## 17. Champion–challenger and drift interventions [Taught pp.28–29]

Champion is approved production model; challenger a candidate evaluated offline, shadow or controlled experiment. Shadow scores copies without decision authority; comparing outcomes generated under champion policy is not causal evidence for challenger. Model replacement needs gates, uncertainty, value and rollback.

```mermaid
flowchart TD
 A["Live inputs"] --> C["Champion controls decisions"]
 A -. "offline / shadow copy" .-> B["Challenger scores"]
 C --> L["Versioned prediction and outcome ledger"]
 B --> L
 L --> E["Mature labels, paired comparison, business utility"]
 E --> G{"Replacement criteria satisfied?"}
 G -->|"No"| C
 G -->|"Yes"| R["Controlled rollout and rollback plan"]
```

Monitor P(X), P(Y|X), prediction distributions, delayed outcome metrics, calibration, subgroup and business measures. PSI/KS described Session 13. Additional distances named: KL divergence, Jensen–Shannon, Wasserstein (PPT). Supplement formulas: KL(P||Q)=sum p ln(p/q), asymmetric and may be infinite for q=0,p>0; JS=(KL(P||M)+KL(Q||M))/2 with M=(P+Q)/2, symmetric and bounded by ln2 using natural logs. For P=(.5,.5), Q=(.8,.2), KL(P||Q)=.2231; JS≈.0507. Wasserstein measures transport distance: point mass at 1 vs at 4 has one-dimensional W1=3 units. Choose metric appropriate to data, sample size, risk; no universal drift threshold.

Action decision: data error → repair source; calibration issue with stable ranking → recalibrate; capacity/cost change → adjust threshold on validation; missing predictive information → feature redesign; concept change → consider retraining; severe failure → rollback/fallback; new model → controlled replacement. Do not automatically retrain upon statistical drift.

## 18. Model portfolios and operating environments [Taught pp.29–30]

Multinational bank India, Singapore, UK, UAE: customer patterns, income units, products and requirements differ. One global model offers shared maintenance/governance but may underperform segments. Segment-specific models adapt locally but need enough data, maintenance and governance. Hierarchical/shared models capture common patterns plus local components. Dynamic routing chooses appropriate model per context. The professor's informal count of 50 credit models is anecdotal, not a universal requirement.

```mermaid
flowchart TD
 A["Loan application"] --> R["Validate region / product / schema"]
 R --> G["Shared representation or global model"]
 G --> I["Local component: segment A"]
 G --> J["Local component: segment B"]
 G --> K["Fallback for unsupported segment"]
 I --> P["Approved policy"]
 J --> P
 K --> H["Review"]
```

Select portfolio using incremental benefit, data sufficiency, fairness, governance and operational complexity. Currency conversion alone cannot fix population differences. Central cloud fits scalable heavy compute if network/data constraints permit; edge suits local low-latency/offline/resource-limited inference; hybrid uses local first stage plus central diagnostics. Session 15 explains deployment mechanisms; design model and serving jointly.

## 19. Original banking case — complete examination answer [PPT case, transcript pp.31–34]

### Question
Bank replaces loan-default model. Requirements: reliable risk during changing economic conditions, acceptable latency, suitable probabilities, explainability and sustainable cost.

| Criterion | A | B | C |
|---|---:|---:|---:|
| Normal AUC | .92 | .90 | .91 |
| Stress AUC | .74 | .87 | .84 |
| Calibration error ↓ | .065 | .025 | .035 |
| P95 latency ms ↓ | 220 | 100 | 140 |
| Cost ₹ lakh/month ↓ | 8 | 5 | 6 |
| Interpretability | Moderate | High | Low |

### Step-by-step solution
1. Define objectives: maximize normal/stress AUC and interpretability; minimize calibration error, latency and cost. Stress reliability is stated first; no numeric limits provided. Do not invent mandatory cutoffs as given.
2. Pareto: A wins normal AUC against B,C, but loses stress, calibration, latency and cost. B wins every criterion versus C except normal AUC. C wins several versus A but loses normal AUC and interpretability. All three are non-dominated if all criteria included and ordinal interpretability accepted.
3. Hard versus soft: require audited model, acceptable measured peak latency, budget and subgroup risk. Ask decision owner to quantify. Illustrative assumption P95≤150 ms and budget ≤₹6L excludes A; B,C pass these two, remaining gates pending. If latency strictly below 100 ms, even B fails.
4. Stress: normal→stress loss A .18, B .03, C .07. B best stress .87, and gives up only .02 normal AUC vs A, .01 vs C.
5. Calibration: B error .025 lower than C .035 and A .065; verify error definition and reliability plots, subgroup/time stability. Do not interpret error directly as cost.
6. Operations: B costs ₹3L/month less than A and ₹1L less than C; latency 120 ms lower than A and 40 lower than C. High interpretability aligns governance.
7. Economics: cannot compute prevented defaults from AUC. Need calibrated scores, confusion/cost at selected operating points, expected utility and review capacity. Paired CI and stress validation required.
8. Recommendation: **B conditional champion** if hard gates and independent validation pass. Retain A as challenger if recalibration/serving improvements can meet constraints; compare C if specialized use justified. If B peak latency worsens, re-evaluate. Document version, monitoring, rollback and replacement conditions.

This matches PPT's conditional preference for B; the professor emphasizes analytical method, not answer letter.

## 20. Original executive fraud committee case — full numerical solution [PPT; transcript pp.34–35]

### Given
| Criterion | A | B | C |
|---|---:|---:|---:|
| Recall | 96% | 93% | 94% |
| Precision | 45% | 70% | 65% |
| P99 ms | 250 | 80 | 110 |
| Cost per million | ₹40,000 | ₹18,000 | ₹25,000 |
| Interpretability | Low | High | Moderate |
| Stress stability | Moderate | High | High |

Requirements: P99 below 120 ms, monthly inference expenditure within budget, manageable false alerts, internal risk/audit compliance.

**Ask:** select champion/challenger, justify business and technical trade-offs, monitoring and replacement.

Step 1: A fails hard latency gate (250>120), regardless of recall. B,C pass latency, verify other gates (budget/capacity values missing).
Step 2: B vs C — C has higher recall; B better precision, latency, cost, interpretability, equal stress category. Neither dominates. A not necessarily globally dominated but infeasible.
Step 3: interpret precision/recall using common actual fraud count. Supplement assume 10,000 actual fraud in one million predictions and metrics exact approximations.
| Quantity | A | B | C |
|---|---:|---:|---:|
| TP=recall×10,000 | 9600 | 9300 | 9400 |
| FN=10,000−TP | 400 | 700 | 600 |
| Alerts≈TP/precision | 21,333 | 13,286 | 14,462 |
| FP≈alerts−TP | 11,733 | 3,986 | 5,062 |

Counts rounded; slide percentages may themselves rounded. B vs C: C catches 100 more fraud, ~1,076 more false alerts, ~1,176 more reviews and ₹7,000 more inference cost per million. Need value of prevented fraud and investigation costs.
Step 4: suppose FN loss ₹1,000, FP friction ₹50, review ₹20 each [Supplement]. B total=700000+3986×50+13286×20+18000=700000+199300+265720+18000=₹1,183,020. C=600000+253100+289240+25000=₹1,167,340. C cheaper by ₹15,680 under these assumptions, if review capacity permits. If capacity 14,000, B feasible, C not. If FP cost rises to ₹100, C loses economic advantage. This demonstrates why the same table can produce different defensible recommendations.
Step 5: committee concerns: CBO prevented loss and customer friction; CTO P99/throughput; CRO missed fraud and governance; data science calibration/uncertainty; CFO incremental ROI/TCO.
Step 6: B conditional champion if capacity 14,000 and other gates pass; C challenger, assess whether better recall justifies burden at alternate threshold. If capacity and cost assumptions permit C, C can be conditional champion instead. A needs serving remediation before live consideration. Use shadow without side effects, mature labels, paired tests and approved canary.
Step 7: monitor P99, errors, review backlog, matured recall/precision, fraud loss, calibration, stress and subgroup performance; define pause/rollback and challenger promotion gates in advance. Route uncertain cases to review within capacity.

## 21. Seven-dimensional enterprise selection framework [PPT 556–557]

| Dimension | Evidence to provide |
|---|---|
| Predictive effectiveness | Meaningful baseline, relevant metrics and decision operating point |
| Decision economics | Expected loss, business utility, capacity |
| Operational performance | Latency, throughput, availability, resources |
| Model reliability | Temporal, subgroup, stress and OOD evidence |
| Explainability/governance | Audit, lineage, fairness, owner |
| Deployment economics | Incremental TCO, ROI and break-even |
| Lifecycle strategy | Champion/challenger, monitoring, recalibration, retrain, retire, rollback |

Integrate constrained optimization, Pareto, expected loss, uncertainty, stress, portfolios and TCO as appropriate. Professor explicitly says not every advanced test is necessary for every project; prioritize risk and value. No weighted score should override mandatory gate.

## 22. Revision discussion: ROC-AUC versus PR-AUC [Taught 1:42–1:46]

Define positive class first. TP actual positive predicted positive, FN actual positive predicted negative, FP actual negative predicted positive, TN actual negative predicted negative.
TPR=recall=TP/(TP+FN); FPR=FP/(FP+TN); precision=TP/(TP+FP). ROC plots FPR horizontal, TPR vertical. PR plots recall horizontal, precision vertical. Sweep thresholds, do not calculate curve from one confusion matrix. ROC-AUC ranks random positive above random negative (ties half); PR-AUC summarizes precision-recall trade-off, strongly affected by prevalence. AP is recall-increment weighted precision, not always trapezoidal PR-AUC.

Supplement worked data sorted by score:
| Case | Score | Actual |
|---|---:|---:|
| A | .90 | 1 |
| B | .80 | 0 |
| C | .70 | 1 |
| D | .40 | 0 |
| E | .20 | 0 |

| Threshold ≥ | TP | FP | FN | TN | TPR | FPR | Precision |
|---|---:|---:|---:|---:|---:|---:|---:|
| >.90 | 0 | 0 | 2 | 3 | 0 | 0 | undefined |
| .90 | 1 | 0 | 1 | 3 | .5 | 0 | 1 |
| .80 | 1 | 1 | 1 | 2 | .5 | .333 | .5 |
| .70 | 2 | 1 | 0 | 2 | 1 | .333 | .667 |
| .40 | 2 | 2 | 0 | 1 | 1 | .667 | .5 |
| .20 | 2 | 3 | 0 | 0 | 1 | 1 | .4 |

ROC-AUC=5 correctly ordered positive-negative pairs/6=.8333. AP=.5×1+.5×.667=.8333. PR trapezoidal area using standard points (0,1),(.5,1),(.5,.5),(1,.667),(1,.5),(1,.4) = .5 + .5×(.5+.667)/2≈.7917. Same data, different aggregation.

```text
ROC: x=FPR, y=TPR           PR: x=recall, y=precision
1.0 |    +----------+        1.0 |+------+
 .5 |+---+                    .5 |       +-----+
  0 |+                         0 +--------------- 
    +---------------              0     .5      1
    0   .333       1
```

PR baseline roughly prevalence .4; ROC random .5. Rare fraud: 10 positive/9990 negatives, 9 TP and 100 FP → recall .9, FPR ~.01, precision .0826. A low FPR can still mean large alert count.

## 23. Revision: precision versus recall and Session 12 benchmark table [Taught 1:46–2:03]

The class revisits Session 12 slide 26 with different classifiers. Professor identifies CatBoost/LightGBM among high accuracy, LightGBM high recall, Gradient Boosting high precision; also discusses AUC, F1, kappa and MCC. Exact numerical table must be read from original slide image; transcript alone does not supply values. The lecture's important lesson is to choose based on consequences rather than a highlighted maximum.

### 23.1 Positive label changes the meaning of error
Professor switches to positive=creditworthy (can repay) in closing banking example. Earlier loan model used positive=default. Both conventions valid if explicit.

| Situation | Positive=default | Positive=creditworthy |
|---|---|---|
| Bad borrower approved | FN | FP |
| Good borrower rejected | FP | FN |
| Bad borrower flagged | TP | TN |
| Good borrower approved | TN | TP |

With positive=creditworthy, high recall means fewer missed eligible borrowers; with positive=default, high recall means fewer missed defaults. The economic consequence remains the same despite changing label names. Do not switch definitions halfway through exam solution.

### 23.2 Healthcare clarification
Professor emphasizes false positives in a scenario where an incorrect cancer prediction leads directly to treatment, and students point out danger of missed cancer. Both risks are serious. There is no universal rule that healthcare needs precision and banking needs recall. Screening generally prioritizes high sensitivity/recall subject to acceptable false positives; confirmatory diagnosis or treatment decision may need high specificity/precision and independent confirmation. Do not start treatment solely from an unverified model output. Missed diagnoses can cause serious harm and liability; the classroom claim that nobody would pursue a missed diagnosis is not a valid general statement.

**Supplement example:** 1,000 screened, 100 actually have disease. A detects 95, flags 180 healthy: recall 95%, precision 95/275=34.5%. B detects 75, flags 20 healthy: recall 75%, precision 75/95=78.9%. A misses 5, B misses 25. For screening followed by qualified confirmatory testing A may be preferable if capacity sufficient. For high-risk downstream intervention, require confirmatory evidence and strict false-positive control. High precision is not equivalent to low FPR across differing populations: denominators differ. Reducing FN at fixed actual positives increases recall; reducing FP at fixed TP increases precision. Transcript ending reverses wording; equations settle it.

### 23.3 Other table metrics [Supplement]
F1 harmonic mean of precision/recall. Cohen's kappa=(observed agreement−chance agreement)/(1−chance agreement), chance based on observed/predicted marginals. MCC=(TP×TN−FP×FN)/sqrt((TP+FP)(TP+FN)(TN+FP)(TN+FN)). Example TP=15,FP=10,FN=5,TN=70: accuracy .85; expected chance=.2×.25+.8×.75=.65; kappa=.20/.35=.5714; MCC=(1050−50)/sqrt(25×20×80×75)=.57735. Both provide complementary information; undefined denominators require policy. Compare actual deployment constraints and metric uncertainty.

## 24. Supplementary Python: interpret outputs, not memorize code

```python
models = {
    'A': (.92,300,8), 'B': (.90,100,4),
    'C': (.88,180,6), 'D': (.91,250,9)
}
def dominates(x,y):
    # AUC higher, latency and cost lower
    a,l,c = x
    b,m,d = y
    return (a>=b and l<=m and c<=d and
            (a>b or l<m or c<d))
frontier = [name for name,x in models.items()
            if not any(dominates(y,x) for other,y in models.items()
                       if other != name)]
print(frontier)
feasible = [name for name,(a,l,c) in models.items()
            if l<=200 and c<=7]
print(feasible)
```

Analytical expected output ['A','B','D'], feasible ['B','C']; B dominates C. Function checks all weak inequalities AND at least one strict. any identifies at least one dominating competitor. No need to execute for exam; trace pair B,C yourself.

```python
for arrival in [50,80,90,95,99]:
    mu=100
    rho=arrival/mu
    w_ms=1000/(mu-arrival)
    print(arrival,rho,w_ms)
for prevented in [4,6,10]:
    print(prevented, prevented*75000-450000)
```

Expected W 20,50,100,200,1000 ms. Expected net −150000,0,300000 rupees. Illustrative code not classroom notebook, not runtime tested here.

## 25. Exam answer template and revision questions

Write: context and positive class → objectives and directions → hard gates with evidence → pairwise dominance → cost/threshold calculations → calibration/uncertainty/stress/fairness → justified conditional recommendation → monitoring/challenger/replacement. If required inputs absent, state assumptions explicitly and show sensitivity rather than manufacture facts.

Q1: A wins 2 of 3 metrics against D. Is it Pareto dominant? No, all objectives must be no worse, one strictly better.

Q2: AUC gain .006, paired CI crosses zero. Promote? Not on that evidence alone; practical benefit, gates and more evidence.

Q3: 80% coverage among 2000, selective risk 3%. Automated 1600, review 400, automated errors 48; total error unknown.

Q4: p=.08, costs ₹2L and ₹30k. Approve expected ₹16k vs reject ₹27.6k. Review needs residual loss.

Q5: λ=95, μ=100. ρ=.95, W=.2s, Wq=.19s. Increasing service capacity/headroom may help.

Q6: TCO increment ₹4.5L, ₹75k avoided/default. Break-even six additional defaults/month.

Q7: Model A normal AUC .92, severe .73; B .90/.85. B robust in these scenarios, validate constraints and actual expected utility.

Q8: Equal selection rate implies equal opportunity? No, selection rate denominator all cases, TPR actual positives.

Q9: AUC same, model B probabilities too extreme. Compare reliability/Brier/log loss and calibrate separately; do not infer confidence from extremity.

Q10: Cascade stage 1 misses difficult fraud. Why second stage cannot fix? It sees only routed inputs; evaluate routing recall and whole-system errors.

Q11: High recall model fails latency gate. Exclude from feasible deployment, optimize and retest; cannot average away failure.

Q12: Cancer screening versus treatment decision. Define stage and FP/FN consequences; screening often needs high recall, confirmatory action strict false positives and evidence.

Q13: Global model underperforms tiny region. Consider shared model with local adaptation, data sufficiency, fairness and cost versus segment model.

Q14: PSI alert with stable performance. Investigate; threshold adjustment, calibration, data fix or retraining depending evidence, not automatic replacement.

## 26. Coverage audit

| Source | Covered |
|---|---|
| Transcript pp.1–7 | Exam rules, sequence; opening |
| PPT 526–535 / transcript pp.7–17 | Multi-objective, Pareto, constraints, expected loss, selective prediction; sections 0–5 |
| PPT 536–541 / transcript pp.17–25 | Calibration, uncertainty, validation, stress, fairness, stability; sections 6–10 |
| PPT 542 onward / transcript pp.25–30 | Tail latency, queue, TCO, compression, cascade, explanation, challenger, drift, portfolios, environment; sections 11–18 |
| PPT closing cases / transcript pp.31–40 | Banking and executive committee cases, seven dimensions and exam approach; sections 19–21 |
| Transcript pp.41–54 | ROC/PR and precision/recall discussion, positive label reversal; sections 22–23 |
| Transcript pp.54–57 | Printing guidance and next lecture; opening |

Original slide Pareto inconsistency and healthcare/label ambiguity explicitly corrected, not silently rewritten. Additional formulas and code marked supplementary. No new Session 14 Python attachment required. Remaining item: exact visual table on Session 12 slide 26 to reconcile classifier-specific figures, and Session 16 transcript. Browser Mermaid rendering not individually tested.
