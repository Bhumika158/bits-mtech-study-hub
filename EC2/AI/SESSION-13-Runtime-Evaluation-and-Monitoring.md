# Session 13 — Runtime Evaluation, Monitoring and Observability

SS ZG662 | Dr. Minati Rath | 31 October 2026 | 1h 47m 21s

[AI master index](README.md) · [Session 12 — Validation and Evaluation](SESSION-12-Validation-and-Evaluation.md)

## Reading guide and sources

Primary sources: October 31 transcript (38 pages), consolidated Intro_AI_Watermarked.pdf physical pages 499–525. Page 526 starts the next slide set. [Taught] means discussed in the recording; [PPT] means slide content; [Supplement] means additional teaching explanation, diagrams, hypothetical numbers or reconstructed code. All Mermaid diagrams and worked numerical examples below are supplementary unless noted. The original classroom notebook is not supplied. Do not interpret reconstructed code or illustrative values as recorded experimental results.

## 0. Start here: why does this lecture exist?

Imagine a fraud model passed every test in Session 12. Its held-out recall was high, its probabilities were calibrated, and its inference latency was acceptable. The team deploys it. Six months later, a payment channel changes its data format, fraudsters change behavior and the volume of requests doubles. The model file may be exactly the same, but the system in which it operates is different.

The central question is no longer simply "Was the model good on the test set?" It is "Can we demonstrate that the live system is still safe, useful and recoverable?"

Consider three different questions:
* Did the software return a successful HTTP response?
* Was the returned prediction correct?
* Did the resulting business action improve outcomes?

They can have different answers. A service returning a wrong prediction in 5 ms may meet its latency objective and still cause harm. A correct fraud alert may be useless if no investigator is available.

```mermaid
flowchart TD
 A["Build-time: offline data and fixed evaluation"] --> B{"Release gates pass?"}
 B -->|"No"| C["Repair and retest"]
 B -->|"Yes"| D["Deploy controlled release"]
 D --> E["Live requests and decisions"]
 E --> F["Monitor service, data, model and outcomes"]
 F --> G{"Evidence of material risk?"}
 G -->|"No"| E
 G -->|"Yes"| H["Triage, mitigate and diagnose"]
 H --> I["Fix and evaluate offline"]
 I --> B
```

## 1. Build-time versus runtime evaluation [Taught; PDF 499–506]

Build-time means activities before release: test fixed, versioned datasets; measure ranking and probability quality; examine critical slices, leakage, robustness, safety and load; compare against meaningful baseline. Runtime means ongoing checks on live traffic, operational conditions and eventual outcomes. The transcript opening reverses the words briefly; the slide and subsequent explanation establish the intended distinction.

| Dimension | Build-time | Runtime |
|---|---|---|
| Data | Historical held-out data | Current incoming data |
| Question | Is candidate ready to release? | Is deployed system still reliable? |
| Model | Fixed candidate and incumbent | Version actually serving requests |
| Quality | Accuracy, recall, calibration, robustness | Rolling quality once labels mature |
| Service | Controlled load tests | Real latency, errors, capacity |
| Governance | Approval and artifact evidence | Incident owners, escalation, audit, rollback |

### 1.1 Release gate: complete question and solution

**Context:** a team has trained a binary classifier and wants to release it. The professor's notebook specifies minimum accuracy .80, maximum Brier score .20 and maximum P95 latency 50 ms (transcript pp.21–23). These are illustrative notebook requirements, not universal production standards.

**Given (supplementary candidate results):**

| Candidate | Accuracy | Brier score | P95 ms |
|---|---:|---:|---:|
| A | .83 | .18 | 42 |
| B | .91 | .15 | 65 |
| C | .79 | .17 | 30 |

**Ask:** which model passes all three hard gates?

A: .83≥.80, .18≤.20, 42≤50 — pass. B: quality passes but latency fails — reject under this contract. C: accuracy fails — reject. A higher weighted average cannot override a hard safety or operational requirement. Even A still needs the full set of applicable risk, governance and reproducibility gates.

```mermaid
flowchart TD
 M["Candidate metrics"] --> A{"Accuracy at least .80?"}
 A -->|"Yes"| B{"Brier at most .20?"}
 B -->|"Yes"| C{"P95 at most 50 ms?"}
 C -->|"Yes"| D["Pass these three gates"]
 A -->|"No"| R["Reject or repair"]
 B -->|"No"| R
 C -->|"No"| R
```

Brier is mean squared probability error (Session 12), lower better; accuracy is fraction of correct decisions, higher better. Distinguish an acceptance target from an incident trigger: a live alert may require sustained violation for several windows, while a serious safety violation warrants immediate action. Agree criteria before seeing results, not after.

Full release evidence (PDF 506): representative versioned labels, baseline comparison, subgroup/high-severity and adversarial tests, latency/throughput/resource/dependency tests, rollback plan, model card, limitations and accountable approval owner.

## 2. Production architecture: where monitoring belongs [Taught; PDF 502,507]

The professor discusses data, model, service and governance concerns. Each has different failure modes.

```mermaid
flowchart TD
 SRC["Sources: transactions, sensors, documents"] --> ING["Ingestion and data validation"]
 ING --> FS["Feature store and data versions"]
 FS --> TR["Training and evaluation"]
 TR --> REG["Model registry with metadata"]
 REG --> SERV["Serving API or batch / edge process"]
 FS --> SERV
 SERV --> POLICY["Business policy and actions"]
 POLICY --> OUT["Observed business outcomes"]
 SERV --> OBS["Logs, metrics, traces"]
 ING --> OBS
 OUT --> OBS
 OBS --> GOV["Governance, incident response and feedback"]
 GOV --> TR
```

Data layer: check schema, missing values, freshness, feature definitions and point-in-time correctness. Model layer: training infrastructure, registry, reproducibility and deployment. Service layer: API, caching, availability, latency and dependencies. Governance spans layers: explainability, compliance, ownership, audit and access control. Professor explicitly states explainability is not developed in this notebook; see Session 12 for SHAP and diagnostic evidence.

### 2.1 Four inference modes

Inference means using learned parameters to produce a prediction, not training those parameters.

| Mode | What actually happens | Example | Main monitoring concern |
|---|---|---|---|
| Batch | Collect records; score them on a schedule | Nightly loan-default prioritization | Completion deadline, backlog, data freshness |
| Online / real-time | Request arrives and waits for response | Card fraud scoring API | P95/P99, timeout, availability |
| Streaming | Process continuously arriving events | Sensor anomaly stream | Consumer lag, event-time ordering, throughput |
| Edge | Model runs near data source on device | Local camera defect detection | Memory, battery, thermal limits, connectivity, version |

The class emphasizes batch, online and edge; streaming is explicitly in PDF 507. Edge is a placement choice, not a timing guarantee: an edge device may score individual events online, process a local batch, or stream events, with or without network connectivity. A centrally served model may also support mobile users; a mobile app does not imply the model runs on the phone.

