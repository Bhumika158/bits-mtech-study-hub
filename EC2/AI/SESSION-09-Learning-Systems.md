# Session 9 — Learning Systems

BITS Pilani WILP · SS ZG662 · Dr. Minati Rath · 3 October 2026

## Reading guide
This is the first post-mid-semester reference. Sources: Session9_LearningSystems.pptx (61 slides) and Introduction to Artificial Intelligence Systems transcript (27 pages). The recording has substantive teaching until approximately 1:13; the instructor ended the class after technical difficulties. **Taught** means supported by the transcript; **PPT only** means not confirmed in this lecture; **Supplement** means an explanatory addition, not original instructor material. Slide numbers are one-based. Examples below distinguish original givens from invented practice values.

## 1. Learning mechanisms as architectural decisions (slides 3–5; taught)
A learning mechanism determines where evidence comes from, what a training example is, when feedback arrives, what can be optimized and whether actions alter future observations. Choose it before choosing a particular algorithm.

| Property | Supervised | Unsupervised | Reinforcement |
|---|---|---|---|
| Signal | Labelled examples | Structure in unlabelled observations | Rewards and transitions from interactions |
| Tasks | Regression, classification | Clustering, association | Sequential action selection |
| Algorithms named in PPT | Linear regression, logistic regression, SVM, KNN | K-means, C-means, Apriori | Q-learning, SARSA |
| Examples | Risk evaluation, sales forecasting | Recommendation, anomaly detection | Driving, gaming, healthcare |

Regression predicts numerical quantities; classification predicts categories (often via probabilities). SVM = support vector machine; KNN = k-nearest neighbors; SARSA = state-action-reward-state-action. These expansions are supplemental. Reinforcement learning (RL) can also learn from recorded interaction data; no predefined data in the introductory table refers to the interactive setting, not a universal restriction. Recommendation and fraud systems can combine mechanisms.

## 2. Supervised learning as system design
### 2.1 Target variable and label generation (slides 7–8; taught)
A feature is an input used for prediction; a target is the outcome we want to predict; a label is the recorded value of that target. A real-world event and its recorded label are not necessarily identical.

- Fraud: actual event → investigation → confirmation → label.
- Search: intent → exposure → click/dwell (time spent)/query reformulation → relevance signal.
- Documents: document → human annotation → category.

**Question:** A transaction is flagged, but investigation is inconclusive. Should it become a fraud label? **Answer:** No automatic assignment. The three source outcomes are confirmed fraud, confirmed legitimate and unresolved/insufficient evidence. Treating unresolved as legitimate introduces label noise; treating flagged as fraud makes policy decisions look like facts. Define positive evidence, waiting window, handling unresolved cases, exclusions, and independence from previous decisions. A label may arrive too late for real-time action; prediction must precede confirmation. False declines can alienate existing customers. Do not confuse the information available at prediction time with later investigation evidence (supplement: using future evidence as a feature is leakage).

### 2.2 Prediction, decision and business outcomes (slides 9,12; taught)
**Question (PPT):** P(Fraud | transaction)=0.73. Does that mean the transaction must be blocked?

`transaction + context → prediction score → decision policy → action → business outcome`

Prediction estimates risk; decision selects approve/authenticate/review/block; business evaluation measures fraud loss, friction, operating cost and revenue. A probability is not an action. A model can improve ranking while sending 40% more transactions to manual review (PPT example). Model optimization and policy optimization are distinct problems; changing the policy need not retrain the predictor. Logistic regression is a typical probability estimator (supplement; instructor says regression generally).

### 2.3 Objective function (slide 10; PPT only, numeric detail not confirmed)
**Given:** missed fraud ₹10,000; false decline ₹500; manual review ₹50. **Ask:** Why can reducing missed fraud still harm business?

Expected total cost = fraud loss + false-decline cost + review cost + authentication cost. Constraints: review volume ≤ capacity, false-decline rate ≤ acceptable limit, fraud loss ≤ risk tolerance.

