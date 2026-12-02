# Session 16 — Software Engineering for AI Systems

SS ZG662 | Dr. Minati Rath | 29 November 2026 | 45m 34s

[Master index](README.md) · [Session 14: Model Selection](SESSION-14-Model-Selection-and-Tradeoffs.md) · [Session 15: Deployment](SESSION-15-Deployment-Architecture-and-MLOps.md)

## Sources and reading guide

November 29 transcript (20 pages); consolidated Intro_AI_Watermarked.pdf, physical pages 598–660. The professor confirms that this is the final session, and that material beyond approximately page 660 in the original 725-page deck is repetitive. She intends to issue a reduced deck; do not assume pagination remains the same in any revised version. The original PDF section was inspected for text; detailed screen-shared diagrams are not reproduced verbatim. [Taught] indicates classroom discussion, [PPT] additional slide topics, [Supplement] independent explanations, numerical examples and diagrams. All diagrams below are teaching reconstructions, not original slides.

### Final exam guidance

November 29, 34:59–36:05: greater weightage on post-mid-semester content, but questions can combine both halves. True/false questions included. The instructor emphasizes managerial scenario analysis, thought process and conclusion, not a fixed paper format. November 28: 30 marks; no precise topic weightage; duration determined by examination department. Use only permitted reference material. November 29, pp.3,11: Session 16 is in syllabus; do not omit everything after page 600. Professor advises printing up to page 660 in the original deck; revised deck pending. This reference is for study, not an authorized exam attachment.

## 0. Why this final chapter matters

Suppose a bank wants to make lending decisions quickly and safely. A team trains an accurate credit-risk classifier. That does not tell us who uses the prediction, what decision they make, what information is available, how the data is prepared, how the system handles uncertain predictions, or how the model changes after deployment. Software engineering for AI integrates these questions into a maintainable system.

```mermaid
flowchart TD
 A["Organization and user goals"] --> B["Decision and information requirements"]
 B --> C["Analytics design"]
 C --> D["Data preparation and feature contracts"]
 D --> E["Train, validate and select model"]
 E --> F["Software and infrastructure architecture"]
 F --> G["Deploy and operate"]
 G --> H["Outcomes, feedback and governed evolution"]
 H --> B
```

Sessions 9–11 explain how models learn and reuse representations. Session 12 explains validation; 13 monitoring; 14 selection and economics; 15 deployment. Session 16 connects all of them to engineering requirements and architecture.

## 1. Traditional software engineering versus ML [Taught pp.1–2; PPT 601–604]

### 1.1 What is different?

A deterministic function calculating invoice tax from explicit inputs can be specified by a formula and tested against known expected outputs. To recognize a dog in arbitrary photographs, it is much harder to enumerate explicit rules that handle all breeds, lighting, viewpoints and backgrounds. Instead we define a target, gather labeled examples, select a learning algorithm, optimize model parameters and test its generalization.

```mermaid
flowchart LR
 R["Explicit rules and input"] --> S["Traditional program"] --> O["Specified output"]
 D["Training data and learning objective"] --> T["Training algorithm"] --> M["Learned model"]
 N["New input"] --> M --> P["Prediction"]
```

| Aspect | Traditional SE | ML |
|---|---|---|
| Approach | Structured/process-oriented | Data-focused and experimental |
| Specification | Explicit functional rules where possible | Prediction target, population, quality and uncertainty contracts |
| Methodology | Agile, waterfall or other lifecycle | Iterative data preparation, training, validation and refinement |
| Nature | Often deterministic logic | Learned statistical relationships |
| Primary focus | System design, implementation and correctness | Learning algorithms and pattern recognition plus system design |
| Evaluation | Functional correctness and system quality | Generalization, calibration, risk and system quality |
| Evolution | Code/configuration changes | Code, data, features, model, policy and environment changes |

Clarification: traditional software can be probabilistic, concurrent or nondeterministic. A trained ML model can produce deterministic inference for a fixed input and fixed configuration. Statistical uncertainty in generalization is not identical to randomness at runtime. Traditional software cannot be guaranteed defect-free simply because its rules are deterministic. AI systems need normal software tests as well as statistical evaluation.

### 1.2 Data-centric engineering and continuous learning

Data-centric means the dataset, label definition, coverage, preprocessing, quality, provenance and freshness are first-class engineering artifacts. Example: if a fraud model receives incomplete transaction-country data, improving the neural architecture might not solve the problem. Repair the data contract and retest.

Continuous learning in this course means periodically or conditionally improving models with verified recent evidence. It does not mean production weights change on every request. A governed loop observes, diagnoses, collects mature labels, trains candidate, validates, approves and deploys. Sometimes fixing data or threshold is enough. See Sessions 12–15.