```mermaid
flowchart TD
 A["Incoming observations"] --> B["Scheduled collection"]
 A --> C["Interactive request"]
 A --> D["Continuous events"]
 A --> E["Local device"]
 B --> F["Batch scoring job"]
 C --> G["Online serving API"]
 D --> H["Streaming inference"]
 E --> I["On-device inference"]
 F --> J["Results by deadline"]
 G --> K["Immediate response"]
 H --> L["Event-level results"]
 I --> M["Local action / selective upload"]
```

**Worked scenario:** a bank scores 500,000 customers overnight. At sustained 100 scores/s, ideal computation time = 500,000/100=5,000 seconds (83.3 minutes), excluding setup and I/O. If the batch deadline is 2 hours it may fit; if the task is approving a card payment within 100 ms, batch architecture is inappropriate even if throughput is excellent.

Class discussion: logging out on one device may not immediately propagate to another if synchronization is batched. This illustrates freshness versus response latency; actual security-sensitive session revocation should follow its own strict security requirements, not assume delayed logout is acceptable.

## 3. What to monitor: five categories [Taught; PDF 508]

| Category | Meaning | Example signals |
|---|---|---|
| Service health | Can users access the system reliably? | Request rate, errors, availability, P50/P95/P99, timeout, CPU/memory, queue depth, tokens and cost |
| Input data | Is the live input valid and comparable? | Missingness, schema, range violations, category cardinality/frequency, freshness |
| Model behavior | What is it predicting now? | Mean score, quantiles, histogram, positive rate, confidence, abstentions, malformed outputs |
| Outcome quality | Are predictions actually useful/correct? | Delayed-label recall, precision, Brier, residual error, escalations |
| Business impact | Does the decision produce intended value? | Fraud loss, approval rate, conversion, revenue, review workload, defect escapes, time saved |

**Output versus outcome:** score .92 is output; flag transaction is a decision; confirmed fraud and prevented loss are outcomes. Model-specific confidence needs interpretation and calibration. An LLM's confident wording is not calibrated probability.

**Question:** A system has HTTP success 99.9%, mean risk score increased .2→.5, fraud recall is not yet available because labels mature after 30 days. Can we declare model failure? No. Service health is acceptable, score change is a leading warning, actual quality is unknown until labels or qualified reviews provide evidence. Investigate traffic mix, schema, feature freshness and versions immediately.

### 3.1 Leading and lagging indicators

Leading = observable before confirmed outcome, such as missing values, drift, prediction rates, queue depth or latency. Lagging = outcome-based evidence arriving later, such as matured defaults, chargebacks or defect escapes. A recharge not made on due date does not necessarily mean default if grace period exists. Define label policy and time window.

```mermaid
flowchart LR
 A["Live request"] --> B["Score and decision"]
 B --> C["Immediate signals: latency, score, errors"]
 B --> D["Wait for outcome window"]
 D --> E["Confirmed outcome label"]
 E --> F["Recall, calibration, business impact"]
 C --> G["Early investigation"]
 F --> G
```

## 4. Monitoring versus observability [Taught; PDF 509–510]

Monitoring asks whether measured signals violate defined limits. Observability asks whether available evidence lets engineers explain unexpected behavior. A dashboard that shows P95 latency rising is monitoring; a trace showing the added delay is in feature retrieval is diagnostic observability.

* Metrics: aggregate numerical observations over windows (e.g. 120 errors / 10,000 requests = 1.2% error rate).
* Logs: individual event records (request ID, stage, error type, version, time).
* Traces: linked spans following one request across gateway, features, inference, tools and downstream services.
* AI-specific evidence: model, feature, prompt and index versions, retrieval citations, safety events, predicted probability, decision, eventual ground truth.

### 4.1 Worked trace

A fraud request takes 150 ms end-to-end. Sequential non-overlapping spans: gateway 10, feature lookup 90, inference 20, policy 30. Sum=150 ms. Feature lookup accounts for 60%, inference 13.3%. Optimizing model inference by half saves only 10 ms; investigating feature lookup may be more valuable. With concurrent spans, use critical path rather than adding overlapping durations.

```mermaid
flowchart LR
 A["Gateway: 10 ms"] --> B["Feature retrieval: 90 ms"]
 B --> C["Model: 20 ms"]
 C --> D["Policy: 30 ms"]
 D --> E["Response: 150 ms"]
```

### 4.2 Observability record: complete illustrative schema

| Field | Example | Purpose |
|---|---|---|
| request_id | r-101 | Correlate request, spans, outcome |
| timestamp | UTC prediction time | Cohort and incident ordering |
| model_version | fraud-v3 | Identify serving artifact |
| feature_schema_version | v2 | Verify semantics |
| prompt/index version | policy-v7/index-v12 | Relevant for GenAI/RAG |
| schema_valid, freshness | true, 3s | Data quality |
| latency_ms, retries | 150, 0 | Operational performance |
| score, decision | .92, review | Prediction vs policy |
| policy_flags | manual-review | Safety/escalation |
| token usage, tool failures | task-specific | Cost and dependency evidence |
| eventual label | pending | Outcome join later |
| human review | reason code, reviewer role | Auditable feedback |

Privacy by design: collect necessary metadata, redact sensitive fields, restrict access, define retention and secure correlation identifiers. Do not indiscriminately log full customer records or prompts. Record model and decision versions even when result is cached.

## 5. Latency, throughput, SLI, SLO and SLA [Taught pp.21–28]

Why not average latency? A small number of slow requests can be important even when most are fast.

**Prerequisites [Supplement]:** SLI (service level indicator) is measured performance; SLO (service level objective) is target; SLA (service level agreement) is an agreement with commitments, sometimes consequences. P95 is a percentile, not percentage of requests that succeeded.

### 5.1 Percentile worked calculation

**Given:** 100 sorted request latencies: first 90 are 10 ms, next 5 are 40 ms, next 4 are 100 ms, last is 500 ms.
**Ask:** calculate mean, P50, P95, P99, and whether P95≤50 ms.

Use nearest-rank convention: rank ceil(p×N). P50 is 50th value=10 ms; P95 95th=40 ms; P99 99th=100 ms. Mean=(90×10+5×40+4×100+500)/100=20 ms. P95 passes but P99=100 ms and maximum 500 ms reveal tail delays. Different percentile interpolation conventions can yield different values; document implementation.

| Rank | 1–90 | 91–95 | 96–99 | 100 |
|---|---:|---:|---:|---:|
| Latency ms | 10 | 40 | 100 | 500 |

```text
Sorted latency distribution
10 ms   [90 requests]   <-- P50
40 ms   [ 5 requests]   <-- P95
100 ms  [ 4 requests]   <-- P99
500 ms  [ 1 request ]   <-- max
```

