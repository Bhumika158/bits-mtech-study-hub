# Session 9 — Learning Systems

BITS Pilani WILP · SS ZG662 · Dr. Minati Rath · 3 October 2026

## Reading guide

**Visual study guide:** Mermaid illustrations are embedded next to their concepts. They are supplementary diagrams derived from the explanations and worked examples below, not original classroom screenshots or measured experiment results. Numeric tables and text remain available if the preview does not render Mermaid.
This is the first post-mid-semester reference. Sources: Session9_LearningSystems.pptx (61 slides) and Introduction to Artificial Intelligence Systems transcript (27 pages). The recording has substantive teaching until approximately 1:13; the instructor ended the class after technical difficulties. **Taught** means supported by the transcript; **PPT only** means not confirmed in this lecture; **Supplement** means an explanatory addition, not original instructor material. Slide numbers are one-based. Examples below distinguish original givens from invented practice values.

## 0. Start here — what is this lecture really trying to teach?

Imagine you are responsible for designing three AI systems for a company. The first must detect fraudulent payments, the second must organize millions of documents, and the third must control robots in a warehouse. All three involve learning, but their available evidence is fundamentally different. In payments you can eventually obtain confirmed fraud outcomes; in documents you may have no human categories at all; in robotics, the consequences depend on a sequence of choices. Before selecting an algorithm, ask: **what evidence is available, what outcome matters, and how does a decision affect what happens next?**

A learning mechanism is the way a system obtains evidence and improves its behavior. A model is the mathematical function learned from that evidence. A policy is the rule that converts predictions or observations into actions. An objective specifies what we optimize. These are related but not interchangeable.

The chapter follows one continuous progression: learn from measured labels → handle missing labels with representations → make sequential decisions → combine mechanisms and constraints → engineer the entire feedback loop. Sessions 10 and 11 build on this foundation by showing how representations are created and adapted.

## 1. Learning mechanisms as architectural decisions (slides 3–5; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["What learning signal is available?"] --> B["Measured labels"]
 A --> C["Unlabeled observations"]
 A --> D["Sequential interaction and rewards"]
 B --> E["Supervised prediction"]
 C --> F["Clustering / representation learning"]
 C --> G["Self-supervised data-derived targets"]
 D --> H["Reinforcement learning"]
 E --> I["Validate downstream business outcomes"]
 F --> I
 G --> I
 H --> I
```

A learning mechanism determines where evidence comes from, what a training example is, when feedback arrives, what can be optimized and whether actions alter future observations. Choose it before choosing a particular algorithm.

| Property | Supervised | Unsupervised | Reinforcement |
|---|---|---|---|
| Signal | Labelled examples | Structure in unlabelled observations | Rewards and transitions from interactions |
| Tasks | Regression, classification | Clustering, association | Sequential action selection |
| Algorithms named in PPT | Linear regression, logistic regression, SVM, KNN | K-means, C-means, Apriori | Q-learning, SARSA |
| Examples | Risk evaluation, sales forecasting | Recommendation, anomaly detection | Driving, gaming, healthcare |

Regression predicts numerical quantities; classification predicts categories (often via probabilities). SVM = support vector machine; KNN = k-nearest neighbors; SARSA = state-action-reward-state-action. These expansions are supplemental. Reinforcement learning (RL) can also learn from recorded interaction data; no predefined data in the introductory table refers to the interactive setting, not a universal restriction. Recommendation and fraud systems can combine mechanisms.

## 2. Supervised learning as system design
**Running case [Supplement]:** You are building a fraud-detection service for a bank. When a payment request arrives, you must decide quickly whether to let it proceed. You know amount, device, merchant and previous behavior, but you do not yet know whether the payment is actually fraudulent. That fact may become known days later through a dispute or investigation. Training uses past transactions and their eventual outcomes; inference uses only information available at decision time. The next eight subsections solve different design problems in this same system.

### 2.1 Target variable and label generation (slides 7–8; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart LR
 A["Actual transaction"] --> B["Dispute / investigation"]
 B --> C{"Evidence sufficient?"}
 C -->|"Confirmed fraud"| D["Label 1"]
 C -->|"Confirmed legitimate"| E["Label 0"]
 C -->|"Unresolved"| F["Unknown: apply label policy"]
 D --> G["Training dataset"]
 E --> G
```

**Context and ask:** Before training a classifier, the team needs to create its training table. Should the column called Fraud contain the previous system's suspicion, a customer's dispute, or the final investigation outcome? These are different observations. A model learns the target we give it, not automatically the business concept we have in mind.

Illustrative training records (not original PPT data):

| Transaction | Amount | Model flagged? | Investigation outcome | Suitable confirmed fraud target |
|---|---:|---|---|---|
| T1 | ₹12,000 | Yes | Confirmed stolen card | 1 |
| T2 | ₹900 | Yes | Customer confirms purchase | 0 |
| T3 | ₹5,000 | Yes | Investigation pending | Unknown |
| T4 | ₹700 | No | Later confirmed fraud | 1 |

If we use the flag as the label, T2 becomes a false positive in training and T4 becomes a false negative. The model would learn to imitate the previous detector rather than predict actual fraud. If we turn unknown T3 into 0, we introduce another source of noise. Label policy therefore defines the event, evidence requirements, observation window and treatment of uncertainty. A target is the intended measured outcome; a label is one recorded observation of it.

A feature is an input used for prediction; a target is the outcome we want to predict; a label is the recorded value of that target. A real-world event and its recorded label are not necessarily identical.

- Fraud: actual event → investigation → confirmation → label.
- Search: intent → exposure → click/dwell (time spent)/query reformulation → relevance signal.
- Documents: document → human annotation → category.

**Question:** A transaction is flagged, but investigation is inconclusive. Should it become a fraud label? **Answer:** No automatic assignment. The three source outcomes are confirmed fraud, confirmed legitimate and unresolved/insufficient evidence. Treating unresolved as legitimate introduces label noise; treating flagged as fraud makes policy decisions look like facts. Define positive evidence, waiting window, handling unresolved cases, exclusions, and independence from previous decisions. A label may arrive too late for real-time action; prediction must precede confirmation. False declines can alienate existing customers. Do not confuse the information available at prediction time with later investigation evidence (supplement: using future evidence as a feature is leakage).

### 2.2 Prediction, decision and business outcomes (slides 9,12; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Transaction features"] --> B["Risk model: score 0.73"]
 B --> C["Decision policy"]
 C --> D["Approve"]
 C --> E["Authenticate"]
 C --> F["Review"]
 C --> G["Block"]
 D --> H["Measure loss, friction and operational cost"]
 E --> H
 F --> H
 G --> H
```

**Context:** We now have a defined fraud target and have trained a predictor. But the bank has an additional decision to make: should it interrupt the customer? A fraud probability and the bank's choice are not the same thing.

Suppose a ₹2,000 online purchase receives risk score 0.73. The customer might still be legitimate. Blocking prevents a possible loss but can also lose a sale, frustrate the customer or create a complaint. Authenticating adds friction but may provide more evidence. Reviewing uses staff capacity. Approving avoids friction but leaves risk. The decision policy compares these alternatives using costs and operational rules. The predictor is only one input.

**Question (PPT):** P(Fraud | transaction)=0.73. Does that mean the transaction must be blocked?

`transaction + context → prediction score → decision policy → action → business outcome`

Prediction estimates risk; decision selects approve/authenticate/review/block; business evaluation measures fraud loss, friction, operating cost and revenue. A probability is not an action. A model can improve ranking while sending 40% more transactions to manual review (PPT example). Model optimization and policy optimization are distinct problems; changing the policy need not retrain the predictor. Logistic regression is a typical probability estimator (supplement; instructor says regression generally).

### 2.3 Objective function (slide 10; PPT only, numeric detail not confirmed)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Policy A"] --> B["Missed fraud: ₹100,000"]
 A --> C["False declines: ₹50,000"]
 A --> D["Review: ₹10,000"]
 B --> E["Total ₹160,000"]
 C --> E
 D --> E
 F["Policy B"] --> G["Missed fraud: ₹80,000"]
 F --> H["False declines: ₹100,000"]
 F --> I["Review: ₹20,000"]
 G --> J["Total ₹200,000"]
 H --> J
 I --> J
```