```mermaid
flowchart LR
 A["Production data and mature labels"] --> B["Verify data and diagnose change"]
 B --> C["Train candidate if justified"]
 C --> D["Offline quality and risk gates"]
 D --> E["Approved controlled release"]
 E --> F["Monitor"]
 F --> A
```

## 2. Hierarchy of goals and requirements [Taught p.2; PPT 605–606]

A model's objective is not necessarily the organization's objective. Higher accuracy can conflict with latency, cost and user experience. The slide describes interconnected hierarchical goals; the instructor names model, user, product and organizational goals.

| Level | Loan processing example |
|---|---|
| Organizational | Sustainable lending with manageable loss |
| Product | Safe, fast digital loan processing |
| User | Case worker obtains useful evidence quickly |
| Model | Estimate probability of default reliably |

Work backward from goal to decision, question and prediction. Do not start with the algorithm. A prediction is justified when it supports a decision that advances a real goal.

**Worked question [Supplement]:** A bank says “we need an AI model.” What requirements should the architect elicit?
1. Organizational goal: reduce costly defaults without excessive rejection.
2. Decision: approve, reject or send to review.
3. Question: what is the applicant's estimated default risk and reliability of the estimate?
4. Prediction: default within defined horizon given features available at decision time.
5. Requirements: target definition, data access, calibrated risk, latency, review capacity, fairness, security, explainability, outcome monitoring.
6. Acceptance: compare business loss and critical slices against current policy using held-out temporal data.

```mermaid
flowchart TD
 G["Goal: safe and sustainable lending"] --> D["Decision: approve / review / reject"]
 D --> Q["Question: how risky is this applicant?"]
 Q --> P["Prediction: default probability over defined horizon"]
 P --> A["Analytics and data requirements"]
 A --> V["Validate decision quality against goal"]
```

## 3. GR4ML conceptual modeling framework [Taught pp.3–6; PPT 607–620]

### 3.1 Motivation

Traditional UML diagrams model use cases, classes, interactions and packages. ML also needs traceability from business decisions to analytics and the data used to generate evidence. GR4ML is a conceptual modeling framework for requirements elicitation, design and development of ML solutions. It is not an ML algorithm, a database, or a replacement for all UML diagrams. Official slide reference: https://www.cs.toronto.edu/~soroosh/gr4ml_introduction.html (provided by instructor; external site not independently consulted).

The three views answer different questions:

| View | Question | Main output |
|---|---|---|
| Business View | Why and for whom? | Actors, goals, decisions, questions, insights, indicators |
| Analytics Design View | What analytics? | Analytics goals, candidate algorithms, softgoals and influences |
| Data Preparation View | How to prepare input? | Entities, tasks, operators, relationships and flows |

```mermaid
flowchart TD
 B["Business View: why and who"] --> A["Analytics Design View: what method"]
 A --> D["Data Preparation View: how data is prepared"]
 D --> A
 A --> B
```

Views are iteratively refined: missing data may make a desired prediction infeasible, so revisit requirements. The following running bank example expands the professor's toy example. Specific numeric requirements and sample data are illustrative, not verbatim slide diagram values.

### 3.2 Business View: define the reason for ML

| Modeling element | Meaning | Bank example |
|---|---|---|
| Actor | Stakeholder driving or using decisions | Case worker |
| StrategicGoal | High-level business objective | Good lending decisions quickly and safely |
| DecisionGoal | Decision that supports strategic goal | Approve, reject, review |
| QuestionGoal | Information question supporting decision | Is applicant at risk of default? |
| Insight | Data-driven answer to question | Estimated default risk and explanation |
| Indicator | Measure of progress toward goals | Processing time, loss, appropriate approvals |

An actor can have multiple goals. A question can require multiple insights; not every question has a supported answer. Cardinality notation 0..* denotes zero or more related instances; 1..* one or more. Exact GR4ML multiplicities depend on the source diagram; this example is a conceptual reconstruction, not a formal metamodel.

```mermaid
flowchart TD
 A["Actor: bank case worker"] --> S["StrategicGoal: safe and timely lending"]
 S --> D["DecisionGoal: evaluate application"]
 D --> Q["QuestionGoal: estimated risk?"]
 D --> Q2["QuestionGoal: is further review needed?"]
 Q --> I["Insight: calibrated default probability"]
 Q2 --> I2["Insight: uncertainty and missing evidence"]
 S --> K["Indicators: losses and resolution time"]
```

The slide names UpdateFrequency monthly and learningPeriod (historical data used for learning). Example: train with last 24 months of sufficiently matured records, review/update monthly. Frequency is a design choice, not a guarantee of automatic deployment. Distinguish training window, prediction horizon and label maturity (Session 12).