**Supplement worked example:** Policy A misses 10 frauds, wrongly blocks 100 legitimate transactions, reviews 200. Cost = 100,000 + 50,000 + 10,000 = ₹160,000. Policy B misses 8, wrongly blocks 200, reviews 400: 80,000 + 100,000 + 20,000 = ₹200,000. Authentication costs assumed equal or zero for comparison. B misses fewer frauds yet costs ₹40,000 more. Choose policy using total costs and constraints, not one model metric.

### 2.4 Class imbalance (slide 11; PPT only, numeric detail not confirmed)
**Given:** 1,000,000 transactions, 5,000 fraud, 995,000 legitimate. **Ask:** Evaluate a predictor that always says legitimate.

TP=0, FN=5,000, FP=0, TN=995,000. Accuracy=(TP+TN)/1,000,000=99.5%; fraud recall=TP/(TP+FN)=0%; precision undefined because no positive predictions (some software reports zero). Despite high accuracy, no fraud is detected. Rare events may dominate business risk. Sampling, training objectives, thresholds and evaluation must reflect consequences. Confusion-matrix calculation is supplemental.

### 2.5 Calibration and changing thresholds (slide 13; taught; Q&A 18–21 min)
Calibration means that among comparable cases scored near 0.8, about 80% exhibit the defined outcome. Ranking quality is separate: a model can order risks correctly but assign unreliable probabilities. The slide contrasts Model A (0.80 not consistently 80%) and Model B (approximately 80%).

| Score (PPT) | Action |
|---|---|
| <0.20 | Approve |
| 0.20–0.60 | Authenticate |
| 0.60–0.85 | Review |
| >0.85 | Block |

The slide overlaps at 0.60; implementation must explicitly define boundaries. The transcript also has a garbled block threshold; use slide >0.85, consistent with later Q&A. For the 0.73 case, review. For 0.50, authenticate (OTP or fingerprint example). During a high-risk seasonal period the block threshold may be lowered to around 0.75 without retraining the model. Thresholds reflect risk, staffing and customer economics. A score of 0.80 is not proof of fraud. Calibration must be evaluated using appropriate observed labels, which may themselves be selective.

### 2.6 Selective labels, policy-induced distribution and counterfactuals (slides 14–16; taught)
`Transaction → score → decision → customer response → investigation → label → future training`

A blocked transaction may never create the chargeback evidence an approved one would. The training data is policy-dependent. Do not label a case as fraud merely because it was blocked, or legitimate because it was approved.

**Question:** Model V1 remains unchanged but blocking changes from risk >0.80 to >0.65. What happens? For identical input scores, cases in (0.65,0.80] are newly blocked; fewer reach customers and different investigations/labels become observable. Review workload may rise depending on policy. If reviews reveal many legitimate blocks, managers may adjust threshold toward 0.70 or 0.75 (lecture example). Store model version, policy version, intervention and observed outcome together. Otherwise future training cannot distinguish outcome changes from policy changes.

**Counterfactual question:** If a blocked transaction produced no loss, would approving it have caused loss? Unknown from that observation alone. Likewise, an approved legitimate transaction does not reveal the outcome under authentication. Historical observations show outcomes under actual actions, not all alternatives. Supplement: this is why causal evaluation or carefully governed experiments can be needed; absence of loss is not evidence of absence of fraud.

### 2.7 Search relevance and learning-to-rank (slides 17–18; taught)
Query → ranked results → exposure → interaction. A click on rank 1 is not proof it is most relevant; position bias, title/snippet quality, brand familiarity and lack of visible alternatives affect behavior. Dwell and reformulation provide additional imperfect signals.

**Question:** A and B are both relevant, but users find A more useful. What is wrong with ranking B before A? Binary relevance can be correct for both while ordering is poor. Learning-to-rank optimizes comparative, positional utility. The lecture adds an example of repeated shopping results: a product already viewed or purchased may remain relevant but no longer useful. Context and novelty can matter. Do not equate click prediction with unbiased preference.