**Context and ask:** Management wants to reduce fraud. An engineer proposes lowering the block threshold so that more suspicious payments are stopped. Before agreeing, ask whether the extra prevented losses exceed the extra costs imposed on legitimate customers and reviewers. This is why the slide introduces an objective function.

The false negative (FN) is a fraud we miss. The false positive (FP) is a legitimate transaction incorrectly classified as fraud; a false decline is specifically an incorrect blocking decision. The example below counts actual missed frauds, false declines and reviews, not merely predicted classes. A cost is a monetary consequence, whereas an objective is the quantity we choose to minimize. Constraints restrict the feasible policies even when a policy has a low calculated cost.

**Given:** missed fraud ₹10,000; false decline ₹500; manual review ₹50. **Ask:** Why can reducing missed fraud still harm business?

Expected total cost = fraud loss + false-decline cost + review cost + authentication cost. Constraints: review volume ≤ capacity, false-decline rate ≤ acceptable limit, fraud loss ≤ risk tolerance.

**Supplement worked example:** Policy A misses 10 frauds, wrongly blocks 100 legitimate transactions, reviews 200. Cost = 100,000 + 50,000 + 10,000 = ₹160,000. Policy B misses 8, wrongly blocks 200, reviews 400: 80,000 + 100,000 + 20,000 = ₹200,000. Authentication costs assumed equal or zero for comparison. B misses fewer frauds yet costs ₹40,000 more. Choose policy using total costs and constraints, not one model metric.

### 2.4 Class imbalance (slide 11; PPT only, numeric detail not confirmed)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["1,000,000 transactions"] --> B["995,000 legitimate"]
 A --> C["5,000 fraud"]
 B --> D["Predict legitimate: TN 995,000"]
 C --> E["Predict legitimate: FN 5,000"]
 D --> F["Accuracy 99.5%"]
 E --> F
 E --> G["Fraud recall 0%"]
```

**Context:** Imagine two fraud models compete for deployment. One claims 99.5% accuracy. The manager wants to know whether this impressive number means the bank is protected. Because fraud is rare, the majority class dominates the accuracy calculation.

Before solving, define the confusion matrix: TP = actual fraud predicted fraud; FN = actual fraud predicted legitimate; FP = legitimate predicted fraud; TN = legitimate predicted legitimate. The following slide asks us to evaluate the extreme baseline, not an actual trained model.

**Given:** 1,000,000 transactions, 5,000 fraud, 995,000 legitimate. **Ask:** Evaluate a predictor that always says legitimate.

TP=0, FN=5,000, FP=0, TN=995,000. Accuracy=(TP+TN)/1,000,000=99.5%; fraud recall=TP/(TP+FN)=0%; precision undefined because no positive predictions (some software reports zero). Despite high accuracy, no fraud is detected. Rare events may dominate business risk. Sampling, training objectives, thresholds and evaluation must reflect consequences. Confusion-matrix calculation is supplemental.

### 2.5 Calibration and changing thresholds (slide 13; taught; Q&A 18–21 min)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Same score near 0.80"] --> B["Model A: 40 of 100 confirmed fraud"]
 A --> C["Model B: 80 of 100 confirmed fraud"]
 B --> D["Overestimates risk in this score group"]
 C --> E["Approximately calibrated in this group"]
 E --> F["Decision policy uses calibrated risk"]
```

**Context and ask:** Two models can rank the same transactions from least risky to most risky, yet assign very different probabilities. If management wants to use a threshold of 0.8 to trigger a costly intervention, how can it know whether 0.8 really represents approximately 80% risk?

[Supplement] Suppose we collect comparable historical cases whose scores are near 0.8, and reliable outcomes become available. Model A scores 100 cases near 0.8 but only 40 are confirmed fraud. Model B scores another 100 comparable cases near 0.8 and 80 are confirmed fraud. Model A overestimates the event frequency in this score group; Model B is approximately calibrated there. This is a group-level property, not a guarantee for any one transaction. Test multiple score ranges, not just one. Calibration and discrimination are separate: a monotonic transformation of scores can preserve order while changing their numerical interpretation.

Calibration means that among comparable cases scored near 0.8, about 80% exhibit the defined outcome. Ranking quality is separate: a model can order risks correctly but assign unreliable probabilities. The slide contrasts Model A (0.80 not consistently 80%) and Model B (approximately 80%).

| Score (PPT) | Action |
|---|---|
| <0.20 | Approve |
| 0.20–0.60 | Authenticate |
| 0.60–0.85 | Review |
| >0.85 | Block |

**Worked policy example [Supplement]:** Suppose the same transaction keeps score 0.78. The regular policy reviews it, since the block threshold is 0.85. In a high-risk period management lowers the block threshold to 0.75; the same score now causes a block. The model weights, input and prediction have not changed. Only the decision policy has changed. Conversely, if review staffing decreases, management may need to adjust the policy based on cost and capacity, not simply retrain the predictor.

The slide overlaps at 0.60; implementation must explicitly define boundaries. The transcript also has a garbled block threshold; use slide >0.85, consistent with later Q&A. For the 0.73 case, review. For 0.50, authenticate (OTP or fingerprint example). During a high-risk seasonal period the block threshold may be lowered to around 0.75 without retraining the model. Thresholds reflect risk, staffing and customer economics. A score of 0.80 is not proof of fraud. Calibration must be evaluated using appropriate observed labels, which may themselves be selective.

**Transition:** Up to now we assumed the bank can observe reliable outcomes after decisions. What if its own fraud-prevention actions prevent it from collecting the very labels needed for future training? This is the central feedback problem.

### 2.6 Selective labels, policy-induced distribution and counterfactuals (slides 14–16; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Transaction risk score"] --> B["Approve"]
 A --> C["Block"]
 A --> D["Authenticate"]
 B --> E["Payment settles"]
 E --> F["Dispute / investigation"]
 F --> G["Confirmed label may become available"]
 C --> H["No settlement"]
 H --> I["Chargeback evidence unavailable"]
 D --> J["Pass or fail challenge"]
 J --> K["Not proof of fraud by itself"]
 G --> L["Future training data"]
 I -. "missing outcome under approval" .-> L
 K -. "requires evidence policy" .-> L