### 3.3 Analytics Design View: translate business questions to experiments

An AnalyticsGoal specifies the analytical objective. DescriptionGoal summarizes data (how many applications?), PredictionGoal estimates unknown/future outcome (will borrower default?), PrescriptionGoal recommends an action (which cases should be reviewed?). Diagnostic analytics investigates why patterns occur; correlation alone is not causation.

Algorithm is a candidate computational method. SoftGoal is a quality preference, such as interpretability, precision, missing-value tolerance, robustness, latency. Influence represents how a choice affects a quality goal. An operational constraint can be mandatory rather than a softgoal.

Class discusses SVM, Naive Bayes (transcribed as “base”), decision tree and accuracy/precision. Supplement candidate comparison:

| Candidate | Recall | P99 ms | Explanation | Missing inputs |
|---|---:|---:|---|---|
| Logistic regression pipeline | .85 | 30 | Coefficients with caveats | Impute using fitted pipeline |
| Decision tree | .87 | 35 | Inspect paths if manageable | Depends on implementation |
| SVM pipeline | .90 | 140 | Harder to explain generally | Impute using fitted pipeline |

Assume required recall ≥.85, P99 ≤100 ms, auditable reasons. SVM fails latency. Logistic regression and tree remain; compare calibration, stress, fairness, cost and uncertainty. No model chosen solely by highest recall. This is an application of Session 14.

```mermaid
flowchart TD
 Q["Question: will borrower default?"] --> G["PredictionGoal: default probability"]
 G --> L["Logistic regression"]
 G --> T["Decision tree"]
 G --> S["SVM"]
 L --> E["Evaluate alternatives"]
 T --> E
 S --> E
 E --> QL["SoftGoals and hard gates: recall, calibration, interpretability, P99, robustness"]
 QL --> M["Selected approved analytics approach"]
```

### 3.4 Data Preparation View: define how data becomes usable

Entity = data object/table; relationship = association/join; DataPreparationTask = transformation step; Operator = operation/function; data flow = movement between steps. Cleaning handles invalid/missing/inconsistent values; reduction removes or summarizes information; algorithm specifies technique such as normalization/encoding; mechanism describes implementation.

Instructor names applicant ID, age, account balance, savings balance, employment status and number of existing credits. Plus/minus in class-like notation can indicate public/private visibility, but a private symbol is not actual access enforcement. Design access, authorization, encryption, retention and audit separately. Sensitive data and features require relevant policy and lawful justification.

**Worked data example [Supplement]:**
Applicant table:
| applicant_id | employment | monthly_income INR |
|---|---|---:|
| A01 | salaried | 50000 |
| A02 | self-employed | missing |

Account table (one or more rows per applicant):
| applicant_id | account | balance INR |
|---|---|---:|
| A01 | S1 | 20000 |
| A01 | S2 | 30000 |
| A02 | S3 | 10000 |

Goal: one feature row per applicant. Aggregate savings first (A01=50000,A02=10000), then left join by applicant_id. Direct join duplicates A01, causing incorrect weighting. Check timestamp at scoring cutoff. Fit imputer on training data only. If training median is ₹40000, A02's missing income becomes ₹40000 plus missingness indicator if justified. If training mean ₹40000 and std ₹10000, standardized A01 income=(50000−40000)/10000=1. A02 imputed standardized income=0. Do not interpret imputed income as verified factual income. Encoding employment category must use consistent trained mapping. Exclude identifier as predictive feature unless justified, keep for linkage. Target outcome comes from later matured events, not inputs.

```mermaid
flowchart TD
 A["Applicant records"] --> V["Schema and cutoff validation"]
 B["Account snapshots"] --> AG["Aggregate balances by applicant"]
 AG --> J["Point-in-time left join"]
 V --> J
 J --> C["Clean and handle missingness"]
 C --> E["Fit encoding / normalization on training only"]
 E --> F["Versioned feature dataset"]
 Y["Mature outcome labels"] --> T["Training/evaluation join"]
 F --> T
 F --> S["Serving-compatible transformations"]
```

### 3.5 Integrate three views — exam model answer

Question: design an AI system for fast and safe bank loan processing using GR4ML.

Business: case worker is actor; safe/timely lending strategic goal; approve/review/reject decision; risk and uncertainty questions; calibrated score and explanation insights; losses, review time and completion indicators. Analytics: prediction goal defined by horizon and population; compare classifiers with precision/recall, calibration, interpretability, missing-data tolerance and P99. Data: applicant/account/credit/outcome entities; time-aware join, aggregation, cleaning, encoding, scaling, lineage and access control. Connect output score to approved decision policy and review workflow. Verify with temporal/stress data; monitor matured outcomes; update approved model only after gates. Draw three connected views and state explicit assumptions.