Transcript mentions a 5 ms average and 500 ms P95 together. The qualitative lesson is valid, but those specific numbers are inconsistent for ordinary nonnegative latency with about 5% at/above 500 ms (mean would be about 25 ms or higher). Use the consistent example above instead.

### 5.2 Throughput and load

Throughput = completed requests / elapsed time. 12,000 completions in 60 seconds = 200 requests/s. Offered load can differ from completed throughput. If 250/s arrive and only 200/s complete, backlog increases about 50/s or 3,000/minute, absent rejection or scaling. Concurrency = in-flight requests; queue latency = waiting before service; cold start = initial loading/initialization time. Benchmark warm and cold, various payloads and concurrency, errors/timeouts and resource saturation. Measure end-to-end latency as well as model-only latency. Do not infer production throughput solely from sequential microbenchmark.

## 6. Drift from first principles [Taught; PDF 511–513]

A distribution describes how often possible values occur. X represents inputs/features and Y the actual target. P(X) is distribution of inputs, P(Y) class prevalence, P(Y|X) relationship between input and target.

### 6.1 Data / covariate drift: P(X) changes

Suppose historical salary groups below and above ₹40,000 were 80% and 20%, now 40% and 60%. Input distribution changed. If the probability of default within each salary band remains the same, the conditional relationship is unchanged. Model may remain useful, but aggregate default rate could change. Do not conclude failure just from feature drift.

### 6.2 Label / prior shift: P(Y) changes

Suppose confirmed fraud prevalence changes from 1% to 3%. This is a change in target marginal distribution; labels must mature to measure it. Strict statistical label shift also assumes P(X|Y) stable, which must not be assumed merely from changing class balance. Prevalence affects precision even when TPR/FPR stay fixed.

Worked example: 10,000 transactions, TPR=.8, FPR=.02.
At 1% prevalence: TP=80, FP=198, precision=80/278≈28.8%.
At 3%: TP=240, FP=194, precision=240/434≈55.3%.
Higher precision does not necessarily mean a better ranking model; population changed.

### 6.3 Concept drift: P(Y|X) changes

Same salary band and features, old default rate .05, new .20. The relationship learned by the model no longer matches the outcome process. Fraudsters may adapt to old rules. Stable feature histograms do not rule this out. Confirm using matured outcomes, calibrated error measures and relevant slices.

```mermaid
flowchart TD
 A["Reference and live system"] --> B{"Input P(X) changed?"}
 A --> C{"Label prevalence P(Y) changed?"}
 A --> D{"Outcome relationship P(Y given X) changed?"}
 B --> E["Data drift"]
 C --> F["Prior / prevalence change"]
 D --> G["Concept drift"]
 E --> H["Investigate business and quality impact"]
 F --> H
 G --> H
```

These changes can coexist. Prediction drift is a change in model scores or decisions, and may be caused by input, model version, threshold or policy changes; it does not by itself identify concept drift. A distribution alert is evidence of change, not automatic instruction to retrain.

### 6.4 Joint drift: why per-feature monitoring can miss rare cases

**Given:** reference pairs (X1,X2)=(0,0),(1,1), equally frequent. Current pairs=(0,1),(1,0), equally frequent. Both individual features still have 50% zeros and 50% ones. Marginal drift measures return zero, but relationship between features changed completely. Monitor meaningful joint features, slices, multivariate signals and outcomes. This directly expands the professor's point about unusual combinations rather than individual ranges (p.29).

## 7. Drift detection techniques [Taught/PPT 512–514]

Reference distribution is a selected historical baseline (training data or recent accepted stable production period); current distribution is a defined live window. Choose a representative window and record bin boundaries, season, sample size and data/model versions. Comparing festival traffic to an arbitrary quiet month may yield predictable shifts, not incidents.

### 7.1 Visual and descriptive statistics

Compare histograms, mean, standard deviation, quantiles, min/max, missingness and categorical counts. Example: feature max in training 3.99, input 4.10. It exceeds reference range, but that alone does not prove invalidity. Distinguish hard domain constraints (impossible values) from empirical ranges (unusual but possible). Reject malformed/impossible values; route legitimate out-of-range cases to review/fallback where appropriate. Do not silently clip or expand limits to suppress alerts. Validate any new range on outcomes and record approval.

### 7.2 KS test (Kolmogorov–Smirnov) [Supplement]

A cumulative distribution function (CDF) tells the fraction of observations ≤x. Two-sample KS statistic D = max absolute difference between empirical CDFs. Given reference [1,2,3,4] and current [3,4,5,6]:

| x | Reference CDF | Current CDF | Absolute difference |
|---|---:|---:|---:|
| 1 | .25 | 0 | .25 |
| 2 | .50 | 0 | .50 |
| 3 | .75 | .25 | .50 |
| 4 | 1 | .50 | .50 |
| 5 | 1 | .75 | .25 |
| 6 | 1 | 1 | 0 |

D=.50. To decide statistical significance use sample sizes and appropriate null distribution/test. Small p-value is evidence against equal distributions under assumptions; it is not a probability that drift occurred, and larger p-value does not prove equality. Large sample sizes may detect negligible changes. Use effect size, multiple-testing controls, sustained windows and business context. The professor's spoken p-value ranges are ambiguous and are not reliable universal thresholds.

### 7.3 Chi-square categorical distribution test [Supplement]

Reference category frequencies 60% A, 40% B. Current sample n=100 contains 45 A,55 B. If reference probabilities treated as fixed, expected counts 60,40. Statistic sum((O−E)^2/E)=225/60+225/40=9.375 with one degree of freedom under standard goodness-of-fit assumptions. If reference itself estimated from finite sample, use two-sample contingency-table homogeneity test instead. Rare categories may need pooling or appropriate alternative. A statistically significant category mix shift does not automatically imply model degradation.

### 7.4 Population Stability Index (PSI): full derivation [Supplement]

**Context:** fraud team wants a practical size measure for how current input distribution differs from reference. Use the same bins for both periods.

Define E_i = reference proportion in bin i, A_i = actual/current proportion. PSI = sum((A_i−E_i) × ln(A_i/E_i)). Natural log. Both proportions sum to one. A bin contribution is nonnegative because difference and log ratio have same sign. Identical proportions give zero.

**Question:** Reference 1000 records in low/medium/high bins = 500/300/200. Current 1000 = 300/400/300. Calculate PSI.

| Bin | E | A | A−E | ln(A/E) | Contribution |
|---|---:|---:|---:|---:|---:|
| Low | .50 | .30 | −.20 | −.510826 | .102165 |
| Medium | .30 | .40 | .10 | .287682 | .028768 |
| High | .20 | .30 | .10 | .405465 | .040547 |
| Total | 1 | 1 | 0 | | .171480 |