### 2.8 Human labels as measurements (slide 19; taught)
Three reviewers label one result highly relevant, relevant, partially relevant. Disagreement may reveal ambiguous intent, subjective judgment, guidelines or expertise. Capture uncertainty and disagreement instead of forcing binary truth. Train annotators with clear rubrics and evaluate consistency. Supplement: a graded label or distribution may preserve disagreement when appropriate.

## 3. Unsupervised and self-supervised learning (slides 20–30; taught)
### 3.1 Labels as bottleneck and reusable representations
PPT example: 10 million documents, 500,000 technical reports, millions of emails, contracts/policies. Transcript sounds like 5 million reports; retain PPT figure and flag discrepancy. Only a fraction can be labelled. Instead of building every model from scratch, learn reusable structure.

`Document → classifier → document type` versus `Document → general representation → retrieval / classification / clustering / duplicate detection / QA / recommendation`.

The professor's off-slide image example: a dog in a park with a woman throwing a Frisbee, possibly a child and trees. Dog classification needs object identity; captioning needs objects, actions and relationships; generation has other needs. A reusable representation must preserve features needed by intended tasks. Storing raw data and storing learned representations are distinct (supplement); one representation is not guaranteed to support every task.

### 3.2 Self-supervised signals and transfer (slides 23–24)
Self-supervised learning creates targets from data itself: predict missing/future tokens from context, recover missing image structure, predict future observations from past sequence. No manual label for every example. Unlike generic unsupervised discovery, there is a constructed predictive training task.

**Supplement example:** “The dog chased the [MASK]” with original token “ball”: input is masked sentence, target is ball. Repeating over many sentences encourages context-sensitive representations. This is illustrative, not professor code. The instructor's masked-person example illustrates partial information, not a guarantee of identity recovery.

Pretraining on billions of tokens encourages general language understanding; downstream enterprise tasks include contract clause retrieval, legal obligation extraction, similarity and risk classification. General representation → domain adaptation → task-specific learning. Ask what transfers naturally, needs adaptation, or needs task-specific labels. A pretrained model does not guarantee safe or suitable downstream answers; access and output controls remain necessary (lecture password example).

### 3.3 Embeddings, similarity, fusion (slide 25 and off-slide discussion)
An embedding is a numerical vector representing an input; embedding space is the space of these vectors. The learned geometry reflects corpus and objective, so technical concepts, templates or language may dominate similarity rather than universal meaning. Structured data already has columns; text/images need feature extraction. The professor mentions cosine similarity, concatenation and projection, including TensorFlow, but no exact implementation is supplied.

**Supplement worked question:** Compare A=(1,2), B=(2,4), C=(2,−1) using cosine similarity. Formula cos(A,B)=(A·B)/(||A|| ||B||). A·B=10; norms √5 and √20; cosine=1. A·C=0 so cosine=0. Same direction gives 1, orthogonal gives 0, opposite gives −1; zero-vector cosine is undefined. Equal vector lengths and compatible spaces are required. English and French documents are not necessarily comparable merely because vectors have equal lengths: use aligned multilingual embeddings or learned projection. Concatenation [A;B] preserves both sets of features (length sum); addition requires same dimension and compatible semantics. Projection maps to a target dimension; equal dimension alone does not establish semantic alignment.

### 3.4 Clustering, business meaning and stability (slides 26–27; Q&A 54–61 min)
**Question:** Five document clusters were expected to mean contracts, invoices, policies, reports, emails, but instead correspond to department/style/template/language/author. Is the model necessarily wrong? No. It may discover statistical structure that lacks intended business meaning. Pipeline: discovered structure → semantic interpretation → validation → operational use.

Good compact clustering seeks small within-cluster distance and large between-cluster separation. The professor explains that 10 technical clusters may be impractical when only 3 policies can be managed; business needs influence K. However (supplement), validate whether three clusters retain useful structure rather than choosing solely by policy count. Cluster shape may be non-spherical or overlapping. The exact screen-shared diagrams are not in the transcript.