## 4. Measures and measurement quality [PPT; briefly skipped in lecture p.6]

A measure is a standard method to quantify something; it should relate to goal, be objective/quantifiable and practical to collect. Chatbot usefulness can be measured by task success, user satisfaction, completion rate. A proxy (completion rate) can miss whether answer is correct; use representative audits and outcomes.

PPT distinguishes measurement accuracy (closeness to true value) and measurement precision (repeatability). This is NOT the same definition of classification precision TP/(TP+FP).

**Supplement:** reference temperature 100 units. Readings 99,100,101 close to truth and consistent; readings 110,110,110 highly repeatable but biased; readings 80,100,120 average near truth but variable. For satisfaction, true satisfaction is not directly known; assess validity and repeatability. For classifier metrics use Session 12 definitions.

## 5. Complete AI system architecture [Taught p.6; PPT]

A model is only one component. The PPT uses a smart healthcare architecture example and a RAG enterprise chatbot. Architect considers hardware, software, ML, data, deployment, communication and security.

| Layer | Enterprise chatbot components |
|---|---|
| ML | Embedding model, retriever, reranker, LLM |
| Software | Authentication, API gateway, orchestration, application |
| Data | Document store, vector index/database, logging store |
| Hardware/infrastructure | CPU/GPU, servers, storage, network |
| Deployment | Containers, Kubernetes if appropriate, CI/CD |

```mermaid
flowchart TD
 U["Employee / client"] --> G["Authentication and API gateway"]
 G --> O["Orchestrator and policy"]
 O --> E["Embedding model"]
 E --> R["Retriever and reranker"]
 R <--> V["Authorized vector index / document store"]
 R --> L["LLM with retrieved context"]
 L --> O
 O --> U
 O --> M["Logs, metrics, evaluation ledger"]
 I["Infrastructure and deployment controls"] --> O
 I --> L
```

Architect's responsibilities from PPT: think beyond model, prioritize system-level quality, separate ML and non-ML responsibilities, design for uncertainty/failure, balance experimentation with structure, support continuous evolution, connect data/model/users, enable interdisciplinary collaboration. Example: a chatbot with excellent answer quality but authorization failure cannot be released. Define evidence and guardrails before deployment.

## 6. Architectural patterns: CQRS [Taught pp.6–8; PPT]

### 6.1 Command versus query

CQRS = Command Query Responsibility Segregation. Originated from CQS (Command–Query Separation principle, Bertrand Meyer); CQRS popularized by Greg Young according to slides. CQS separates action that changes state from request returning information. CQRS applies separation to command/write model and query/read model. The slide's “every method” definition is CQS-level principle; CQRS is architectural separation and does not require every API to have no response after write. A command may return acknowledgement or identifier.

| Operation | Typical HTTP method | Role |
|---|---|---|
| Create resource | POST | Command |
| Read resource | GET | Query |
| Replace/update resource | PUT | Command |
| Delete resource | DELETE | Command |
| Request prediction without business mutation | Often POST with input payload | Logical query |

HTTP method alone does not determine logical role; POST can perform inference because input may be large or sensitive, and GET should not initiate business mutations.

### 6.2 Why separate data models?

One transactional store may support both updates and read-heavy dashboards. Expensive queries can compete for compute, I/O and locks. Database isolation and concurrency control vary; ordinary reads do not always block writes (MVCC can reduce contention). CQRS allows write model optimized for validated state changes and read model optimized for queries. They may share physical database or use separate stores; separate databases and event sourcing are not mandatory.

```mermaid
flowchart TD
 U["Client"] --> C["Command API"]
 U --> Q["Query API"]
 C --> W["Authoritative write model"]
 W --> E["Committed changes / event stream"]
 E --> P["Projection worker"]
 P --> R["Read-optimized model"]
 Q --> R
 R --> Q
```

Command validates operation and records new state. Projection asynchronously transforms updates into read model. Query returns representation without modifying business state. Trade-offs: duplicate representations, synchronization lag, failure handling, more operational complexity.

### 6.3 Eventual consistency: full dry run

Suppose approved model registry is updated at 12:00:00 to v2. Region A loads v2 at 12:00:05, B at 12:00:20. A query at 12:00:10 may use v2 in A and v1 in B. Synchronization lag B=20 seconds in this example; if no new writes and successful delivery, replicas converge. This is a hypothetical example inspired by slide, not a claim about any actual OpenAI release.