Interpretation: low bin shrank 20 percentage points and accounts for largest contribution. PSI .17148 is a distribution-distance measure, not 17.148% accuracy loss. Informal .1/.25 bands are often used as heuristics, not universal policy; select alert threshold using historical noise, binning, risk and evidence. Zero proportions cause undefined logs, so document smoothing (add small pseudocount then renormalize) and binning. Changing bins between periods invalidates direct comparison.

```mermaid
flowchart TD
 R["Reference counts: 500,300,200"] --> E["Reference fractions: .5,.3,.2"]
 C["Current counts: 300,400,300"] --> A["Current fractions: .3,.4,.3"]
 E --> D["Same fixed bins"]
 A --> D
 D --> P["Per-bin difference times log ratio"]
 P --> S["Sum: PSI .17148"]
 S --> T["Compare with approved alert threshold"]
 T --> U["Investigate outcome impact"]
```

**Transcript clarification:** p.9 describes PSI .12/.28/.41 alongside accuracy decay. PSI is not an accuracy change. An accuracy decrease .90→.78 is .12 absolute (12 percentage points), while PSI .12 is an unrelated distribution statistic unless independently linked through evidence.

### 7.5 From alert to action [PDF 514]

```mermaid
flowchart TD
 A["Detect: threshold or invariant violation"] --> B["Triage: pipeline, traffic, versions, incident"]
 B --> C["Confirm: mature labels and reviewer samples"]
 C --> D["Mitigate: rollback, fallback, limit scope, review"]
 D --> E["Correct root cause"]
 E --> F["Verify offline and controlled rollout"]
 F --> G["Monitor regression and close incident"]
```

When serious harm is plausible, mitigate immediately rather than wait for complete labels. Alert needs owner, severity, response time, runbook, evidence and resolution record. Retraining is one possible correction; bad data, stale index, broken schema, policy or infrastructure may require entirely different fixes.

## 8. Delayed labels and prediction ledger [Taught; PDF 515]

Model inference occurs before the event to be predicted. If fraud chargebacks arrive weeks later, calculating live accuracy every hour by treating all pending outcomes as negatives is invalid.

### 8.1 Outcome join — complete calculation

Prediction ledger:
| Request | Prediction date | Version | Score | Decision |
|---|---|---|---:|---|
| r1 | Oct 1 | v1 | .9 | positive |
| r2 | Oct 1 | v1 | .7 | positive |
| r3 | Oct 1 | v1 | .2 | negative |
| r4 | Oct 1 | v1 | .1 | negative |
| r5 | Oct 25 | v2 | .8 | positive |

Outcome table on Nov 1, assuming first four labels mature:
| Request | Confirmed target |
|---|---:|
| r1 | 1 |
| r2 | 0 |
| r3 | 1 |
| r4 | 0 |
| r5 | pending |

Join on immutable prediction/event identifier and applicable horizon, not just customer ID (customers recur). Keep original score, threshold, model/policy versions. Among four matured rows: TP=1, FP=1, FN=1, TN=1; accuracy=.5, precision=.5, recall=.5. Label coverage for all five logged requests =4/5=80%, but recent v2 cohort is immature and cannot be compared fairly. Brier on matured cases=(.01+.49+.64+.01)/4=.2875. Track cohort, label maturity, missing/late labels and selection bias; rejected/blocked cases may never produce comparable observed outcomes (Session 9).

```mermaid
flowchart LR
 A["Prediction ledger: request, version, score, decision"] --> J["Outcome join by ID and horizon"]
 B["Ground truth table: event and maturity"] --> J
 J --> C["Mature cohort: evaluate"]
 J --> D["Pending or missing: track coverage"]
 C --> E["Recall, precision, AUC, Brier, business metrics"]
```

The lecture mentions a simulation of 2400 observations, AUC about .93, Brier about .07 and positive rate around .18; exact result table, metric definitions and decimals require notebook. Do not treat approximate spoken values as reproducible benchmark.

## 9. Production inference contract and serving [Taught pp.20–28]

A trained estimator is not a production service. The service must load the correct artifact, validate input, run transformations in correct order, return versioned results, manage errors and expose health/readiness. Keep domain decision policy separate from feature engineering/inference so each is versionable and testable.

| Artifact metadata | Why required |
|---|---|
| Model version and checksum | Identify exact deployed weights |
| Training data/code versions and timestamp | Reproduce build |
| Dependency environment | Compatible execution |
| Feature schema, names, order, units, expected ranges | Avoid semantic mismatches |
| Threshold and policy version | Explain decisions |
| Owner, known limitations | Accountability |
| Previous approved rollback version | Recover quickly |

**Feature-order clarification:** order absolutely matters for positional feature vectors in regression/classification too. Named-column pipelines can validate/reorder explicitly; never assume changing order is safe. Logistic regression does not assume input features normally distributed; a scaler may use mean/std fitted on training data, and changed distributions merit evaluation, not automatic invalidation.

### 9.1 Request flow
```mermaid
flowchart TD
 A["POST /predict"] --> B["Validate schema, type, units and freshness"]
 B -->|"Malformed"| R["Reject with clear error"]
 B -->|"Valid"| C{"Within approved scope?"}
 C -->|"No"| F["Fallback or qualified review"]
 C -->|"Yes"| D["Versioned preprocessing pipeline"]
 D --> E["Model probability"]
 E --> G["Return request ID, model version and latency"]
 G --> H["Separate business decision policy"]
 H --> L["Log prediction and action"]
```

FastAPI is an example Python web framework, not the only way to serve models. REST is an architectural style; FastAPI can expose REST-style HTTP endpoints. GET normally retrieves information (e.g. health), POST sends a prediction payload. Uvicorn is an ASGI server running the application. Readiness checks dependencies/model loading, liveness checks process health. In production add authentication, authorization, limits, TLS, error handling, secure logging, timeouts and version compatibility. The notebook discusses these implementation boundaries, not a complete production-ready service.

### 9.2 Minimal reconstructed Python teaching example [Supplement]

The following code can be studied as an independent simulation. Original notebook not attached. Fit preprocessing with training data, keep it with the estimator. No runtime execution or performance claims for this reconstruction.

```python
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss
from time import perf_counter

X, y = make_classification(n_samples=12000, n_features=10,
                           n_informative=5, random_state=42)
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=.25, stratify=y, random_state=42)
model = make_pipeline(SimpleImputer(strategy='median'),
                      StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(Xtr,ytr)
p = model.predict_proba(Xte)[:,1]
lat = []
for row in Xte[:200]:
    start = perf_counter()
    model.predict_proba(row.reshape(1,-1))
    lat.append((perf_counter()-start)*1000)
metrics = dict(accuracy=accuracy_score(yte,p>=.5),
               brier=brier_score_loss(yte,p),
               p95_ms=float(np.percentile(lat,95)))
checks = dict(accuracy=metrics['accuracy']>=.8,
              brier=metrics['brier']<=.2,
              latency=metrics['p95_ms']<=50)
print(metrics,checks,all(checks.values()))
```