**Supplement: K-means dry run.** Given points 1,2,3,9,10,11; K=2; initial centroids 1 and 9. Assign each to nearest centroid: {1,2,3}, {9,10,11}. Update means to 2 and 10. Reassign: unchanged; stop. Objective is sum of squared distances to assigned centroids: 1+0+1+1+0+1=4. General algorithm: initialize K centroids; alternate nearest-centroid assignment and mean update until stable or iteration limit. Complexity approximately O(nKdI) for n points, dimension d, I iterations. This is supplementary, not the professor's exact algorithm. Empty clusters require an implementation policy. K-means favors compact centroid-based clusters; nested rings or curved groups may require other methods. C-means is named but not developed; confirm whether fuzzy C-means is intended before treating it as taught.

Stability: changed data, representation, random initialization, hyperparameters or genuine new structure may change results. With fixed-K K-means, the requested number cannot spontaneously change from 5 to 6; a changed K or adaptive selection is needed (supplement clarification). Assess cluster stability across runs, membership consistency, semantic coherence and business usefulness, accounting for arbitrary cluster IDs. Changing K can split or merge previous groups.

### 3.5 Cloud monitoring and downstream contract (slides 28–30; taught concept, detailed context list from PPT)
Inputs: CPU, memory, latency, request rate, error rate, network traffic. Anomaly detector learns usual patterns and flags deviations. Anomaly ≠ incident. Planned deployments, campaigns and new workloads may cause legitimate unusual behavior. The operational layer investigates and decides severity.

**Question (PPT):** Is 90% CPU a failure? During a scheduled batch it may be expected; for a low-traffic service at 3 a.m. it may be abnormal. Condition on time, service, deployment state, traffic, seasonality and dependency state.

Downstream contract: what output enables, consumer, action, useful signal, uncertainty handling. Examples: embedding → retrieval → candidates → human review; anomaly score → prioritization → SRE investigation (site reliability engineering). Supplement: an API gateway traffic spike should be correlated with latency, errors and rollout context before declaring an incident.

## 4. Reinforcement learning (slides 31–40)
### 4.1 Sequential decisions (32; taught)
`State_t → Action_t → State_(t+1)`; action influences future environment. Unlike a one-step prediction, choose actions considering future consequences. Agent = decision maker, environment = system acted on, state = available description, action = choice, reward = scalar feedback, policy = rule mapping states to actions or action probabilities (supplement definitions). Goal is cumulative reward, not necessarily immediate reward. A supervised classifier can output multiple class probabilities; the true RL distinction is sequential consequences, not simply number of possible outputs.

### 4.2 Warehouse robot state (33; taught)
Location, remaining orders, battery, nearby robots, aisle congestion, task, obstacles. A free route is not viable if battery is insufficient. Omitting congestion prevents direct reasoning about congestion from state; future demand omissions can encourage locally efficient but globally poor decisions. Representation is inductive bias because it controls information available to the policy.

### 4.3 Reward engineering (34; taught concept; exact numbers PPT)
Reward A: +10 completion, −1 per travel unit, −20 collision. Reward B: +10 completion, −0.1 travel, −100 collision. **Supplement question:** Compare a 4-unit collision route to an 8-unit safe route, each completing one order. A: 10−4−20=−14 vs 10−8=2. B: 10−0.4−100=−90.4 vs 10−0.8=9.2. Both favor safe route here; B places greater emphasis on collision avoidance. These are undiscounted sums assuming additive reward. A penalty is not a guarantee of safety; constraints are separate. Reward design encodes business values.

### 4.4 Reward hacking and credit assignment (35–36; PPT only, not confirmed in lecture)
Rewarding average delivery time may encourage prioritizing short orders, starving difficult orders, congestion or neglect of low-volume locations. The learner optimizes the supplied metric, not implicit intent. Redesign reward, constraints, monitoring and scenarios. Credit assignment: an earlier routing choice may cause congestion 15 steps later; the system needs to attribute delayed outcomes to earlier actions. Supplement: discounted return G_t=Σ_(k≥0) γ^k r_(t+k+1), with 0≤γ≤1 (finite horizon or appropriate convergence). It values future outcomes; it is not by itself a full credit-assignment algorithm.