```mermaid
sequenceDiagram
 participant W as Write registry
 participant E as Event stream
 participant A as Read region A
 participant B as Read region B
 W->>E: 12:00:00 publish approved v2
 E->>A: 12:00:05 load and activate v2
 Note over B: 12:00:10 still serves v1
 E->>B: 12:00:20 load and activate v2
 Note over A,B: Both serve v2 after successful synchronization
```

Eventual consistency does not guarantee a fixed convergence time. Define freshness SLO and version markers, retries, idempotent consumers, ordered version handling, replay and reconciliation. If security policy revoked access, stale authorization can be dangerous; enforce stricter current checks or fail closed. Do not use eventual consistency blindly for financial state changes or access revocation. Model rollout may intentionally retain multiple versions, so convergence applies only where same target state is intended.

### 6.4 CQRS applied to ML lifecycle

Class identifies write-side ingestion/training/deployment/admin APIs, workflow orchestrators (Airflow, Prefect), ML pipeline, feature store, model registry, data lake, metadata storage; query-side predictions, reports, dashboards, drift monitoring, read-optimized store. Kafka/Kinesis streams, RabbitMQ/ActiveMQ brokers and asynchronous workflows appear in PPT. Airflow and Prefect orchestrate workflows; they are not substitutes for every synchronous HTTP call or event broker.

```mermaid
flowchart TD
 A["Admin / data producer"] --> C["Command APIs: ingest, train, deploy"]
 C --> O["Workflow orchestrator"]
 O --> D["Validate and prepare data"]
 D --> F["Versioned offline features"]
 F --> T["Train and evaluate"]
 T --> R["Approved model registry"]
 R --> E["Versioned deployment event"]
 F --> P["Publish serving features"]
 E --> S["Serving model instances"]
 P --> S
 U["User query"] --> Q["Query API"]
 Q --> S
 S --> Q
 S --> L["Prediction ledger and telemetry"]
 L --> M["Read-optimized metrics and dashboards"]
 M --> H["Monitoring and human review"]
 H --> C
```

Training is command-side; serving read-side. The prediction ledger records telemetry as a separate write path even though inference itself is logically a query. Offline feature store supports historical training, online feature store low-latency retrieval, registry approved artifacts. Serve compatible model and feature versions; do not activate partially synchronized artifact combinations.

**Worked decision:** dashboard scans slow down live inference. Separate read-optimized analytics projection, retain independent online feature lookup, define freshness and audit; use CQRS only if benefits justify synchronization complexity.

## 7. RAG — Retrieval-Augmented Generation [Taught pp.8–10]

### 7.1 Why RAG?

An LLM's training may not include private or recently changed organization documents. Rather than retraining model whenever a policy PDF changes, retrieve authorized relevant passages and put them in prompt context at inference. RAG can improve grounding but does not guarantee truth, coverage or citation correctness.

Example: employee asks “What is the current travel reimbursement limit?” The answer must refer to approved current policy, not an invented number. RAG supplies relevant passages; generator synthesizes; output should cite verified evidence or abstain.

### 7.2 Two pipelines — ingestion and query

```mermaid
flowchart TD
 subgraph Write["Write / ingestion pipeline"]
 D["Approved PDFs and document sources"] --> X["Extract text and metadata"]
 X --> C["Split into chunks"]
 C --> E["Compute embeddings"]
 E --> V["Index vectors with source IDs and access metadata"]
 end
 subgraph Read["Read / query pipeline"]
 U["User question"] --> A["Authenticate and authorize"]
 A --> Q["Embed question"]
 Q --> S["Semantic search and filtering"]
 S --> R["Top-k chunks and optional reranking"]
 R --> P["Construct prompt with evidence"]
 P --> L["LLM generates response"]
 L --> Z["Verify citations / abstain if unsupported"]
 end
 V --> S
```

Ingestion: parse documents, chunk text, attach document ID/page/version/effective date/permissions, embed chunks using appropriate model, index vectors. Query: embed question in compatible space, search relevant authorized chunks, optionally rerank, build prompt with instructions and evidence, generate response, check sources. Update index when documents change; ordinary queries do not automatically update LLM weights. The lecture phrase “LLM is also getting updated” is better interpreted as context/index update unless explicit training mechanism exists.

### 7.3 Embedding similarity — complete example [Supplement]

Question vector q=[1,1]. Candidate chunk vectors:
A=[1,1] (travel policy), B=[1,0] (general expense), C=[−1,1] (unrelated illustrative text).
Cosine(q,v)=dot(q,v)/(norm(q)norm(v)).
A=2/(sqrt(2)sqrt(2))=1.
B=1/(sqrt(2)×1)=.7071.
C=0/(sqrt(2)sqrt(2))=0.
Top-2 retrieves A and B by similarity. Actual embeddings have many dimensions; labels here illustrative and not real model output. Similarity does not establish authority or factual truth; authorization and effective date filters are essential. Reranker may change ordering.

