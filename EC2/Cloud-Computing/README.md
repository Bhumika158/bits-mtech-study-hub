# Cloud Computing — EC2 Master Textbook

The canonical self-contained study notes are organized **by chapter**, not by scattered lecture files. Each chapter explains the original question or motivation before walking through mechanisms, examples, answers and exam checks.

## Chapters

1. **[Chapter 7 — Container Orchestration: Docker Swarm and Kubernetes](CHAPTER-07.md)** — Professor Arun Vadekkedhil's lecture of **October 11, 2026**, supported by the **44-page `CS7 - Swarm_K8s.pdf`** deck and lecture transcript. Includes FreshCart application/deployment views, Raft quorum, desired-state reconciliation, Swarm networking/placement, Kubernetes control plane and pods, student questions, and revision checks.

**[Chapter 8 — Cloud Service Models: PaaS, SaaS, BaaS, FaaS and Azure](CHAPTER-08.md)** — October 18 lecture, supported by later-generation slides. Full classroom questions, five-mark PaaS answers, SaaS multi-tenancy, Azure architecture, break-even calculations and a source-coverage audit.


**[Chapter 9 — Virtual Infrastructure Management, VM Provisioning and VM Migration](CHAPTER-09.md)** — October 25 lecture: Lab 1 bootstrap versus golden AMI, Xen pre-copy, 18 answered review questions; future lab topics clearly marked.


**[Chapter 10 — Live VM Migration, QEMU Lab and Capacity Management](CHAPTER-10.md)** — November 1 lecture; demonstrated 107-to-108 QEMU transfer, Xen stages, IaC, migration rollback, full capacity sizing and 22 answered exam checks.


**[Chapter 11 — VIM, Workloads, Scheduling, Capacity and SLAs](CHAPTER-11.md)** — November 15 lecture; First Fit/FFD, Amdahl, lease scheduling, requests/limits and fully answered revision.

**[IaC Exam Preparation — Interpret Supplied Code](IAC-EXAM-PREPARATION.md)** — standalone exam-reference guide grounded in original CloudFormation, Bash and Kubernetes lab scripts; six worked scenario answers.


**[Chapter 12 — SLA Lifecycle, Multi-Tenancy and Cloud-Native Application Development](CHAPTER-12.md)** — November 22 full lecture: detailed SLI/SLO/SLA, five SLA phases, legacy onboarding, multi-tenancy architecture and HRIS tenant data exercise, 12-factor apps, APIs, CI/CD, observability, 25 fully answered questions.


**[Chapter 13 — Cloud Trends and Comprehensive Exam Worked Examples](CHAPTER-13.md)** — November 29: evolving cloud workloads; full VIMALA capacity, memory overcommit and buy-versus-rent numerical; AWS component/log matching; Kubernetes Pending Pods; exam guidance and fully answered questions.

## How to study

Read the chapter **in order**. For each question, read the full problem statement and given data, try answering first, then work through the explanation. Later lecture material on the same chapter should extend **CHAPTER-07.md** instead of creating a separate lecture note.

## Source accuracy

Material is tagged **Lecture-supported**, **Slide-only** or **Supplementary explanation**. The chapter is a *first draft* pending reader review. FreshCart lab execution was not verified; the instructor's full implementation/runbook was not supplied in these sources. Original slides and transcripts are not reproduced in GitHub.

[Back to Study Hub](../../README.md) · [Study and provenance rules](../../STUDY-RULES.md)