### 4.5 Exploration vs exploitation (37; taught, Q&A ~72 min)
Exploitation uses known good actions; exploration tries alternatives for potentially better policies. Professor's travel analogy: flight/train/bus choices differ by cost and situation. A near-optimal option may suffice. In physical environments exploration has real cost; use simulation, safe action spaces, policy constraints, offline training and human approval (PPT). Supplement: epsilon-greedy selects a random action with probability ε and a greedy action otherwise; not taught as an algorithm in this transcript.

### 4.6 Offline RL, counterfactuals, safety (38–40; PPT only)
Offline RL learns from historical (state, action, reward, next state) tuples without live experimentation. If S→A yields reward 10, that does not establish reward of B at S. Rare/unobserved actions can cause extrapolation error, unsupported actions and distribution shift. Use comparable evidence; do not assume alternatives are good. Safety constraints for warehouse: collision avoidance, battery, restricted zones; for traffic: pedestrian safety, minimum signal timing, emergency access. Architecture: state estimation → policy → constraint layer → action → environment. Optimize subject to constraints, not merely penalties.

## 5. Hybrid learning systems (41–45; PPT only as section)
Autonomous driving combines self-supervised visual representation, supervised object/lane detection, trajectory prediction, sequential planning and explicit safety rules. Learned perception/prediction/planning plus constraints on speed, collision, maneuvers and traffic rules. Not every requirement should be learned. Human preference feedback: prompt → responses A/B → preference. Both may be correct but differ in clarity, structure, utility, safety or alignment. Evaluators differ in expertise, interpretation, risk tolerance, instructions and culture. Engineer selection, rubrics, calibration, agreement, sampling and quality control. Human feedback is another measurement process, not automatic ground truth.

## 6. System-level inductive bias (46–53; PPT only as section)
Inductive bias is the assumptions/preferences that let learning generalize beyond observed data. Enters through examples seen (data), retained features (representation), relationships modeled (architecture), rewarded solutions (objective), permitted solutions (constraints), and observable outcomes (feedback). It is not necessarily harmful bias.

- Spatial: nearby pixels form local patterns, edges→shapes→objects. CNNs (convolutional neural networks) exploit locality, reducing search space/data needs when assumptions fit.
- Temporal: traffic has hourly/daily/weekly/seasonal and delayed effects; order and distance in time matter. Treating observations independently discards structure.
- Graph: customer→account→transaction or employee→team→project; connectivity may provide predictive information beyond attributes.
- Objective: among equally fitting models prefer smooth trajectories if continuity is expected; other preferences include sparsity, robustness, fairness, constraint satisfaction and risk sensitivity.
- Constraints: limit maximum allocation, minimum service, regulation, fairness and capacity, restricting feasible solutions.
- Data composition: technical manuals versus legal contracts yield different representations even with identical architecture. Training distribution→representation→downstream behavior.

**Supplement example:** Two equally accurate traffic forecasts differ in volatility; a smoothness penalty favors the less erratic one, but could suppress genuine abrupt spikes. Inductive bias helps only when assumptions match the task.

## 7. Failure modes and closed loops (54–58; PPT only as section)
A statistically correct anomaly can become a wrong operational incident because translation from score to meaning to action fails. Evaluate model and system correctness separately.

Search feedback loop: ranking→exposure→click→training signal→higher relevance→more exposure. Model→environment→behavior→data→model. IID (independent and identically distributed) assumptions become less realistic when decisions affect observations.

| Drift (PPT terminology) | Meaning | Example |
|---|---|---|
| Model | Parameters/version change | Deploy V2 |
| Data | Input distribution changes | New traffic mix |
| Concept | Input–outcome relationship changes | New fraud behavior |
| Policy | Decision rules change | Threshold 0.80→0.65 |