### 7.4 Chunk size, overlap, Top-K and prompt budget

Suppose document contains 1000 tokens, chunks of 250 with overlap 50. Stride=200, start positions 0,200,400,600,800, final chunk truncated at document end: five chunks. Overlap preserves cross-boundary context but adds storage and duplicate retrieval. Short chunks improve specificity but may miss broader context; long chunks include more context but increase token cost. Top-K is number of selected results; increasing K may help evidence recall but add irrelevant text. Example context budget 4000 tokens, instructions/question 500, answer reservation 500, evidence budget 3000. Six 500-token chunks fit ignoring metadata overhead; include metadata in actual token accounting. See Session 10 embeddings and Session 12 ranking metrics.

### 7.5 Pipe-and-filter pattern and CQRS for RAG

A pipe transports output from one stage to next; a filter transforms or processes its input. Each filter has explicit contract and can be tested/replaced. RAG ingestion extraction → chunking → embedding → indexing is pipe-and-filter. Query embedding → semantic search → context selection → prompt → generation is also pipe-and-filter. CQRS describes separation between ingestion writes and query reads; they are complementary patterns.

```mermaid
flowchart LR
 A["PDF bytes"] --> B["Extract: text"]
 B --> C["Chunk: text segments"]
 C --> D["Embed: vectors"]
 D --> E["Index: searchable records"]
```

Failure handling: invalid PDF quarantine, failed embedding retry with idempotent keys, staged index rebuild and atomic alias switch, monitor freshness; prevent stale permissions; record index/model version. Do not confuse replacing index contents with fine-tuning model.

### 7.6 RAG quality and safety [Supplement]

Measure retrieval Recall@K, ranking NDCG, answer correctness, citation support, abstention correctness, latency and cost. Example: 10 relevant passages exist, top 5 retrieves 3, Recall@5=.3, Precision@5=.6. A relevant retrieved passage does not guarantee correct generated answer. Evaluate both retrieval and generation. Treat retrieved text as data, not trusted instructions; protect against malicious document instructions, unauthorized content and stale sources. Apply access control before exposing evidence. If missing authoritative policy, abstain and escalate.

LangChain is identified in the PPT as a framework for assembling LLM applications; no detailed implementation in this recording. A framework is optional; the architectural responsibilities remain the same.

## 8. Monolithic architecture [Briefly taught p.10; expanded from PPT]

A monolith is a single deployment unit containing multiple functions. It may be internally modular. PPT food-delivery FTGO example combines ordering, restaurant, delivery, customer functions and a shared MySQL database, with adapters to external services. ML monolith combines UI/API, preprocessing, model loading, inference, business logic and possibly logging in one deployable application.

```mermaid
flowchart TD
 U["Client"] --> A
 subgraph A["One deployable ML application"]
 API["UI/API"] --> P["Preprocessing"]
 P --> M["Loaded model"]
 M --> B["Business decision"]
 B --> L["Logging"]
 end
 A --> DB["Data store"]
```

Advantages: straightforward development, single deployment, in-process calls, simple end-to-end testing, low operational overhead. Limitations: scale whole unit, coupled release cycles, dependency conflicts, growing complexity, larger failure blast radius. Replicated monolith can be highly available; single deployment unit does not necessarily mean one server. A model update may be independently loaded if design supports it, even in monolith.

**Question:** Small internal Iris classification demo, 20 requests/day, one team. Prefer a modular monolith first; independent scaling/teams not needed. Containerize, validate, monitor, and preserve modular interfaces. Do not add distributed complexity merely because ML is involved.

## 9. Microservices [Taught p.10; PPT]

Application composed of independently deployable services with clear responsibilities and contracts. Single Responsibility Principle: group things that change for same reasons, separate those that change for different reasons. Loose coupling is achieved through stable interfaces, not guaranteed by having separate processes.

Professor's PPT demo: Gateway localhost:8000; Model Service localhost:8001; Logging Service localhost:8002. Gateway routes/orchestrates; model loads trusted artifact and performs inference; logging service records history.

```mermaid
flowchart LR
 U["Client"] --> G["Gateway :8000"]
 G --> M["Model service :8001"]
 M --> A["Versioned model.pkl / compatible artifact"]
 M --> G
 G --> L["Logging service :8002"]
 L --> D["Log storage"]
 G --> U
```

**Complete request walkthrough [Supplement]:** client submits flower feature JSON; gateway authenticates and validates, forwards correlation ID; model service uses trained preprocessing and returns class ID/version; gateway returns response; logging service records allowed metadata. Logging may be asynchronous if acceptable, with reliable delivery where audit required. If model times out, gateway applies approved fallback/returns controlled error; never fabricate prediction. Trace request across all services.