```

`Transaction → score → decision → customer response → investigation → label → future training`

**Detailed scenario [Supplement]:**

| Case | Risk | Action | What actually becomes observable? |
|---|---:|---|---|
| A | 0.30 | Approve | Payment settles; customer later disputes it; investigator may confirm fraud |
| B | 0.95 | Block | No settlement, hence no chargeback on that payment; actual intent may remain unknown |
| C | 0.55 | Authenticate | Customer passes or fails a challenge; failure does not by itself prove fraud |

The observed training dataset is selected through the decision process. High-risk blocked cases may lack evidence that low-risk approved cases have. If a future model is trained only on confirmed outcomes, the cases it sees may not represent all incoming payments. This is selective labeling. It differs from ordinary class imbalance: the issue is not just how many fraud examples exist, but which outcomes are observable and why.

A blocked transaction may never create the chargeback evidence an approved one would. The training data is policy-dependent. Do not label a case as fraud merely because it was blocked, or legitimate because it was approved.

**Why track policy version?** Suppose four transactions score .50, .70, .79, .90. With block rule >.80 only .90 is blocked; with >.65, .70, .79 and .90 are blocked. Three instead of one. Even if incoming traffic and model weights are identical, the distribution of cases allowed through has changed. A later fall in chargebacks may be caused by blocking, not improved model accuracy. A later training dataset has fewer observations of approved .70–.80 cases. Store input/context, score, model version, policy version, action, label evidence and delay to distinguish these possibilities.

**Question:** Model V1 remains unchanged but blocking changes from risk >0.80 to >0.65. What happens? For identical input scores, cases in (0.65,0.80] are newly blocked; fewer reach customers and different investigations/labels become observable. Review workload may rise depending on policy. If reviews reveal many legitimate blocks, managers may adjust threshold toward 0.70 or 0.75 (lecture example). Store model version, policy version, intervention and observed outcome together. Otherwise future training cannot distinguish outcome changes from policy changes.

**Counterfactual — why this is a separate problem:** For one transaction we can observe what happened under the action we took, but not simultaneously observe what would have happened under the action we did not take. For example, a blocked payment has zero realized payment loss. It might have been a genuine customer purchase or a stolen card. Both possibilities are consistent with zero loss after blocking. The unobserved outcome under approval is a counterfactual. We cannot establish it just by looking at the blocked outcome. Carefully controlled evaluation, risk-limited experiments and causal assumptions may help estimate effects across comparable cases, but do not reveal the missing individual outcome with certainty.

**Counterfactual question:** If a blocked transaction produced no loss, would approving it have caused loss? Unknown from that observation alone. Likewise, an approved legitimate transaction does not reveal the outcome under authentication. Historical observations show outcomes under actual actions, not all alternatives. Supplement: this is why causal evaluation or carefully governed experiments can be needed; absence of loss is not evidence of absence of fraud.

### 2.7 Search relevance and learning-to-rank (slides 17–18; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart LR
 A["Query"] --> B["Ranking policy"]
 B --> C["Position and exposure"]
 C --> D["Clicks"]
 D --> E["Observed feedback"]
 E --> F["Train ranking model"]
 F --> B
 C -. "position bias" .-> D
```

**New case:** The company operates an enterprise search engine. Unlike the fraud detector, it returns several candidate documents for a query. A user usually looks at the first few results, and the system records clicks. The team wants to turn those clicks into training examples. Ask: did the first document get clicked because it was more relevant or because the ranking system made it more visible?

[Supplement] Documents A and B are shown in positions 1 and 5. A receives 100 clicks from 1,000 impressions, B receives 20. Raw click counts suggest A is better, but B may have received far less actual attention. A click is observed behavior influenced by exposure, not an independent measurement of relevance. Controlled comparisons and explicit relevance judgments can help.

Query → ranked results → exposure → interaction. A click on rank 1 is not proof it is most relevant; position bias, title/snippet quality, brand familiarity and lack of visible alternatives affect behavior. Dwell and reformulation provide additional imperfect signals.

**Question:** A and B are both relevant, but users find A more useful. What is wrong with ranking B before A? Binary relevance can be correct for both while ordering is poor. Learning-to-rank optimizes comparative, positional utility. The lecture adds an example of repeated shopping results: a product already viewed or purchased may remain relevant but no longer useful. Context and novelty can matter. Do not equate click prediction with unbiased preference.

### 2.8 Human labels as measurements (slide 19; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Same query and document"] --> B["Reviewer 1: highly relevant"]
 A --> C["Reviewer 2: relevant"]
 A --> D["Reviewer 3: partially relevant"]
 B --> E["Record graded judgments and disagreement"]
 C --> E
 D --> E
 E --> F["Review rubric, intent and uncertainty"]
```

**Context:** To address biased click signals, the search team asks human reviewers to judge results. However, people may interpret the query differently. For example, a query for 'Java' could concern a programming language or an island. One reviewer may consider a programming tutorial highly relevant while another may think it misses the intent. The disagreement is evidence about ambiguity, not necessarily a careless annotator.

[Supplement] Use a rubric that defines relevance levels and intended query context, record each rating, investigate systematic disagreement and consider adjudication or graded labels. Do not force a binary yes/no target without considering the loss of information.

Three reviewers label one result highly relevant, relevant, partially relevant. Disagreement may reveal ambiguous intent, subjective judgment, guidelines or expertise. Capture uncertainty and disagreement instead of forcing binary truth. Train annotators with clear rubrics and evaluate consistency. Supplement: a graded label or distribution may preserve disagreement when appropriate.

## 3. Unsupervised and self-supervised learning (slides 20–30; taught)
**Transition to unlabeled learning:** The fraud case relied on measured outcomes. Now consider an organization with huge volumes of historical text and images but very few annotations. Hiring people to label everything for each possible task is costly. The new problem is learning useful structure from the inputs themselves.

### 3.1 Labels as bottleneck and reusable representations

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Millions of raw documents"] --> B["Shared encoder"]
 B --> C["Reusable representations"]
 C --> D["Classification"]
 C --> E["Semantic retrieval"]
 C --> F["Duplicate detection"]
 C --> G["Question answering with suitable downstream model"]
```

PPT example: 10 million documents, 500,000 technical reports, millions of emails, contracts/policies. Transcript sounds like 5 million reports; retain PPT figure and flag discrepancy. Only a fraction can be labelled. Instead of building every model from scratch, learn reusable structure.

`Document → classifier → document type` versus `Document → general representation → retrieval / classification / clustering / duplicate detection / QA / recommendation`.

**Worked design comparison [Supplement]:** Suppose the enterprise needs document classification, duplicate detection and question answering. A task-specific design builds three independent pipelines, each repeatedly processing raw documents and collecting task-specific supervision. A representation-oriented design first encodes each document into reusable features, then uses different downstream components: classifier for category, similarity search for duplicates, retrieval and answer generation for QA. The benefits are reuse and lower repeated feature-extraction cost, not a guarantee that one vector can answer every question. If the embedding discards dates or legal negation, downstream tasks requiring those details may fail.

The professor's off-slide image example: a dog in a park with a woman throwing a Frisbee, possibly a child and trees. Dog classification needs object identity; captioning needs objects, actions and relationships; generation has other needs. A reusable representation must preserve features needed by intended tasks. Storing raw data and storing learned representations are distinct (supplement); one representation is not guaranteed to support every task.

### 3.2 Self-supervised signals and transfer (slides 23–24)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["The customer paid the invoice"] --> B["Hide the token: invoice"]
 B --> C["Input: The customer paid the MASK"]
 A --> D["Target: invoice"]
 C --> E["Predict hidden token"]
 D --> F["Compare prediction with target"]
 E --> F
 F --> G["Update representation model"]
 G --> H["Adapt and validate on downstream task"]
```

**Context and ask:** We do not have a human label for every sentence, but the sentence itself contains information we can turn into a target. How can we manufacture a learning task without manually classifying it?

[Supplement] Raw sentence: 'The customer paid the invoice.' Hide 'invoice' and train a model to predict it from the surrounding words. The target was already in the raw sentence. The model must learn statistical relationships between words to solve many such tasks. With images, hide a patch and predict/reconstruct the missing content; with sequential observations, predict a later observation from earlier ones. The artificial task is called pretraining when it is used before adapting to a downstream task.

Self-supervised learning creates targets from data itself: predict missing/future tokens from context, recover missing image structure, predict future observations from past sequence. No manual label for every example. Unlike generic unsupervised discovery, there is a constructed predictive training task.

**Supplement example:** “The dog chased the [MASK]” with original token “ball”: input is masked sentence, target is ball. Repeating over many sentences encourages context-sensitive representations. This is illustrative, not professor code. The instructor's masked-person example illustrates partial information, not a guarantee of identity recovery.

**Why pretraining is not the final solution:** A model that can predict text accurately may learn language patterns, but a legal department requires reliable clause retrieval and obligation extraction. General language ability is an intermediate capability, not proof of accurate legal analysis. Domain adaptation exposes the system to domain-specific language; task-specific supervision teaches the desired output when necessary; held-out evaluation tests actual business performance. Session 11 develops the adaptation choices.

Pretraining on billions of tokens encourages general language understanding; downstream enterprise tasks include contract clause retrieval, legal obligation extraction, similarity and risk classification. General representation → domain adaptation → task-specific learning. Ask what transfers naturally, needs adaptation, or needs task-specific labels. A pretrained model does not guarantee safe or suitable downstream answers; access and output controls remain necessary (lecture password example).

### 3.3 Embeddings, similarity, fusion (slide 25 and off-slide discussion)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Document A"] --> E1["Encoder"]
 B["Document B"] --> E2["Same compatible encoder"]
 E1 --> V1["Vector A"]
 E2 --> V2["Vector B"]
 V1 --> S["Cosine similarity"]
 V2 --> S
 S --> R["Task-specific interpretation and validation"]
```