Walkthrough: make_classification creates ten synthetic input columns and binary labels; split holds out 25%; pipeline learns imputer median, training mean/standard deviation and classifier coefficients; predict_proba returns two columns (class 0/1); [:,1] extracts positive-class probability. Reshape converts a single row to one sample with ten features. Timer measures local sequential model-call latency only, not API or load SLO. NumPy percentile uses its interpolation convention; no equivalence to nearest-rank example assumed. all requires every Boolean true. Report actual measured results only after executing.

Minimal API boundary (requires FastAPI, Uvicorn; illustrative, not production-ready):
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime, timezone

app = FastAPI()
class PredictionRequest(BaseModel):
    features: list[float]

@app.get('/health')
def health():
    return {'status':'ok','model_version':'demo-v1'}

@app.post('/predict')
def predict(req: PredictionRequest):
    x = np.asarray(req.features,dtype=float)
    if x.shape != (10,) or not np.isfinite(x).all():
        raise HTTPException(422,'Expected ten finite features')
    start=perf_counter()
    probability=float(model.predict_proba(x.reshape(1,-1))[0,1])
    return dict(request_id=str(uuid4()),model_version='demo-v1',
                probability=probability,
                latency_ms=(perf_counter()-start)*1000,
                timestamp=datetime.now(timezone.utc).isoformat())
```
A real API must also validate strict types (avoid unwanted coercion), units and feature names, freshness, allowed ranges, authentication and artifact readiness. Business policy consumes score separately. Classroom artifact is not reproduced by this example.

## 10. Knowledge distillation and edge deployment [Off-slide discussion ~45–53 min]

**Problem:** a model that meets accuracy requirements on a powerful server may be too large, slow or energy-intensive for a small IoT device. We want a smaller model that learns useful behavior from a stronger one.

Teacher = higher-capacity model; student = smaller trainable architecture. Knowledge distillation transfers behavior through targets produced by teacher. It is not ordinary ZIP compression or necessarily an exact copy of weights.

```mermaid
flowchart TD
 X["Training examples"] --> T["Teacher model"]
 X --> S["Smaller student model"]
 T --> P["Teacher logits / soft targets"]
 S --> Q["Student probabilities"]
 P --> L["Distillation loss"]
 Q --> L
 Y["Ground-truth labels where available"] --> L
 L --> U["Update student parameters"]
 U --> S
 S --> E["Validate quality, latency, memory and safety"]
 E --> D["Deploy student to edge"]
```

### 10.1 Why soft targets help [Supplement]

Suppose actual label is cat. Hard one-hot label [1,0,0] for cat,dog,car tells only correct class. Teacher probability [.75,.23,.02] also conveys that dog is more similar than car according to teacher. Student can learn these relative preferences, but teacher errors may also transfer.

Temperature T rescales logits before softmax: p_i=exp(z_i/T)/sum exp(z_j/T). With logits [2,1,0], T=1 yields [.6652,.2447,.0900]; T=2 yields [.5065,.3072,.1863]. Higher temperature softens probabilities. One common supervised distillation objective combines ground-truth cross-entropy with T²-scaled KL divergence between teacher and student soft distributions. This mathematical extension was not derived in class.

Example [Supplement]: teacher 100M FP32 parameters ≈400 MB raw weights, student 5M≈20 MB, 20× smaller raw weight storage; actual runtime memory includes activations and framework overhead. Validate each device under real load and critical slices; predictive performance is not guaranteed to be preserved.

Variants named in class: offline (fixed pretrained teacher), online (teacher/student learning during training), self-distillation (knowledge transferred within related model/training stages). Teacher can be open-source or organization-specific; student can be task/device-specific. Professor mentions lightweight YOLO and language models as examples; no specific implementation, paper title or benchmark is reliably identified. Distillation differs from quantization (numerical precision reduction), pruning (remove parameters/components) and LoRA (parameter-efficient adaptation; Session 11). Organization policy knowledge may be supplied through approved retrieval rather than requiring training on every policy document.

## 11. Deployment strategies — clarify the student discussion [Taught pp.30–35; supplementary comparison]

The class asks whether canary, A/B and blue-green differ, and the professor explicitly promises to revisit the comparison next week. Shadow is explained separately. The distinctions below supplement the lecture rather than imply she completed the promised comparison.

A model is fully deployed as an executable artifact even if it receives only 5% of traffic. The difference is routing, decision authority and purpose.

### 11.1 Canary: safe gradual rollout
```mermaid
flowchart TD
 U["10,000 production requests"] --> R["Traffic router"]
 R -->|"95%: 9,500"| A["Champion A"]
 R -->|"5%: 500"| B["Candidate B"]
 A --> O["Real decisions for assigned users"]
 B --> O
 O --> M["Monitor guardrails"]
 M -->|"Pass"| G["Gradually increase B"]
 M -->|"Fail"| H["Route traffic back to A"]
```

Goal: limit blast radius during release. Both versions serve their allocated real traffic. 5%→10%→15% is class illustration, not mandatory schedule. Increase only after enough evidence including delayed outcomes and relevant cohorts. Assignment may be random or targeted; targeted canary may not be representative. Rollback should preserve compatible schemas and state. Model is not partially loaded; traffic share is partial.

### 11.2 A/B experiment: measure impact of alternatives
```mermaid
flowchart TD
 U["Eligible experiment users"] --> R["Randomized stable assignment"]
 R -->|"Group A"| A["Control experience"]
 R -->|"Group B"| B["Treatment experience"]
 A --> OA["Observe A outcomes"]
 B --> OB["Observe B outcomes"]
 OA --> H["Compare effect size, CI and guardrails"]
 OB --> H
```

Goal: estimate causal effect on predefined outcome under randomized assignment and valid experiment design. Users usually receive one treatment, not both. A/B does not require 50/50 allocation. Unit may be user/account rather than request to avoid contamination. Set sample size, duration, minimum detectable effect and guardrails in advance.

**Illustration:** A: 500 conversions/10,000=5%; B: 550/10,000=5.5%. Absolute gain .5 percentage points, relative gain 10%. This alone does not prove significance or business value; evaluate uncertainty, cost and adverse outcomes. For delayed outcomes compare mature cohorts. Canary and A/B may use same routing mechanism but have different primary purposes.

### 11.3 Shadow: evaluate candidate without giving it decision authority
```mermaid
flowchart TD
 U["Live request"] --> A["Champion A"]
 U -. "copy of eligible request" .-> B["Shadow candidate B"]
 A --> D["Only A controls production decision"]
 A --> C["Comparison ledger"]
 B --> C
 C --> M["Compare scores, disagreement, latency, errors"]
 D --> O["Observe outcomes where available"]
 O --> C
