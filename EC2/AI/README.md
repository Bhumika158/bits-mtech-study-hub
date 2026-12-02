# Artificial Intelligence — EC2 master reference (SS ZG662)

Start here. The notes are designed to be read without recordings or slides, and distinguish classroom material from supplementary explanations.

| Session | Read | Coverage |
|---|---|---|
| 9 — October 3 | [Learning Systems](SESSION-09-Learning-Systems.md) | Supervised, unsupervised, self-supervised, RL, inductive bias and production system design; later slides continued in Session 10; see coverage audit |
| 10 — October 10 | [Representation Learning and AI System Design](SESSION-10-Representation-Learning.md) | CNN, pooling, ViT, NLP, embeddings, RL, hybrid systems, bias, drift and design framework |
| 11 — October 17 | [Transfer Learning](SESSION-11-Transfer-Learning.md) | ResNet-18, CIFAR-10, feature extraction, fine-tuning, PEFT/LoRA, domain shift, metrics, eight notebook discussion questions, complete code walkthrough and audit |

## Practical learning

[Original Session 11 Jupyter notebook](notebooks/transfer_learning_finetuning_peft_domain_adaptation.ipynb) — instructor source, retained as supplied, without saved outputs. Read sections 16–17 of the chapter before running. Use the code walkthrough for tensor dimensions, variable meanings, dry runs and corrections. The audit identifies possible overlapping train/validation samples, BatchNorm buffer updates, different LoRA initialization and target evaluation contamination. No experiment results are invented.

## Missing references

- Session 10 transcript received; original screen-shared CNN/pooling matrices, architecture diagrams or Python references if available.
- Session 11 executed notebook/output export, optional for reproducing classroom measurements; source is complete.
- Session 9 cluster illustrations or referenced embedding/vector code, if available.
- Course handout and mid-semester model answers, useful for syllabus and exam style.

## Study approach

Read the full question before its solution. Understand the architecture and learning signal before memorizing code. Reproduce numerical calculations and tensor shapes. Explain which strategy you would use in a real scenario, why, how you would validate it and what could fail. Preserve instructor notation and explicitly label independent corrections. Extend these existing session references as further source material arrives.

## MLOps practical reference (DATA303)

[All 12 supplied MLOps labs — master reference](MLOPS-PRACTICALS.md). Covers DVC, MLflow, Docker, FastAPI, Streamlit, Flask/Render, JWT, benchmarking, Prefect, SHAP, Prometheus/Grafana and Evidently. Separate supplementary track; formal AI exam scope unconfirmed. Includes source workflow, reconstructed code, worked examples, deliverables and implementation corrections. These files do not supply Session 10 CNN/ViT code.

## Session 12 — October 24
[Validation and Evaluation](SESSION-12-Validation-and-Evaluation.md): detailed theory, embedded diagrams, worked metrics, reconstructed notebook and output interpretation. Original validation notebook pending.

## Consolidated official course deck
Received Intro_AI_Watermarked.pdf (725 physical pages, generated November 25, 2026). Session 9: pp.380–440; Session 10: pp.441–444; Session 11: pp.445–467; Session 12: pp.468–498. Earlier and later chapters are available as slide source, but classroom coverage must be reconciled against transcripts. The original deck is not republished here. Exam guidance from October 24: analyze given program outputs rather than write code.


## Session 13 — October 31
[Session 13 — Runtime Evaluation and Monitoring](SESSION-13-Runtime-Evaluation-and-Monitoring.md): production monitoring, observability, drift, delayed labels, edge distillation, deployment strategies, failure case studies and solved monitoring-plan exam scenarios. Original classroom notebook pending.


## Session 15 — November 14
[Session 15 — Deployment Architecture and MLOps](SESSION-15-Deployment-Architecture-and-MLOps.md): Docker, Kubernetes, model serving, CI/CD, data versioning, experiment tracking, monitoring and architectural exam scenarios. Official PDF pp.558–597. Session 14 (pp.526–557) was initially deferred and taught November 28. Session 16 taught November 29; original deck pp.598–660, subsequent slides reported repetitive.


## Session 14 — November 28 (taught after Session 15)
[Session 14 — Model Selection and Trade-offs](SESSION-14-Model-Selection-and-Tradeoffs.md): multi-objective optimization, Pareto analysis (slide inconsistency corrected), constraints, expected loss, selective prediction, calibration, fairness, queueing, TCO, executive cases and examination guidance. PDF pp.526–557.


## Session 16 — November 29 (final lecture)
[Session 16 — Software Engineering for AI Systems](SESSION-16-Software-Engineering-for-AI-Systems.md): GR4ML, goal-driven requirements, CQRS, eventual consistency, RAG, pipe-and-filter, monoliths and microservices; integrated examination scenarios and true/false practice. All eight post-mid lecture transcripts now covered. Final lecture confirms greater post-mid weightage, true/false and scenario analysis. Original deck printing guidance: up to page 660; follow official rules and revised deck if issued.