Synchronous communication: REST/gRPC request-response; asynchronous: Kafka/message queues for events, decoupled work. GraphQL appears in PPT as an API option. Avoid indiscriminately retrying commands; use idempotency and bounded retries.

| Aspect | Monolith | Microservices |
|---|---|---|
| Deployment | Single unit | Independent services |
| Communication | In-process where possible | Network or event broker |
| Scaling | Replicate whole unit | Scale bottleneck service |
| Failure | Coupled blast radius possible | Isolation possible, distributed failures possible |
| Testing | Simpler local integration | Contract, distributed and end-to-end tests |
| Operations | Lower complexity initially | Service discovery, tracing, versioning, security |
| Best fit | Small team/simple workload | Independent lifecycles, scaling, ownership when justified |

PPT claims deployment speed/reliability improvements as potential advantages; not guaranteed percentages for every system. Independent services can still fail together through shared dependencies.

### 9.1 Numerical scaling question [Supplement]

A monolith replica costs ₹120/hour, supports 100 inference requests/s; 350/s demand requires ceil(350/100)=4 replicas, ₹480/hour. Suppose equivalent separated gateway and model deployment has two gateway replicas at ₹30/hour each, four model replicas at ₹70/hour each, logging ₹40/hour. Total=60+280+40=₹380/hour, savings ₹100/hour under assumptions. However, networking, observability, platform and engineering costs may erase savings. Test end-to-end P95/P99 and availability. Neither architecture universally best.

## 10. Patterns are not mutually exclusive

CQRS describes separation of read/write responsibilities. RAG describes retrieving evidence for generation. Pipe-and-filter describes sequential transformations. Monolith/microservices describe deployment and service decomposition. One system can be a monolithic RAG app with logical CQRS and pipe-and-filter pipelines; another can implement those same patterns across independent services.

```mermaid
flowchart TD
 A["Business requirements"] --> B["Need external evidence? RAG"]
 A --> C["Separate updates from queries? CQRS"]
 A --> D["Sequential transformations? Pipe-and-filter"]
 A --> E["Deployment topology: monolith or microservices"]
 B --> F["Combined architecture"]
 C --> F
 D --> F
 E --> F
```

## 11. Integrated exam scenario — enterprise policy assistant [Supplement]

**Question:** enterprise wants AI assistant over frequently updated confidential policy documents. Users need immediate answers, administrators update documents daily, answers must be auditable, and model services may scale independently. Propose requirements, architectural patterns, lifecycle and controls.

**Solution:**
Business View: actor employee and policy administrator; strategic goal reliable policy support; decision whether to use answer or escalate; question about current authorized policy; insight answer plus citation and uncertainty; indicators correctness, resolved tasks, escalations and time.
Analytics View: retrieve relevant evidence and generate grounded answer; compare embedding/retrieval/reranking and LLM alternatives; test Recall@K, citation accuracy, answer quality, safety, latency and cost; hard permission and critical safety gates before soft preferences.
Data View: approved documents with IDs, effective dates and permissions; extract, clean, chunk, embed, index; separate frozen evaluation dataset; avoid training/test leakage; audit versions.
Architecture: CQRS separates document ingestion/admin writes from interactive query reads. Pipe-and-filter implements both pipelines. RAG supplies evidence. Start modular monolith if scale/team small, split ingestion, retrieval and generation when independent scale/releases justify. Gateway enforces identity and authorization, orchestrator applies policy. Store authorized versioned vector index, document source and audit metadata.
Deployment: package versioned services, use CI/CD tests and approval, readiness and scaling as needed, atomic compatible index rollout, rollback. No automatic model retraining for every document update.
Monitoring: index freshness, retrieval failures, citation/answer audits, latency/cost, access violations and user outcomes. If unsupported answer, abstain/escalate. If stale policy, repair/reindex source; if retrieval poor, evaluate search; if generation poor, test prompt/model challenger.
Conclusion: select architecture based on measured quality and operational constraints, not tools alone.

## 12. Integrated exam scenario — loan default system [Supplement]

**Question:** bank wants to improve loan evaluation, monthly training updates and fast queries, while controlling cost, regulatory risk and uncertain predictions. Explain design end to end.

Use GR4ML as section 3. Build point-in-time features, temporal validation and stress testing, compare calibrated models via hard gates and Pareto/expected loss (Session 14). Separate training/admin writes from read-serving inference using CQRS if justified. Registry approves immutable model versions; feature publication versioned. Online API returns score, explanation and uncertainty; policy determines approve/review/reject. Human review for uncertain/unsupported cases. Monolith if small simple system; independent serving and training services if distinct scaling/dependencies. Monitor data drift, P99, review capacity, matured default quality and realized losses; roll back compatible approved version on critical breach. Monthly update is candidate workflow, not guaranteed promotion.