Terminology note: model drift has other meanings in industry; retain the course definition for exams. Closed-loop control: environment→observation→model→decision→action→changed environment→new observations. Requires exploration, feedback measurement, versioning, counterfactual evaluation, constraints and monitoring.

## 8. Practical design framework (59–61; PPT only)
Before choosing algorithm specify: real-world outcome; learning signal; feedback delay; decision influence on future observations; counterfactual availability; unacceptable behavior/constraints; evaluation unit (predictions, decisions or business results). Then choose supervised, unsupervised, RL or hybrid.

Training pipeline: learning objective → training/interaction data → training workflow → experimentation → hyperparameter optimization → candidate models → validation → selection → deployment. Next session moves toward engineering reproducible training at scale.

## 9. Exam practice (supplement, based on course emphasis)
1. Why is a target a design decision? Explain measurement chain and label noise using fraud.
2. Distinguish prediction, policy and business outcome; explain calibration and seasonal threshold changes.
3. Explain why 99.5% accuracy can fail in fraud detection. Work confusion matrix and recall.
4. Explain selective labels, policy-induced distribution and counterfactuals with a blocked transaction.
5. Why are clicks not pure relevance labels? Contrast classification with ranking and human disagreement.
6. Compare task-specific and representation-oriented architecture; explain self-supervised pretraining and downstream adaptation.
7. Compute cosine similarity for A=(1,2), B=(2,4); explain limitations. See §3.3 for solution.
8. Why might 10 clusters be less useful than 3? Discuss intra/inter-cluster distances, stability and policy capacity.
9. Why does 90% CPU not always mean an incident? Explain contextual detection and downstream contract.
10. Distinguish state, action, reward and policy; explain reward hacking, exploration and delayed credit (later PPT material).
11. Explain six sources of inductive bias and distinguish spatial, temporal and graph assumptions (later PPT material).
12. Apply the seven-question framework to a fraud or cloud system (later PPT material). Use sections above for model answers and examples.

## 10. Coverage audit and missing materials
| Slides | Evidence | Status |
|---|---|---|
| 1–5 | Transcript pp1–3 | Covered |
| 6–9,12–19 | pp3–13 | Covered; threshold transcript ambiguity resolved using PPT |
| 10–11 | No clear matching numeric lecture discussion | PPT only |
| 20–25 | pp13–17 | Covered; report count discrepancy; vector operations off-slide |
| 26–27 | pp17–22 | Covered; screen-shared clustering visuals missing |
| 28–30 | pp22–23 | Core covered; detailed context/contract from PPT |
| 31–34 | pp23–24 | Covered concept; reward numbers from PPT |
| 35–36 | No clear discussion | PPT only |
| 37 | pp24–26 | Covered |
| 38–61 | Class stopped after exploration discussion | PPT only as dedicated topics; cross-links to earlier material |

Missing references: (1) clustering visual shown ~58–61 min, if available screenshot or clustering PDF; (2) any embedding/feature extraction/cosine/projection Python PDFs, useful but not explicitly demonstrated as code; (3) next lecture transcript received; see update below; (4) course handout for syllabus/exam scope, optional. No exact Python implementation was identified in this lecture; do not attribute supplementary algorithms to instructor. Published to GitHub.

## Follow-up coverage update — October 10 (Session 10)
The original audit above records coverage on October 3 only. The subsequent [Session 10 transcript reference](SESSION-10-Representation-Learning.md) confirms further discussion of self-supervision, embeddings, stability, anomaly detection, reward design and reward hacking, exploration and offline RL, hybrid learning, human feedback, spatial/temporal/graph inductive bias, objective and data bias, system vs model correctness, feedback loops, drift and the seven-question design framework. Detailed long-term credit assignment, standalone counterfactual and safety-constrained RL derivations, and the dedicated constraints-as-bias slide remain PPT-backed where not explicitly confirmed in depth. Do not mark all later slides as fully taught verbatim. Session 10 also adds extensive off-slide CNN, ViT and NLP examples.