```

If 1000 requests mirrored, A scores 1000 and B scores 1000, but only A's outputs affect users. Shadow may cost extra compute. Isolate candidate side effects: no duplicate payment, notification, inventory update or external action. Even if both predictions compared, outcomes are those induced by A's policy; cannot directly establish B's causal business effect. Particularly useful for high-cost decisions and teacher/student comparison.

### 11.4 Blue-green: switch between environments
```mermaid
flowchart TD
 U["Users"] --> R["Traffic router"]
 R -->|"Before cutover"| B["Blue: current environment"]
 R -. "After verified switch" .-> G["Green: new environment"]
 G --> V["Readiness and smoke tests"]
 V --> S["Switch traffic to green"]
 S --> H["Keep blue for rollback if compatible"]
```

Goal: isolate release environments and enable controlled cutover/rollback. Both environments can be fully deployed, typically one active at a time. Database/schema/state changes can complicate reversal; plan compatibility. May combine blue-green with weighted canary routing.

| Strategy | Primary purpose | Real user decisions | Same request to both? |
|---|---|---|---|
| Canary | Reduce release risk | Both, by allocation | Normally no |
| A/B | Compare causal outcome | Both, by randomized assignment | Normally no |
| Shadow | Compare live inference safely | Champion only | Yes, mirrored eligible requests |
| Blue-green | Environment cutover | Active environment | Not required |

## 12. Human feedback loops and governance [Taught; PDF 516–517]

Human in the loop means qualified review or feedback is integrated into workflow, not simply an unstructured collection of user ratings. A model can be wrong, humans can be wrong, and a policy exception need not imply a model error.

Example review record: prediction .86, decision review, human override approve, reason code verified customer, role, timestamp, eventual chargeback label pending. Distinguish:
- Model error: reliable outcome disagrees with prediction.
- Label correction: stored ground truth was wrong.
- Policy override: reviewer makes exception under authorized policy.
- Business exception: context not captured by model.
- Disagreement/uncertainty: unresolved evidence; do not treat as confirmed label.

If 200 cases reviewed and 30 overridden, override rate=30/200=15%, not error rate on all requests. Review population is selected, so may not represent live traffic. Sample accepted and rejected cases appropriately.

```mermaid
flowchart TD
 A["Collect feedback and appeal"] --> B["Triage severity"]
 B --> C["Verify evidence with qualified reviewer"]
 C --> D["Version approved labels / reason codes"]
 D --> E["Analyze root cause"]
 E --> F["Choose data, policy, prompt, retrieval or model fix"]
 F --> G["Frozen regression and safety tests"]
 G --> H["Stage and approve"]
 H --> I["Deploy and monitor"]
 I --> A
```

Never automatically retrain on every rating. Unverified, biased, adversarial or inconsistent feedback can amplify failures. Keep evaluation examples separate from training; document disagreements and decisions, restrict access, maintain rollback. Automation bias means humans may trust model recommendation too readily; design review interfaces and audit independent judgments.

## 13. Incident simulation: semantic drift and version mismatch [Taught pp.35–36]

**Context:** training feature income is a floating-point monthly amount in INR. A new upstream integration supplies a different currency or income definition with identical field name and float type. Schema validation succeeds, but meaning changes.

**Illustrative question:** training threshold salary ≥50,000 INR; new source sends 1,000 USD. If raw number is interpreted as INR, it appears below threshold. If converted using hypothetical 80 INR/USD, it becomes 80,000 INR, above threshold. Neither arithmetic alone proves model appropriate for a different country: cost of living, currency rates, income period and population relationships can differ. Do not assume simple conversion creates equivalent distribution or default risk.

```mermaid
flowchart TD
 A["Upstream income float"] --> B{"Type valid?"}
 B -->|"Yes"| C{"Units, currency, period, lineage valid?"}
 C -->|"No"| D["Quarantine or fallback; investigate"]
 C -->|"Yes"| E["Predict within approved population"]
 B -->|"No"| D
 D --> F["Repair conversion / semantics"]
 F --> G["Test model and policy on appropriate data"]
 G --> H["Controlled restore"]