**Context:** A computer cannot directly compute a useful geometric distance between two raw paragraphs. We need a common numerical representation that captures relationships relevant to the task. An encoder maps a document to a vector; the vector is an embedding, and the space containing vectors of that representation is the embedding space.

Think of an illustrative two-dimensional map in which one coordinate represents evidence of finance-related language and another technical language. Similar documents may appear nearby. Real learned dimensions usually do not have clean human names, but the example explains why vectors allow mathematical comparison. A vector is not simply the original text in compressed form: it preserves information emphasized by the learning objective.

An embedding is a numerical vector representing an input; embedding space is the space of these vectors. The learned geometry reflects corpus and objective, so technical concepts, templates or language may dominate similarity rather than universal meaning. Structured data already has columns; text/images need feature extraction. The professor mentions cosine similarity, concatenation and projection, including TensorFlow, but no exact implementation is supplied.

**Why cosine rather than only Euclidean distance?** Documents may have similar direction but different vector magnitude. A=(1,2) and B=(2,4) point in the same direction; their Euclidean distance is sqrt(5), but cosine similarity is 1. Cosine is useful when direction captures the relation of interest. If magnitude itself is meaningful, cosine may discard useful information. Choose the metric based on the representation and task.

**Supplement worked question:** Compare A=(1,2), B=(2,4), C=(2,−1) using cosine similarity. Formula cos(A,B)=(A·B)/(||A|| ||B||). A·B=10; norms √5 and √20; cosine=1. A·C=0 so cosine=0. Same direction gives 1, orthogonal gives 0, opposite gives −1; zero-vector cosine is undefined. Equal vector lengths and compatible spaces are required. English and French documents are not necessarily comparable merely because vectors have equal lengths: use aligned multilingual embeddings or learned projection. Concatenation [A;B] preserves both sets of features (length sum); addition requires same dimension and compatible semantics. Projection maps to a target dimension; equal dimension alone does not establish semantic alignment.

**Transition:** Once we have numerical vectors, can we automatically discover groups without knowing their category labels? Clustering groups observations based on a chosen notion of similarity. The next issue is whether those groups match the business categories we actually need.

### 3.4 Clustering, business meaning and stability (slides 26–27; Q&A 54–61 min)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Points: 1,2,3,9,10,11"] --> B["Initial centroids: 1 and 9"]
 B --> C["Assign nearest centroid"]
 C --> D["Groups: 1,2,3 and 9,10,11"]
 D --> E["Update means: 2 and 10"]
 E --> F{"Membership stable?"}
 F -->|"No"| C
 F -->|"Yes"| G["SSE = 4"]
 G --> H["Validate business usefulness"]
```

**Question:** Five document clusters were expected to mean contracts, invoices, policies, reports, emails, but instead correspond to department/style/template/language/author. Is the model necessarily wrong? No. It may discover statistical structure that lacks intended business meaning. Pipeline: discovered structure → semantic interpretation → validation → operational use.

**Illustrative example:** The legal team wants contracts, invoices and policies to be routed to different processing teams. The clustering model instead groups all documents written in French together and all English documents together, because language strongly influences the embeddings. That can be excellent clustering geometrically but useless for the requested routing. Examine representative documents, assign tentative meanings, validate against a small reviewed set and measure downstream routing quality.

Good compact clustering seeks small within-cluster distance and large between-cluster separation. The professor explains that 10 technical clusters may be impractical when only 3 policies can be managed; business needs influence K. However (supplement), validate whether three clusters retain useful structure rather than choosing solely by policy count. Cluster shape may be non-spherical or overlapping. The exact screen-shared diagrams are not in the transcript.

**K-means prerequisites:** K is the requested number of groups; a centroid is the arithmetic mean of points assigned to a group. Distance in one dimension is absolute difference; in multiple dimensions ordinary K-means uses squared Euclidean distance. We alternate between assigning points to centroids and updating centroid positions. Why? Assignment reduces distance for fixed centers, and updating each mean reduces squared distance for fixed membership. Initialization matters; convergence is not a guarantee of globally optimal clustering.

**Supplement: K-means dry run.** Given points 1,2,3,9,10,11; K=2; initial centroids 1 and 9. Assign each to nearest centroid: {1,2,3}, {9,10,11}. Update means to 2 and 10. Reassign: unchanged; stop. Objective is sum of squared distances to assigned centroids: 1+0+1+1+0+1=4. General algorithm: initialize K centroids; alternate nearest-centroid assignment and mean update until stable or iteration limit. Complexity approximately O(nKdI) for n points, dimension d, I iterations. This is supplementary, not the professor's exact algorithm. Empty clusters require an implementation policy. K-means favors compact centroid-based clusters; nested rings or curved groups may require other methods. C-means is named but not developed; confirm whether fuzzy C-means is intended before treating it as taught.

**Detailed stability scenario [Supplement]:** Last month a cluster contained documents A,B,C,D; this month cluster IDs have changed and one group contains A,B,C,E. Do not assume a new cluster ID means a new business category. Compare actual membership: intersection A,B,C (3), union A,B,C,D,E (5), Jaccard similarity 3/5=.60. This is one supplementary measure of membership stability. Investigate whether changed membership reflects genuine new business structure or random initialization. The professor's point is that clusters must support stable operational actions, not merely attractive plots.

Stability: changed data, representation, random initialization, hyperparameters or genuine new structure may change results. With fixed-K K-means, the requested number cannot spontaneously change from 5 to 6; a changed K or adaptive selection is needed (supplement clarification). Assess cluster stability across runs, membership consistency, semantic coherence and business usefulness, accounting for arbitrary cluster IDs. Changing K can split or merge previous groups.

### 3.5 Cloud monitoring and downstream contract (slides 28–30; taught concept, detailed context list from PPT)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["CPU, latency, errors, traffic"] --> B["Contextual normal-behavior model"]
 B --> C["Anomaly score"]
 C --> D["Alert prioritization"]
 D --> E["SRE checks deployment, SLO and impact"]
 E --> F{"Incident confirmed?"}
 F -->|"Yes"| G["Incident response"]
 F -->|"No"| H["Monitor or adjust context"]
```

**Context:** Imagine an API platform monitoring team receives millions of metrics every day. It cannot manually review every timestamp. An unsupervised anomaly detector learns the usual pattern and reports unusual observations. The team must still decide whether an incident exists.

[Supplement] Two observations both have 90% CPU. At 2 p.m. during a scheduled batch, latency is normal and error rate is low. At 3 a.m. an idle service has 90% CPU, rising latency and errors. The first may be a healthy planned workload, the second merits investigation. The numeric reading alone is insufficient; the operational context changes its meaning.

Inputs: CPU, memory, latency, request rate, error rate, network traffic. Anomaly detector learns usual patterns and flags deviations. Anomaly ≠ incident. Planned deployments, campaigns and new workloads may cause legitimate unusual behavior. The operational layer investigates and decides severity.

**Question (PPT):** Is 90% CPU a failure? During a scheduled batch it may be expected; for a low-traffic service at 3 a.m. it may be abnormal. Condition on time, service, deployment state, traffic, seasonality and dependency state.