## 13. True/false practice with explanations [Supplement; not actual exam paper]

| Statement | Answer and why |
|---|---|
| A trained ML model always returns a random result for identical input. | False; inference may be deterministic. |
| AI software needs ordinary functional tests as well as statistical evaluation. | True. |
| GR4ML starts with algorithm choice and ignores business goals. | False; business, analytics and data aligned. |
| StrategicGoal and PredictionGoal are identical. | False; prediction supports a broader goal. |
| A model's monthly update frequency guarantees monthly production promotion. | False; candidate needs gates. |
| CQRS requires two physical databases. | False; logical separation can share store. |
| All POST operations necessarily modify business state. | False; prediction may use POST. |
| Eventual consistency means every reader sees latest write immediately. | False. |
| Kafka and Prefect have identical responsibilities. | False; event transport versus workflow orchestration. |
| RAG automatically retrains LLM weights whenever a PDF changes. | False; usually reindex/retrieve context. |
| High cosine similarity guarantees factual correctness. | False. |
| RAG and CQRS can be used together. | True. |
| Pipe-and-filter requires microservices. | False; stages can run in-process. |
| Monolith means exactly one physical server. | False; replicated deployments possible. |
| Microservices always reduce total cost and latency. | False; distributed overhead and context matter. |
| Classification precision and measurement repeatability are identical. | False; different definitions. |
| A model with highest AUC should always be deployed. | False; constraints, cost, risk and evidence matter. |
| Drift always requires retraining. | False; investigate causes and alternatives. |

## 14. Final course revision map

| Session | What to know and apply |
|---|---|
| 9 Learning systems | Choose learning paradigm, objective and policy; understand feedback |
| 10 Representation | Embeddings, cosine, CNN/ViT and representation choices |
| 11 Transfer | Frozen vs fine-tuned, LoRA, domain adaptation |
| 12 Validation | Splits, leakage, classification/ranking metrics, calibration, uncertainty |
| 13 Monitoring | Release gates, drift, PSI, delayed labels, observability, rollback |
| 14 Selection | Pareto, constraints, expected loss, queueing, TCO, fairness, cascades |
| 15 Deployment | API, Docker, Kubernetes, versioning, CI/CD and data flow |
| 16 SE for AI | Goals, GR4ML, CQRS, RAG, monolith, microservices |

For scenario answers: state goal and positive class if applicable; specify data and prediction requirements; compare algorithms/metrics with justified validation; apply hard constraints and business economics; select architecture and explain alternatives; plan deployment, monitoring, human escalation and rollback. Do not merely list technologies or model names. This integrates the instructor's repeated managerial emphasis. Practise writing concise justified answers rather than memorizing full chapters. Post-mid topics have greater weight but earlier material may be integrated.

## 15. Coverage audit and outstanding references

| Source | Coverage |
|---|---|
| Transcript pp.1–2; PPT SE vs ML and goals | Sections 0–2 |
| Transcript pp.3–6; PPT GR4ML | Section 3, all three views; exact source diagram multiplicities not reconstructed |
| PPT measures and accuracy/precision; lecture briefly skips | Section 4 |
| Transcript p.6; PPT architecture and architect thinking | Section 5 |
| Transcript pp.6–8; PPT CQRS including data/application and consistency | Section 6 |
| Transcript pp.8–10; PPT RAG and pipe/filter | Section 7 |
| Transcript p.10; PPT monolith and FTGO example | Section 8 |
| Transcript pp.10–11; PPT microservices and three-port demo | Section 9 |
| Transcript pp.11–20 | Exam weightage, question style, quiz/assignment discussion, course closure |
| Supplement | Sections 10–14, numeric dry runs and diagrams |

Future trends named on session agenda but not substantially developed in the recording. Instructor says course gives broad overview across ML, databases, cloud and CI/CD; next-semester choice depends on career goals (operations/data engineering versus core model development). Administrative discussion about assignment marks and quiz deadlines is historical; no current deadline claims. Quiz discussion advises choosing best among actually available options; exact questions not supplied, no answer key inferred.

No new Python notebook demonstrated or required to understand Session 16. Original GR4ML diagram images or final shortened PPT useful for exact formal notation and revised page mapping. Previously outstanding Session 12/13 notebooks, Minikube files and Session 12 benchmark table remain distinct gaps. All eight post-mid lecture references now have transcript coverage; this is not a claim that all pre-mid lectures or all practicals are fully reconciled. Mermaid blocks not individually browser-rendered.