```

If schema unchanged but prediction rates jump, check feature definition and data provenance before retraining. Repeated out-of-range inputs can mean a new population or a pipeline bug. Fix source and validate; retrain only if legitimate relationship changed and evidence supports it. Another incident: registry expects feature schema v2 but serving container uses v1. Roll back compatible artifact pair or restore configuration; do not simply change monitoring threshold.

## 14. Five production failure cases [PDF 518–523]

These are course slide summaries and lessons, not independent forensic reconstructions. First four discussed; fifth in slide deck but not explicitly developed in transcript. Dates follow deck (Zillow wind-down 2021, not garbled 2029). Exact monetary losses and internal control history are not supplied.

| Case | What happened | Main evaluation failure pattern | Prevent / detect / recover |
|---|---|---|---|
| Zillow Offers (2021) | ML-supported home pricing/iBuying business wound down amid resale uncertainty and operational constraints | Prediction quality not same as profitable decisions under changing market | Time-based backtest, uncertainty bounds, inventory limits, monitor forecast errors and holding costs, reduce exposure |
| Microsoft Tay (2016) | Public chatbot produced harmful/offensive posts and was taken offline | Adversarial interactions and feedback not adequately controlled | Red-team, moderation, rate limits, restricted adaptation, rapid shutdown |
| Air Canada chatbot (2024 tribunal case) | Inaccurate bereavement-fare policy information; airline held responsible in case | Plausible answer treated as official representation | Approved current policy retrieval, citations, policy edge tests, abstain/escalate, audit and repair |
| Amazon recruiting tool | Experimental tool reportedly disadvantaged women; abandoned | Historical labels/proxies reproduce bias despite overall accuracy | Label provenance, subgroup error analysis, proxy audit, human governance and selection outcomes |
| Uber self-driving test crash (2018) [PPT] | Fatal pedestrian collision during testing; safety oversight and system issues | Rare high-severity failures and human-machine handoff | Scenario tests, simulation plus real-world validation, hazard analysis, safe fallback, independent review |

### 14.1 Why Zillow case is a decision problem

Hypothetical numbers: model estimates resale ₹1 crore, purchase ₹95 lakh, transaction/holding cost ₹4 lakh. Expected margin ₹1 lakh. Actual resale ₹90 lakh produces loss ₹9 lakh. Small forecast error relative to asset price can overwhelm thin margin. Monitor price residuals, prediction intervals, time on market, inventory concentration, capacity and actual profit. Do not claim the company performed none of these controls solely from lecture commentary.

### 14.2 Why Tay and Air Canada differ

Tay illustrates harmful interaction and unsafe adaptation; Air Canada illustrates ungrounded or stale policy information and organizational accountability. Both may return fluent text, but required controls differ. Public chatbot: test adversarial language, attempts to elicit prohibited outputs and unsafe feedback; restrict learning. Policy assistant: verify current approved document, correct eligibility/date and citation support; if unable to verify, abstain and route to authorized staff. No unsupported claims about exact training mechanism or historical first introduction of red-teaming.

### 14.3 Why Amazon and Uber require more than aggregate accuracy

A recruitment model can systematically disadvantage a subgroup while retaining high overall accuracy. Inspect label bias, proxy features, selection rates and error disparities; human oversight with clear accountability. For safety-critical autonomy, one rare severe failure can dominate aggregate performance. Scenario-based coverage, hazard severity and fallback matter; do not attribute crash to one metric alone.

Cross-case lesson: mismatch between test and live conditions, insufficient treatment of uncertainty, adversarial and rare cases, plausible outputs mistaken for reliable answers, missing ownership and recovery. Connect metrics to actual user harm and business outcomes.

## 15. Tools and reference architecture [Taught pp.36–37; links to existing practicals]

| Component | Example tool from lecture | Function |
|---|---|---|
| Serving | FastAPI | HTTP prediction boundary |
| Packaging | Docker | Versioned runtime image |
| Experiment/artifact registry | MLflow | Track runs, models and versions; not automatically complete live monitoring |
| Drift reports | Evidently | Compare distributions and quality |
| Orchestration | Kubernetes | Replicas, probes, rolling deployment |
| Streaming | Kafka | Event delivery and consumer processing |
| Feature store | Organization-specific | Shared features and point-in-time definitions |
| Routing | Canary controller / gateway | Controlled traffic allocation |
| Observability | Metrics, logs, traces infrastructure | Diagnose behavior |
| Human feedback store | Governed records | Review, reasons, outcomes |

Tools are choices based on existing platform, skill and requirements, not mandatory stack. See [MLOps Practicals](MLOPS-PRACTICALS.md) for existing DATA303 supporting labs: FastAPI, API performance, Docker, MLflow, Prometheus/Grafana, Evidently/Prefect. These are related but not the exact Session 13 notebook.

For GenAI/RAG (PDF 524): version prompts, model, retrieval index and source documents; monitor retrieval relevance, groundedness, citation support, abstentions/refusals, safety events, tool errors, token consumption, latency and cost. Maintain frozen regressions for policy questions and new document versions.

## 16. Reconstructed monitoring algorithms and code interpretation [Supplement]

### 16.1 PSI with fixed reference bins
```python
import numpy as np
def psi(expected_counts, actual_counts, eps=1e-6):
    e=np.asarray(expected_counts,dtype=float)
    a=np.asarray(actual_counts,dtype=float)
    if (e.shape!=a.shape or e.size==0 or
        np.any(e<0) or np.any(a<0) or e.sum()<=0 or a.sum()<=0):
        raise ValueError('Invalid count arrays')
    e=e/e.sum(); a=a/a.sum()
    e=np.maximum(e,eps); a=np.maximum(a,eps)
    e=e/e.sum(); a=a/a.sum()
    contributions=(a-e)*np.log(a/e)
    return float(contributions.sum()),contributions
print(psi([500,300,200],[300,400,300]))
```
Expected analytical output PSI≈.17148; contributions [.102165,.028768,.040547]. Normalize counts to proportions; clip zero proportions to epsilon then renormalize; compute natural log ratio and sum. Actual input monitoring must use identical bins including missing/overflow treatment. This example not executed.

### 16.2 Outcome join and maturity
```python
import pandas as pd
pred=pd.DataFrame({
    'request_id':['r1','r2','r3','r4','r5'],
    'model_version':['v1','v1','v1','v1','v2'],
    'score':[.9,.7,.2,.1,.8]})
outcomes=pd.DataFrame({'request_id':['r1','r2','r3','r4'],
                       'target':[1,0,1,0]})
joined=pred.merge(outcomes,on='request_id',how='left',
                  validate='one_to_one')
mature=joined.dropna(subset=['target']).copy()
print('Coverage',len(mature)/len(joined))
print('Accuracy',((mature.score>=.5)==mature.target).mean())
print('Brier',((mature.score-mature.target)**2).mean())
```
Expected .8 coverage, .5 accuracy, .2875 Brier. Left join retains pending rows; validate detects duplicate IDs; real pipeline also needs maturity timestamps/horizon and label revision tracking, not merely non-null check. Do not fill missing targets with zero.

### 16.3 Canary simulation: gate decision

Hypothetical monitoring snapshot:
| Version | Requests | Errors | P95 | Label recall |
|---|---:|---:|---:|---|
| A | 9500 | 19 | 40 ms | .90 mature cohort |
| B | 500 | 10 | 75 ms | pending |

Candidate error rate 10/500=2%, incumbent 19/9500=.2%. If B must have error≤1% and P95≤50ms, both fail. Roll back or pause B, investigate; pending recall cannot rescue service failure. Compare sample uncertainty and cohort assignment. The example illustrates the notebook's routing concept, not its exact code.

### 16.4 Human feedback metric
```python
reviews=pd.DataFrame({
    'prediction':[1,1,0,1,0],
    'human_decision':[1,0,0,0,0],
    'reason':['agree','policy_exception','agree','data_issue','agree']})