Downstream contract: what output enables, consumer, action, useful signal, uncertainty handling. Examples: embedding → retrieval → candidates → human review; anomaly score → prioritization → SRE investigation (site reliability engineering). Supplement: an API gateway traffic spike should be correlated with latency, errors and rollout context before declaring an incident.

## 4. Reinforcement learning (slides 31–40)
**Transition:** Fraud detection and document clustering primarily produce a prediction or representation at a point in time. In a warehouse, actions alter the future environment. The robot can move now, but its choice affects its battery, location and congestion later. We must evaluate a sequence of actions, not just whether one prediction is correct.

### 4.1 Sequential decisions (32; taught)

**Visual walkthrough [Supplement]**

```mermaid
flowchart LR
 S["State at time t"] --> P["Policy selects action"]
 P --> E["Environment"]
 E --> R["Reward"]
 E --> N["Next state"]
 N --> P
 R -. "learning feedback" .-> P
```

`State_t → Action_t → State_(t+1)`; action influences future environment. Unlike a one-step prediction, choose actions considering future consequences. Agent = decision maker, environment = system acted on, state = available description, action = choice, reward = scalar feedback, policy = rule mapping states to actions or action probabilities (supplement definitions). Goal is cumulative reward, not necessarily immediate reward. A supervised classifier can output multiple class probabilities; the true RL distinction is sequential consequences, not simply number of possible outputs.

### 4.2 Warehouse robot state (33; taught)
**Context and ask:** Robot A is assigned to collect a parcel. Two routes are open, one short and one long. If the state only says 'current location', the agent cannot distinguish between a fully charged robot and one nearly out of power. It may choose the same route in both situations. A state representation is the information supplied to the policy when choosing an action. It need not contain every sensor value, but should capture information required for good decisions.

Location, remaining orders, battery, nearby robots, aisle congestion, task, obstacles. A free route is not viable if battery is insufficient. Omitting congestion prevents direct reasoning about congestion from state; future demand omissions can encourage locally efficient but globally poor decisions. Representation is inductive bias because it controls information available to the policy.

### 4.3 Reward engineering (34; taught concept; exact numbers PPT)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["One completed order"] --> X["Route X: 5 travel units, collision"]
 A --> Y["Route Y: 30 travel units, safe"]
 X --> B["Scheme A: −15"]
 Y --> C["Scheme A: −20"]
 X --> D["Scheme B: −90.5"]
 Y --> E["Scheme B: +7"]
 B --> F["Scheme A favors unsafe X"]
 C --> F
 D --> G["Scheme B favors safe Y"]
 E --> G
```

**Why reward design matters:** A warehouse manager wants deliveries completed efficiently without accidents. The robot needs a quantitative learning signal. If completion earns positive reward and movement costs negative reward, it has an incentive to deliver with less travel. Collision penalties express safety preferences, but a poorly balanced reward can make risky shortcuts appear attractive.

[Supplement] Compare route X (5 travel units, one collision, one delivery) against route Y (30 travel units, no collision, one delivery). Under scheme A, X=10−5−20=−15; Y=10−30=−20. Maximizing reward favors X even though it collides. Under scheme B, X=10−0.5−100=−90.5; Y=10−3=7, so Y wins. This illustrates how changing reward coefficients changes the preferred policy. Explicit safety constraints should still rule out collisions rather than relying on penalties alone.

Reward A: +10 completion, −1 per travel unit, −20 collision. Reward B: +10 completion, −0.1 travel, −100 collision. **Supplement question:** Compare a 4-unit collision route to an 8-unit safe route, each completing one order. A: 10−4−20=−14 vs 10−8=2. B: 10−0.4−100=−90.4 vs 10−0.8=9.2. Both favor safe route here; B places greater emphasis on collision avoidance. These are undiscounted sums assuming additive reward. A penalty is not a guarantee of safety; constraints are separate. Reward design encodes business values.

### 4.4 Reward hacking and credit assignment (35–36; PPT only, not confirmed in lecture)
**Context:** The manager chooses average delivery time as a success metric. The robot discovers that delivering only easy orders quickly makes the average look excellent while difficult orders wait indefinitely. It has optimized the specified metric without satisfying the real fulfillment goal. This is reward hacking or specification gaming. Add constraints such as maximum waiting time and monitor tail latency and unserved orders. Credit assignment is a different problem: if a traffic jam occurs 15 steps later, which earlier action contributed? Delayed feedback makes this harder than immediate classification labels.

Rewarding average delivery time may encourage prioritizing short orders, starving difficult orders, congestion or neglect of low-volume locations. The learner optimizes the supplied metric, not implicit intent. Redesign reward, constraints, monitoring and scenarios. Credit assignment: an earlier routing choice may cause congestion 15 steps later; the system needs to attribute delayed outcomes to earlier actions. Supplement: discounted return G_t=Σ_(k≥0) γ^k r_(t+k+1), with 0≤γ≤1 (finite horizon or appropriate convergence). It values future outcomes; it is not by itself a full credit-assignment algorithm.

### 4.5 Exploration vs exploitation (37; taught, Q&A ~72 min)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Choose next route"] --> B["Exploit known route A: 10 min"]
 A --> C["Explore alternative B"]
 C --> D["May be faster or worse"]
 D --> E["Update knowledge from feedback"]
 E --> A
 C -. "use safe simulation / approved actions" .-> F["Safety constraints"]
```

**Context and worked example [Supplement]:** A robot knows Route A typically completes a delivery in 10 minutes. Route B has not been tested. Always choosing A provides predictable service but may miss a better route. Trying B might reveal an 8-minute path, or a blocked aisle. Exploration obtains information at a cost; exploitation uses current knowledge. In a simulation we can test many routes safely; in production, use approved actions, limited trials and safety checks. If epsilon=0.1 in an epsilon-greedy policy, about 10% of action selections use random exploration (which may itself choose the greedy action); the rest select the current best action. This is a supplementary algorithm, not a lecture derivation.

Exploitation uses known good actions; exploration tries alternatives for potentially better policies. Professor's travel analogy: flight/train/bus choices differ by cost and situation. A near-optimal option may suffice. In physical environments exploration has real cost; use simulation, safe action spaces, policy constraints, offline training and human approval (PPT). Supplement: epsilon-greedy selects a random action with probability ε and a greedy action otherwise; not taught as an algorithm in this transcript.

### 4.6 Offline RL, counterfactuals, safety (38–40; PPT only)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Historical state, action, reward, next-state logs"] --> B["Offline policy learning"]
 B --> C["Candidate policy"]
 C --> D["Check support, uncertainty and safety"]
 D --> E["Simulation / controlled evaluation"]
 E --> F["Approved deployment only"]
```

**Context:** Suppose a warehouse has historical logs from its current routing policy, but management cannot allow experimental robots to move freely. Offline RL attempts to learn from recorded interactions instead. Each record contains state, selected action, reward and next state. The limitation resembles selective labels: actions not taken have no observed outcomes. A model might assign an unrealistically high value to an unfamiliar route. Constrain learning to supported behavior, validate in simulation and use safety rules. A historical log alone does not prove that an untested action is safe.

Offline RL learns from historical (state, action, reward, next state) tuples without live experimentation. If S→A yields reward 10, that does not establish reward of B at S. Rare/unobserved actions can cause extrapolation error, unsupported actions and distribution shift. Use comparable evidence; do not assume alternatives are good. Safety constraints for warehouse: collision avoidance, battery, restricted zones; for traffic: pedestrian safety, minimum signal timing, emergency access. Architecture: state estimation → policy → constraint layer → action → environment. Optimize subject to constraints, not merely penalties.

## 5. Hybrid learning systems (41–45; PPT only as section)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Sensor data"] --> B["Self-supervised representation"]
 B --> C["Supervised perception"]
 C --> D["Trajectory prediction"]
 D --> E["Sequential planning"]
 E --> F{"Explicit safety constraints"}
 F -->|"Allowed"| G["Action"]
 F -->|"Rejected"| E
```