reviews['override']=reviews.prediction!=reviews.human_decision
print(reviews.override.mean())
print(reviews.groupby('reason').size())
```
Expected override .4 (2/5). Reason counts distinguish policy exception and data issue. No confirmed outcome labels supplied, so cannot calculate model accuracy from reviewer agreement alone.

## 17. Exam focus — full monitoring-plan exercise [Taught ~43–45 min; PDF 525]

Question: choose fraud detection, enterprise RAG assistant, demand forecasting or visual defect detection. Specify three build-time release criteria; five runtime signals including service/data/quality/business; one drift alert and verification; human feedback and escalation; owner/pause/rollback/fix validation. The professor says tailor answers to the scenario. All numerical limits below are illustrative and must be calibrated to an actual application.

### 17.1 Solved scenario A: real-time card fraud

Context: bank scores transactions before approval; investigators have fixed capacity and chargeback labels arrive later.
Three gates: held-out fraud recall≥.90 at review capacity; Brier≤.15 with critical slice evidence; end-to-end P95≤100ms under load with tested fallback.
Five signals: P95 latency and timeouts (service); feature freshness/missingness (data); risk-score positive rate (leading model); matured chargeback recall (quality); fraud losses and review backlog (business).
Drift: PSI on transaction-amount bands > approved .25 threshold for three adequate-volume windows; check holiday mix, currencies, upstream changes, segment calibration and matured fraud loss. Do not equate PSI with accuracy.
Feedback: investigators record reason, evidence and disposition; disputed labels verified; review samples of approved/blocked cases to mitigate selective labels.
Ownership: on-call service owner can pause candidate; fraud risk owner approves policy, incident commander coordinates. Rollback on sustained latency/error breach or severe incorrect decisions; use approved fallback, replay representative data, verify cost/recall/slices and load, shadow then canary.

### 17.2 Solved scenario B: enterprise policy RAG assistant

Context: employee asks benefits/policy questions; sources change and unauthorized disclosure or unsupported answers harm users.
Gates: grounded answer/citation correctness≥ agreed target on held-out policy cases; authorization and high-severity safety tests pass; P95 latency and token cost within budgets.
Five signals: P95 and tool errors; document-index freshness and retrieval empty rate; citation/groundedness audit; escalation/abstention rate; resolved-task rate and policy misinformation complaints.
Drift alert: retrieval empty rate rises above approved threshold after index refresh. Check index version, access filtering, document ingestion, query mix and sample groundedness. Never assume model retraining is necessary for stale index.
Feedback: users report incorrect answers, policy owner verifies source and effective date, approved corrections versioned. Uncertain policy cases abstain and escalate.
Owner: service incident lead pauses deployment with policy/security owner. Rollback prompt/index/model compatible version on severe unsupported or unauthorized response. Re-run frozen policy and access tests, test new sources, stage and canary.

### 17.3 Solved scenario C: demand forecasting

Context: forecast units by SKU/location/week; understock and excess inventory have different cost.
Gates: rolling temporal backtest beats seasonal baseline on weighted business loss; critical product/season errors acceptable; batch completion before replenishment deadline.
Five signals: batch duration/failure; sales feed freshness/missing SKUs; forecast residual/quantile coverage after actuals; bias by product/region; stockouts and excess holding cost.
Drift: change in demand mix or residuals across seasons; compare same-season baseline, promotion and stock availability, actual sales versus censored unmet demand.
Feedback: planners document overrides, promotion/capacity exceptions and eventual actuals. Owner pauses forecast publication; revert to approved seasonal baseline when pipeline or cost guardrails fail. Validate on held-out future periods and controlled rollout.

### 17.4 Solved scenario D: visual defect detection

Context: edge camera classifies manufactured parts; missed defects costly and lighting changes.
Gates: defect recall on critical categories meets target; stress tests with varied lighting/cameras meet approved limits; on-device latency, memory and thermal budget pass.
Five signals: inference P95 on device; brightness/focus/missing frames; prediction defect rate; sampled inspection-confirmed recall/escape rate; scrap, rework and escaped defects.
Drift: brightness histogram PSI alert, confirm with calibrated camera, labeled inspection samples and defect-specific recall. Do not assume every shift changes accuracy.
Feedback: quality engineer reviews uncertain cases, validates label and logs camera/model version; stop line or switch to qualified manual inspection for critical safety issue. Fix camera/preprocessing or model, run frozen defect set, device load and controlled release.

## 18. Additional exam questions with model answers

**Q1.** Model accuracy .91, Brier .15, P95 65ms; gates .80/.20/50ms. Answer: fails latency, no release until remediation or formally redesigned requirement; other metrics cannot override.

**Q2.** PSI .28, stable matured recall. Answer: distribution shift alert, investigate segments and representativeness; do not equate PSI with accuracy loss or automatically retrain.

**Q3.** Input histogram stable, Brier and recall worsen. Answer: possible concept drift, label quality, calibration or model/policy mismatch; compare mature cohorts and conditional outcomes.

**Q4.** P50=10ms, P95=40ms, P99=100ms; P95 budget 50ms. Answer: P95 passes; P99 and maximum still matter if separate objectives or critical users affected. Inspect tail spans and load.

**Q5.** 1,000 live requests copied to candidate, old model controls decisions. Answer: shadow, not standard A/B; compare outputs/latency without candidate side effects; causal utility remains unproven.

**Q6.** Candidate receives 5% real traffic and errors exceed guardrail. Answer: canary; stop promotion, route to champion, diagnose, test before retry.

**Q7.** User downvotes answer, reviewer says policy exception. Answer: not automatically model error or ground truth; verify source, reason and eventual outcome before using as training label.

**Q8.** All inputs float but units change. Answer: semantic contract failure; validate units/lineage, mitigate, repair and retest. Schema alone insufficient.

**Q9.** Teacher model 100M parameters, student 5M. Answer: distillation may reduce size and latency; validate behavior, critical slices and on-device resources. Raw FP32 weight sizes 400MB vs 20MB; not full memory.

**Q10.** Why cannot 99.9% availability demonstrate good AI quality? Answer: service success is not outcome correctness; need data/model signals, mature labels, business effects and safety.

**Q11.** Given 200 reviews, 30 overrides, what does 15% mean? Answer: override rate among reviewed cases, not overall model error; reason codes and mature outcomes needed.

**Q12.** Air Canada type scenario: answer cannot verify policy source. Answer: abstain, cite approved source where verifiable, escalate to qualified staff; audit version and regression test correction.

## 19. Coverage audit and missing material

| Source | Coverage | Status |
|---|---|---|
| PDF 499–506 | Objectives, architecture, build-time gates | Sections 0–2; taught |
| PDF 507–510 | Inference choices, signals, observability | Sections 2–5; streaming PPT plus supplement |
| PDF 511–514 | Drift definitions, detection and action | Sections 6–7; mathematical dry runs supplemented |
| PDF 515–517 | Delayed labels, human feedback | Sections 8,12 |
| PDF 518–522 | Five case studies | Section 14; Uber PPT only |
| PDF 523–525 | Cross-case control plan and exercise | Sections 14–18 |
| Transcript pp.17–19 | Edge and teacher/student distillation | Section 10; temperature math supplementary |
| Transcript pp.20–30 | Notebook release gates, metadata, serving, latency, data/prediction monitoring, PSI and outcome join | Sections 1,5,7–9,16; reconstruction |
| Transcript pp.30–35 | Canary, shadow, A/B/blue-green questions | Section 11; full comparison supplementary, instructor deferred follow-up |
| Transcript pp.35–37 | Human feedback, incidents, tools | Sections 12–16 |
| Transcript pp.14–15 | Explicit exam scenario guidance | Section 17 |

**Missing reference:** original Session 13 runtime evaluation notebook or PDF export with outputs. Look for build gate accuracy .80/Brier .20/P95 50 ms, logistic regression with ten features, FastAPI/Uvicorn, inference metadata, PSI, delayed label/outcome join (about 2400 simulated rows), canary/shadow simulation, feedback/incident simulation. Exact notebook source, screen-shared charts and outputs cannot be reconstructed verbatim from transcript. The professor promised upload. A/B versus canary versus blue-green follow-up is expected in subsequent lecture; compare when transcript arrives. No need to resend consolidated slides. Code and diagrams here are supplementary and not runtime/browser tested.