**Context and ask:** Can one learning mechanism solve every task in an autonomous driving system? No. Detecting pedestrians requires perception, estimating another vehicle's future path requires prediction, choosing movements requires sequential planning, and obeying a speed limit requires an explicit rule. A hybrid system assigns the appropriate mechanism to each responsibility, then engineers their interfaces. If perception is wrong, even an excellent planner can act on a false state. Safety checks must therefore consider uncertainty, not only the average accuracy of individual components.

Autonomous driving combines self-supervised visual representation, supervised object/lane detection, trajectory prediction, sequential planning and explicit safety rules. Learned perception/prediction/planning plus constraints on speed, collision, maneuvers and traffic rules. Not every requirement should be learned. Human preference feedback: prompt → responses A/B → preference. Both may be correct but differ in clarity, structure, utility, safety or alignment. Evaluators differ in expertise, interpretation, risk tolerance, instructions and culture. Engineer selection, rubrics, calibration, agreement, sampling and quality control. Human feedback is another measurement process, not automatic ground truth.

## 6. System-level inductive bias (46–53; PPT only as section)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Data composition"] --> G["System behavior and generalization"]
 B["Representation"] --> G
 C["Architecture"] --> G
 D["Objective"] --> G
 E["Constraints"] --> G
 F["Feedback policy"] --> G
```

**Context:** Imagine two models fit all available training data equally well. Which one should we trust on observations never seen before? Learning always requires assumptions about which patterns will continue. Inductive bias is that preference or prior structure. It is not automatically discrimination or error.

[Supplement] Observations at x=1 and x=2 have y=2 and y=4. Both y=2x and a more complex curve y=2x+(x−1)(x−2) fit the two observations. At x=3 they predict 6 and 8 respectively. Choosing the simpler linear rule expresses a bias toward simplicity. It may generalize well if the underlying process is linear, but fail if curvature is genuine. This explains why architecture and objective choices affect generalization even when training error is identical.

Inductive bias is the assumptions/preferences that let learning generalize beyond observed data. Enters through examples seen (data), retained features (representation), relationships modeled (architecture), rewarded solutions (objective), permitted solutions (constraints), and observable outcomes (feedback). It is not necessarily harmful bias.

- Spatial: nearby pixels form local patterns, edges→shapes→objects. CNNs (convolutional neural networks) exploit locality, reducing search space/data needs when assumptions fit.
- Temporal: traffic has hourly/daily/weekly/seasonal and delayed effects; order and distance in time matter. Treating observations independently discards structure.
- Graph: customer→account→transaction or employee→team→project; connectivity may provide predictive information beyond attributes.
- Objective: among equally fitting models prefer smooth trajectories if continuity is expected; other preferences include sparsity, robustness, fairness, constraint satisfaction and risk sensitivity.
- Constraints: limit maximum allocation, minimum service, regulation, fairness and capacity, restricting feasible solutions.
- Data composition: technical manuals versus legal contracts yield different representations even with identical architecture. Training distribution→representation→downstream behavior.

**Supplement example:** Two equally accurate traffic forecasts differ in volatility; a smoothness penalty favors the less erratic one, but could suppress genuine abrupt spikes. Inductive bias helps only when assumptions match the task.

## 7. Failure modes and closed loops (54–58; PPT only as section)

**Visual walkthrough [Supplement]**

```mermaid
flowchart LR
 A["Model"] --> B["Environment / decisions"]
 B --> C["Behavior"]
 C --> D["Observed data"]
 D --> A
 C --> E["Business outcomes"]
```

**Context:** The team reports that the AI model passed its offline accuracy test, but customers complain and operational costs rise. How can both statements be true? Model correctness refers to whether the model meets its defined predictive task; system correctness concerns the entire deployed workflow and its business/safety outcomes. The model can be right about an anomaly while the incident policy is wrong. The model can rank products by predicted click likelihood while the system harms conversion.

A statistically correct anomaly can become a wrong operational incident because translation from score to meaning to action fails. Evaluate model and system correctness separately.

**Worked feedback example [Supplement]:** An initially popular item is ranked first, receives more exposure and clicks, and produces more positive training signals. Retraining increases its ranking advantage. Less exposed items never receive comparable evidence. This is a closed loop, not independent sampling. To investigate, record exposure, ranking policy and downstream outcomes, and evaluate under controlled comparisons. Drift may come from changed inputs, changed relationship between inputs and outcomes, a new model version or a changed policy; the remedy differs.

Search feedback loop: ranking→exposure→click→training signal→higher relevance→more exposure. Model→environment→behavior→data→model. IID (independent and identically distributed) assumptions become less realistic when decisions affect observations.

| Drift (PPT terminology) | Meaning | Example |
|---|---|---|
| Model | Parameters/version change | Deploy V2 |
| Data | Input distribution changes | New traffic mix |
| Concept | Input–outcome relationship changes | New fraud behavior |
| Policy | Decision rules change | Threshold 0.80→0.65 |

Terminology note: model drift has other meanings in industry; retain the course definition for exams. Closed-loop control: environment→observation→model→decision→action→changed environment→new observations. Requires exploration, feedback measurement, versioning, counterfactual evaluation, constraints and monitoring.

## 8. Practical design framework (59–61; PPT only)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Outcome and learning signal"] --> B["Feedback delay and decision influence"]
 B --> C["Counterfactual availability and constraints"]
 C --> D["Evaluation unit"]
 D --> E["Select mechanism and training workflow"]
 E --> F["Validate and deploy"]
 F --> G["Monitor outcomes and feedback"]
 G --> A
```

**Capstone problem [Supplement]:** Design a fraud prevention system using the concepts from the entire lecture. Do not start by choosing Random Forest or a neural network. First define the business outcome (reduce net fraud and friction), training signal (confirmed fraud, with unresolved cases marked), feedback delay (disputes arrive later), decision influence (blocking changes observed outcomes), counterfactual availability (approval outcome unknown for blocked cases), constraints (risk tolerance, review capacity, acceptable false declines), and evaluation unit (prediction quality plus actual policy costs and customer impact). Then select a supervised risk estimator, calibrated scores, separate decision policy, monitoring and feedback collection. This illustrates why the learning mechanism is an architecture decision rather than simply an algorithm name.

Before choosing algorithm specify: real-world outcome; learning signal; feedback delay; decision influence on future observations; counterfactual availability; unacceptable behavior/constraints; evaluation unit (predictions, decisions or business results). Then choose supervised, unsupervised, RL or hybrid.

Training pipeline: learning objective → training/interaction data → training workflow → experimentation → hyperparameter optimization → candidate models → validation → selection → deployment. Next session moves toward engineering reproducible training at scale.

## 9. Exam practice (supplement, based on course emphasis)
Attempt each full question before reading its answer in the corresponding section. A strong answer establishes the situation, states the design issue, explains the mechanism and ends with an operational consequence.

1. Why is a target a design decision? Explain measurement chain and label noise using fraud.

• Target as a Design Decision: Nature does not hand you a pure "truth" column; you must choose a measurable proxy that aligns with business goals (e.g., predicting chargebacks within 60 days vs. manual analyst blocks). Choosing the wrong proxy optimizes the wrong behavior.
• Measurement Chain: In fraud, ground truth relies on a delayed, imperfect pipeline: Transaction occurs \(\rightarrow \) Customer notices statement \(\rightarrow \) Customer files dispute \(\rightarrow \) Bank investigates \(\rightarrow \) Chargeback logged.
• Label Noise: Because of this chain, labels suffer from false negatives (unreported "friendly fraud" or delayed chargebacks beyond the observation window) and false positives (legitimate buyers who wrongly file a chargeback out of buyer's remorse).

2. Distinguish prediction, policy and business outcome; explain calibration and seasonal threshold changes.

• Prediction vs. Policy vs. Outcome:
	• Prediction: The model's raw probability estimate (e.g., \(P(\text{Fraud}) = 0.72\)).
	• Policy: The decision rule mapping scores to actions (e.g., if score > 0.80, block; if 0.50–0.80, trigger 2FA).
	• Business Outcome: The real-world financial and user impact (e.g., net fraud dollars saved minus lost sales from angry legitimate customers).
• Calibration: Ensuring predicted probabilities match real-world frequencies (if 100 transactions get a score of 0.20, ~20 should actually be fraud). Calibration allows policies to compute expected financial loss directly.
• Seasonal Threshold Changes: During peak shopping events (like Black Friday or Diwali sales), transaction volume surges and the cost of blocking a valid buyer (false positive) spikes, while analyst review capacity stays fixed. Teams raise the blocking threshold temporarily to protect conversion rates and prevent review queues from overflowing.

3. Explain why 99.5% accuracy can fail in fraud detection. Work confusion matrix and recall.

• Why Accuracy Fails: In heavily imbalanced datasets, a trivial baseline that predicts the majority class every time achieves high accuracy while failing completely at the core task.
• Worked Example (1,000,000 transactions: 5,000 fraud, 995,000 legitimate; model always predicts "legitimate"):

	Actual: Fraud	Actual: Legitimate
Predicted: Fraud	TP = 0	FP = 0
Predicted: Legitimate	FN = 5,000	TN = 995,000

• Metrics:
	• \(\text{Accuracy} = \frac{\text{TP} + \text{TN}}{\text{Total}} = \frac{0 + 995,000}{1,000,000} = 99.5\%\)
	• \(\text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}} = \frac{0}{0 + 5,000} = 0\%\) (Zero fraud caught; 100% of fraud risk remains).

4. Explain selective labels, policy-induced distribution and counterfactuals with a blocked transaction.

• Selective Labels: You only observe the true outcome (chargeback or legitimate) for transactions the policy allowed through. When a model blocks a transaction, you never learn whether it would have been legitimate.
• Policy-Induced Distribution: Training data only contains transactions that survived past versions of your rules/models, creating a blind spot where historical blocks are either excluded or falsely assumed to be fraud.
• Counterfactuals: Asking "What would have happened if we had approved this blocked transaction?" To estimate counterfactuals safely, systems use controlled exploration—allowing a small, random fraction of borderline risky transactions through (or applying step-up authentication) to gather unbiased ground truth.

5. Why are clicks not pure relevance labels? Contrast classification with ranking and human disagreement.

• Why Clicks Are Impure: Clicks reflect position bias (users click top results regardless of quality), presentation bias (clickbait titles), and user intent quirks—not true satisfaction or relevance.
• Classification vs. Ranking:
	• Classification predicts an absolute probability of a click/label per item independently (\(P(\text{relevant})\)).
	• Ranking optimizes relative ordering among candidates for a specific query (e.g., pairwise or listwise loss), ensuring the best item appears above good items.
• Human Disagreement: Relevance is subjective; different annotators (or users) interpret ambiguous queries differently. Treating noisy human labels as absolute binary truth forces models to overfit annotator quirks rather than capturing uncertainty.

6. Compare task-specific and representation-oriented architecture; explain self-supervised pretraining and downstream adaptation.


Dimension	Task-Specific Architecture	Representation-Oriented Architecture
Design	Built and trained end-to-end from scratch for one narrow label.	Separates general feature learning from the final task head.
Data Need	Requires massive labeled datasets for every new task.	Leverages massive unlabeled data; needs minimal labels per task.
Reusability	Low; cannot easily transfer to new problems.	High; one backbone powers search, fraud, and recommendations.

• Self-Supervised Pretraining: Training a backbone model on raw unlabeled data using pretext tasks (e.g., predicting masked tokens or next events in a sequence) so it learns deep structural patterns.
• Downstream Adaptation: Taking those pretrained embeddings and adapting them to specific tasks via fine-tuning (updating weights on labeled task data), linear probing (training a lightweight head on frozen embeddings), or prompting/in-context learning.

7. Compute cosine similarity for A=(1,2), B=(2,4); explain limitations.

• Calculation:
\(\text{Cosine\ Similarity}(A,B)=\frac{A\cdot B}{\|{}A\|{}\|{}B\|{}}=\frac{(1)(2)+(2)(4)}{\sqrt{1^{2}+2^{2}}\sqrt{2^{2}+4^{2}}}=\frac{2+8}{\sqrt{5}\sqrt{20}}=\frac{10}{\sqrt{100}}=\frac{10}{10}=\mathbf{1.0}\)
• Limitations: Cosine similarity ignores vector magnitude (scale). In domains where volume matters—such as a user making 1 transaction vs. 1,000 transactions, or a server receiving 10 requests vs. 10,000 requests—cosine treats them as identical if their feature ratios match, discarding critical risk or intensity signals.

8. Why might 10 clusters be less useful than 3? Discuss intra/inter-cluster distances, stability and policy capacity.

• Intra- vs. Inter-Cluster Distances: Adding clusters always reduces intra-cluster distance (points are tighter around centroids), but if inter-cluster distance shrinks too much, you are arbitrarily slicing a single natural group into noisy sub-fragments.
• Stability: More clusters are sensitive to random initialization and minor data drift; customer or traffic segments may reshuffle every time you retrain.
• Policy Capacity: Operational teams cannot design, monitor, and maintain 10 distinct treatments or marketing/risk rules. Three stable, well-separated clusters (e.g., Low Risk, Needs 2FA, High Risk) map cleanly to actionable operational capacity.

9. Why does 90% CPU not always mean an incident? Explain contextual detection and downstream contract.

• Context Matters: A static threshold (CPU > 90%) fires false alarms during expected events like scheduled nightly batch jobs, database backups, or normal traffic peaks—whereas 90% CPU at 3:00 AM with rising error rates indicates a real outage.
• Contextual Detection: Evaluates metrics relative to time of day, seasonality, workload type, and correlated signals (latency, memory, request rate) rather than in isolation.
• Downstream Contract: An anomaly detector must match the actionability and capacity of the receiving system. If alerts page an on-call engineer, the contract demands high precision and clear root-cause context; if alerts trigger automated horizontal scaling, lower precision is acceptable.

10. Distinguish state, action, reward and policy; explain reward hacking, exploration and delayed credit.

• Core RL Components:
	• State (\(S\)): Current snapshot of the environment (e.g., user session history and cart value).
	• Action (\(A\)): Choice made by the agent (e.g., approve, block, or request 2FA).
	• Reward (\(R\)): Scalar feedback signal measuring immediate desirability (e.g., \(+10\) for valid sale, \(-100\) for chargeback).
	• Policy (\(\pi \)): Strategy mapping states to actions (\(\pi(a\vert{}s)\)) to maximize cumulative long-term reward.
• Key Challenges:
	• Reward Hacking: The agent exploits loopholes in a poorly specified reward function (e.g., blocking all transactions to achieve zero chargebacks, destroying revenue).
	• Exploration vs. Exploitation: Balancing using known good actions (exploitation) with testing uncertain actions (exploration) to discover better policies and avoid selective-label traps.
	• Delayed Credit Assignment: Determining which earlier action caused an outcome that arrives weeks later (e.g., a chargeback arriving 45 days after an approval).

11. Explain six sources of inductive bias and distinguish spatial, temporal and graph assumptions.

• Six Sources of Inductive Bias (assumptions built into a learning system that guide generalization beyond training data):
	1. Model Architecture: Structural constraints (e.g., convolutions, recurrence, attention).
	2. Data Representation / Features: How raw inputs are encoded (e.g., log-transforms, embeddings, domain ratios).
	3. Loss Function / Objective: What errors are penalized most (e.g., asymmetric cost-sensitive loss vs. MSE).
	4. Regularization: Penalties on complexity (e.g., L1/L2 weight decay, dropout, early stopping).
	5. Optimization Algorithm: Implicit preferences of the solver (e.g., SGD finding flatter minima).
	6. Data Augmentation / Sampling: Invariances enforced via synthetic transformations or class rebalancing.
• Spatial vs. Temporal vs. Graph Assumptions:
	• Spatial (CNNs): Assumes locality and translation invariance—nearby pixels/grid cells are strongly related, and patterns mean the same thing regardless of position.
	• Temporal (RNNs / Transformers / TCNs): Assumes sequential order and causality—recent past events influence future states, and order matters.
	• Graph (GNNs): Assumes relational homophily and message passing—entities connected by edges (e.g., shared device IDs or IP addresses in a fraud ring) share properties regardless of arbitrary node ordering.

12. Apply the seven-question framework to a fraud or cloud system.

Applying the end-to-end ML system design framework to a Real-Time Payment Fraud Detection System:
1. What is the decision & business outcome?
	• Decision: Approve, challenge (2FA), or block a payment at checkout in \(<50\text{ms}\).
	• Outcome: Maximize net profit (approved legitimate volume minus chargeback losses and customer friction).
2. What is the target & measurement chain?
	• Target: Binary chargeback indicator observed over a 60-day maturation window, accepting delayed labels and minor friendly-fraud noise.
3. What is the representation & inductive bias?
	• Representation: Tabular transaction features combined with temporal velocity aggregations (spend in last 10 mins) and graph features (shared device/card networks).
4. How do predictions map to policy & thresholds?
	• Calibrated fraud probabilities feed a cost-matrix policy: approve if \(P(\text{fraud}) < 0.05\), challenge via 2FA if \(0.05–0.30\), block if \(>0.30\), with thresholds adjusted during holiday peaks.
5. How do we evaluate offline vs. online?
	• Offline: PR-AUC, Recall at fixed False Positive Rate (e.g., 1% FPR), and expected dollar savings—never raw accuracy.
	• Online: A/B tests tracking net revenue, chargeback rate, and checkout conversion.
6. How do we handle feedback loops & selective labels?
	• Maintain a 1% random holdout/exploration traffic slice (with strict dollar caps) where risky transactions are challenged rather than silently blocked, preventing blind spots.
7. What are the operational & monitoring contracts?
	• Monitor feature drift, calibration shift, latency SLAs, and analyst review queue capacity, with automated fallback rules if model latency spikes.

### 9.1 Application-oriented model answers

**Q1. A bank uses transactions blocked by its existing fraud model as positive fraud labels. Explain the design error and propose a correction.** Blocking is an intervention, not ground truth. It can stop legitimate payments and prevent later fraud evidence from appearing. Define confirmed fraud through independent investigation/dispute evidence where available, keep unresolved cases separate, record model and policy versions and evaluate selective labels. Otherwise the next model may merely reproduce the previous policy.

**Q2. A predictor estimates risk as 0.73; what action follows and why can this change without retraining?** Under the slide policy .73 falls in review. The predictor estimates probability; the policy converts it to an action based on risk tolerance, cost and review capacity. If the organization changes a block threshold below .73, the same score can trigger blocking. Model quality and policy economics require separate evaluation.

**Q3. Fraud is 0.5% of transactions. A model always predicts legitimate. Should it deploy?** No: accuracy 99.5% but fraud recall 0, so it detects none of the target events. Evaluate precision, recall, expected financial loss and operational cost, and set an appropriate decision threshold under constraints. No, this model should not be deployed because it fails completely at its core purpose—catching fraud—resulting in 100% of potential fraud losses going unprevented.
This scenario illustrates why statistical accuracy does not equal business value, and how you must combine machine learning metrics with financial and operational constraints to make deployment decisions.

1. Why the Baseline Model Fails

When fraud makes up 0.5% of transactions (5,000 out of 1,000,000), a naive model that always predicts "legitimate" produces:
• Accuracy = 99.5%: Looks impressive on paper, but only reflects the rarity of fraud.
• Fraud Recall = 0%: Out of all actual fraud cases, it catches zero.
• Precision = Undefined (0/0): It never triggers an alert, so you cannot measure how accurate its alerts are.
• Business Impact: Deploying it is identical to having no fraud system at all—you absorb 100% of chargeback losses while paying engineering costs to host a useless model.

2. What to Evaluate Instead (Before Deploying)

To decide if a real fraud model is ready for production, you must evaluate four pillars together:
1. Precision & Recall (PR-AUC):
	• Recall measures how much total fraud you stop (protecting revenue).
	• Precision measures how often your blocks/alerts are actually fraud (protecting customer experience).
2. Expected Financial Loss (Asymmetric Cost Matrix):
	• Not all errors cost the same. Missing a $500 fraudulent order (False Negative) costs you the merchandise, fees, and chargeback penalties. Blocking a valid $100 order (False Positive) costs you the profit margin on that sale plus potential customer churn.
	• Formula: \(\text{Total Loss} = (\text{FN} \times \text{Cost}_{\text{FN}}) + (\text{FP} \times \text{Cost}_{\text{FP}})\).
3. Operational Cost & Capacity:
	• If flagged transactions go to human analysts for manual review, every alert has a labor cost and time delay. A model with low precision can overwhelm your review team, causing bottlenecks.

3. How to Set an Appropriate Decision Threshold

Instead of using a default 0.50 probability cutoff, you tune the decision threshold (τ) to minimize total business loss under your real-world constraints:
• Step 1 — Calculate Cost-Optimal Threshold: If missing a fraud case costs 5× more than a false alarm, you lower the threshold (e.g., to τ = 0.15) so the model catches more fraud, accepting a few extra false alarms because the math saves money overall.
• Step 2 — Apply Operational Constraints: Suppose your review team can only handle 500 alerts per day. You set the threshold so that only the top 500 riskiest transactions per day cross the cutoff (maximizing Recall at fixed review capacity).
• Step 3 — Tiered Policy Actions: Instead of a single binary block/approve threshold, use multiple thresholds:
	• Score < 0.15: Auto-approve (zero friction).
	• Score 0.15 – 0.60: Step-up authentication (send an OTP / 2FA challenge—low operational cost, verifies good users).
	• Score > 0.60: Auto-block or route to human review.

**Q4. Search results receive more clicks after being moved to the first position. Does relevance improve?** Not necessarily. Exposure and title/position effects influence clicks. The ranking policy creates the observed training data. Compare under controlled exposure, use graded judgments and measure downstream utility instead of assuming clicks are truth.

**Q5. Millions of documents lack labels. Design reusable learning architecture.** Pretrain representations using data-derived tasks, encode documents into vectors, adapt for domain needs and use separate downstream classifiers/retrievers. Validate each task; learned geometry may reflect language or templates instead of business meaning. Version representations and protect sensitive outputs.

**Q6. An organization requests five document categories but clustering groups by department. Is the clustering algorithm wrong?** It may correctly optimize the selected geometric objective while failing the desired business task. Interpret representative samples, validate coherence and stability, adapt representation/metric or use supervision, and determine whether resulting groups support operational routing.

**Q7. An anomaly detector reports CPU at 90%. Is the platform failing?** Not enough information. Compare against workload/time/service context, planned deployment, latency and error rates. The anomaly detector identifies statistical deviation; incident management determines impact. Measure both detector quality and system outcomes.

**Q8. A robot optimizes mean delivery time but neglects difficult orders. What is wrong?** Reward misspecification: the supplied metric permits starving difficult orders. Redesign reward and add deadlines, fairness and safety constraints; evaluate tail delivery times and all orders. Use safe exploration and simulation before production.

**Q9. Explain why state representation is inductive bias.** It determines what information a policy can use to generalize decisions. If congestion or battery is omitted, situations needing different actions can appear identical. Include relevant state, validate uncertainty and avoid unnecessary information.

**Q10. A model maintains accuracy but business results worsen. How investigate?** Check label validity, score calibration, decision threshold, business costs, feedback delay, data/concept/model/policy drift and operational constraints. Compare policy and model versions and evaluate the end-to-end outcome rather than assuming retraining is necessary.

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
