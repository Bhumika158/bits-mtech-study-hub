# Chapter 13 — Cloud Technology Trends and Comprehensive Examination Worked Examples

**BITS M.Tech Cloud Computing ZG527 · Prof. Arun Vadekkedhil · November 29, 2026 · 1h 35m 52s**

**Primary source:** November 29 lecture transcript, 48 pages. **Reference:** Earlier shared master Cloud Computing presentation. The professor also referred to a separate NEW worked-examples deck recently added to Teams; **that updated deck is not attached here**, so exact diagram placement and any unspoken slide text remain unverified.

**Evidence:** [Lecture] means taught/said in recording. [Worked reconstruction] uses explicitly spoken numbers. [Supplementary] means added first-time-reader explanation. [Technical correction] marks classroom arithmetic, terminology or claims clarified, not silently attributed as directly taught.

[Previous Chapter 12](CHAPTER-12.md) · [IaC Exam Guide](IAC-EXAM-PREPARATION.md)

## 1. Lecture map

| Portion | Material |
|---|---|
| First ~5 minutes | History of cloud and moving computation closer to large datasets |
| ~5–14 minutes | AI/ML, edge/IoT, GPUs and specialised workloads |
| ~14–25 minutes | Quantum, QPUs, neuromorphic, wetware and photonics |
| ~25–34 minutes | Green cloud, cooling, energy, land and sustainability |
| ~34–41 minutes | Exam instructions and answer command words |
| ~42–60 minutes | **VIMALA complete capacity planning + cost numerical** |
| ~1:00–1:08 | **AWS missing components and four-log diagnosis** |
| ~1:08–1:13 | **Kubernetes Pending-Pod scenario** |
| Last ~20 minutes | Exam policy questions and preparation guidance |

This is the final theory/revision session. Its central value is the professor's **worked question patterns**, not a promise that the exact same questions will appear.

## 2. How cloud workloads are changing [Lecture]

### 2.1 Move code to data

**Problem:** Traditional analysis sometimes brings large data to a program. With very large datasets, moving raw data costs time, bandwidth and money.

**Idea taught:** Send compute to the place where the data is already stored; process there and return only relevant output.

**Supplementary example:** 50 TB of regional logs need to produce a short report. Running a data-processing task in the data's region is often more efficient than downloading all 50 TB to a laptop and sending them back. This is a placement principle, not an absolute rule for every dataset.

### 2.2 AI/ML workload lifecycle

Professor described training a model and using it for inference, then monitoring and retraining. Full beginner flow:

1. **Collect/prepare** clean, relevant data.
2. **Train** model parameters on examples.
3. **Evaluate** accuracy and behaviour on new test cases.
4. **Deploy** an inference service or edge model.
5. **Monitor** output quality, latency, failures and changes in incoming data.
6. **Retrain** under controlled validation when performance degrades.

**Provider examples mentioned:** Azure Machine Learning, Databricks, Amazon SageMaker and Google Vertex AI. The professor did not demonstrate these tools or compare their exact features.

### 2.3 Edge/IoT: why processing location matters

Edge computing executes computation **near a sensor, user or telecom network edge** when distance to the central region adds unacceptable latency or network dependence.

**Class examples:** connected vehicles, road-safety monitoring, sensor-based accident prevention, telecommunication-edge computing such as AWS Wavelength, and content delivery.

**Supplementary example:** A vehicle needs collision-warning inference almost immediately; the decision should not wait for a remote data-centre round trip. Historical telemetry can still be uploaded later for large-scale model improvement.

**Important:** Edge is not always a phone; it can be a roadside unit, factory server, telecom edge node or IoT gateway.

### 2.4 GPU, QPU and specialised accelerators

| Hardware | Main interpretation | Workload |
|---|---|---|
| CPU | General-purpose classical processing | OS, services and control logic |
| GPU | Large-scale parallel arithmetic | Graphics, many ML computations |
| QPU | Quantum information-processing device | Specific quantum algorithms, research |
| Other accelerators | Task-specific hardware | AI tensor operations, specialised computing |

These are not direct interchangeable substitutes.

## 3. Quantum, neuromorphic and photonic computing [Lecture with clarifications]

### 3.1 Quantum computing

**Instructor's beginner analogy:** Classical digital bits have values 0 or 1. Quantum computing uses qubits with more complex states and phenomena such as entanglement. Possible uses include some chemical and molecular simulations, relevant to drug discovery.

**Technical correction:** A qubit is **not a normal classical number that simply takes any value between 0 and 1**. Its quantum state is described by amplitudes and measurement probabilities. Quantum computers do not accelerate every possible problem, and practical benefit depends on algorithms/hardware/error correction.

**Examples mentioned:** Amazon Braket and Google research. Professor explicitly described himself as not an expert in quantum computing; interpret forecasts as discussion, not verified technology timelines.

### 3.2 Neuromorphic versus wetware

**Neuromorphic hardware:** electronic/semiconductor architectures inspired by neural structures and spike-like computation. **Biological/wetware computing:** experimental use of living neurons or biological components as computational substrates.

**Why explored?** The lecturer emphasized using less electricity while achieving more specialised computing. These approaches differ and do not constitute the same commercial product.

**Correction:** The common assertion that people use only a tenth of their brains is not an established neuroscience fact.

### 3.3 Photonic interconnects and computing

**Instructor's concept:** Optical communications already use light in fibre; researchers are exploring light-based on-chip connections and optical processing to improve bandwidth and energy characteristics.

**Correction:** Light transmission still involves losses, noise and real engineering constraints. Photonic design does not automatically eliminate networking errors, amplification needs or all electrical electronics.

## 4. Green cloud: energy, water and cooling [Lecture]

Large datacentres require electricity for compute, networks and cooling, and may consume water for some cooling systems. Their carbon footprint also depends on electricity generation.

**Questions raised by the professor:** How will denser chips dissipate heat? What is the cost of land, cooling, fossil-fuel energy and water? Could more efficient processors, clean electricity, new cooling methods or unusual datacentre siting help?

**Study comparison:**

| Strategy | Potential benefit | Trade-off |
|---|---|---|
| Right-size idle VMs | Lower energy cost | Need enough failure headroom |
| Specialised energy-efficient hardware | More work per watt | Hardware and compatibility cost |
| Improved airflow/liquid cooling | Reduces some cooling burden | Implementation and water costs |
| Cleaner power | Lower carbon intensity | Grid/location and pricing |
| Remote, underwater or space facilities | Potentially unusual cooling/energy options | Significant maintenance, transport and economics |

Professor treated many unusual locations as exploratory ideas rather than proven mainstream solutions. Exam answers should balance engineering benefits and real cost/SLA implications.

## 5. How the professor expects exam answers [Lecture ~34–41 min]

| Question instruction | Expected response |
|---|---|
| **Name / identify** | Name precisely, no unrelated history |
| **State** | Brief fact, condition, assumption or value |
| **Compute / find** | Write formula, values, units, working and rounding |
| **Explain / justify** | Explain causal mechanism, not just an answer word |
| **Recommend / choose** | State choice, evidence/reason, risk and trade-off |
| **Match** | Pair correct components with errors/roles and give clue if asked |

He advised reading the **whole question**, highlighting every number, unit and policy constraint, and showing working for numeric questions. He described problem types as numerical, missing-component, log/architecture diagnosis, and cross-topic recommendation.

**Exam content expectation:** newer/post-midsem topics might have around **60%** emphasis versus older material **40%**, but he explicitly said no fixed split could be guaranteed. He especially highlighted **Kubernetes and capacity management**.

## 6. EXAM WORKED PROBLEM 1 — VIMALA: fleet sizing, one-host failure and cloud economics [Lecture ~42–60m]

### 6.1 Original question — list givens before calculations

An organisation called **VIMALA** has **12 existing physical hosts** in a private cloud. Each physical host has **32 physical CPU cores and 256 GB RAM**. Hypervisor and management processes reserve **16 GB RAM per host**. Remaining RAM is usable by VMs.

**Next-quarter requirement:**

| VM type | Number of VMs | vCPU per VM | RAM per VM |
|---|---:|---:|---:|
| Small | 90 | 4 | 16 GB |
| Large | 60 | 8 | 32 GB |
| Total | **150** | | |

**Policies:** CPU overcommit at most **3:1**; memory commitment initially **1:1**. The cluster must remain capable of running **all VMs after failure of any one host**; allow one spare host.

**Asked:** Total required vCPU/RAM; CPU-only and RAM-only host counts; binding resource; full host count with spare; number to buy; failure feasibility. Then redo with memory overcommit **1.25:1**, name a reclamation method and risk; finally compare ownership versus short-term cloud rental.

**Transcript corrections:** The speaker briefly said 256 GB "per core" rather than per **host** and 7000 instead of **7500** running cost. Consistent complete question numbers are used below. These are not alternative assumptions.

### 6.2 Usable memory per host

    Physical RAM per host = 256 GB
    Hypervisor/management reserve = 16 GB
    Usable for VMs = 256 - 16 = 240 GB per host

**Why subtract the reserve?** If a question says some capacity is used by system/management, that quantity cannot be promised to guest VMs.

### 6.3 Requested fleet CPU

    Small = 90 × 4 = 360 vCPU
    Large = 60 × 8 = 480 vCPU
    Total = 360 + 480 = **840 vCPU**

### 6.4 Requested fleet RAM

    Small = 90 × 16 GB = 1440 GB
    Large = 60 × 32 GB = 1920 GB
    Total = 1440 + 1920 = **3360 GB**

### 6.5 If CPU alone determines sizing

At 3:1 overcommit, one 32-core host supports up to:

    32 cores × 3 vCPU/core = 96 vCPU per host
    Required hosts = ceil(840 / 96)
                   = ceil(8.75) = **9 hosts**

**Explain:** CPU is time-shared; the question explicitly permits three configured vCPUs per physical core. This does **not** mean adding physical cores.

### 6.6 If RAM alone determines sizing

Initially 1:1 physical/VM RAM:

    Required hosts = ceil(3360 / 240)
                   = ceil(14.0) = **14 hosts**

**Binding resource:** RAM. The host count must satisfy **both** CPU and memory, so use max(9,14) = **14 active hosts**, not 9.

### 6.7 Add spare and count purchases

    Required active = 14
    Spare = 1
    Total hosts = 14 + 1 = **15**
    Already have = 12
    Extra hosts to buy = 15 - 12 = **3**

### 6.8 Verify after any one host fails

One failure leaves **14 surviving hosts**.

**RAM:** 14 × 240 = **3360 GB**, exactly equal to required 3360 GB.

**CPU:** 14 × 32 = **448 physical cores**. Required CPU overcommit = 840 / 448 = **1.875:1**, safely within allowed **3:1**.

**Conclusion:** Under the classroom aggregate-capacity model, both resources remain sufficient after failure. In real clouds, per-VM placement, network, disks and restart behaviour must also be feasible; meeting aggregate numbers alone is not an HA implementation.

### 6.9 Alternative: 1.25:1 RAM overcommit

**Full follow-up:** Management proposes allowing **1.25 GB configured guest RAM for each 1 GB physically usable RAM**. Recompute full host count including one spare; name one memory reclamation method and one downside.

    Configurable RAM per host = 240 × 1.25 = **300 GB**
    RAM-only required = ceil(3360/300)
                      = ceil(11.2) = **12 active**
    CPU-only remains 9
    Binding count = max(9,12) = 12
    Add one spare -> **13 total hosts**
    Buy beyond current 12 -> **1 new host**
    Saved compared with 15-host baseline -> **2 hosts**

**Check after one failure:** 12 surviving × 300 configured GB = **3600 configured GB**, sufficient for 3360 nominal GB; 840 / (12 × 32) = **2.1875:1** CPU overcommit, still under 3:1.

**Risk:** 12 surviving hosts only have **2880 GB of actual usable physical RAM**, not 3600 physical GB. If all guest workloads simultaneously require more physical RAM than available, memory pressure, swapping and major slowdown can violate SLAs.

**Name one reclaim technique:** ballooning, page sharing/deduplication, compression or swapping. Ballooning reclaims guest pages, and swapping moves pages to slower disk; each can harm performance under pressure.

### 6.10 Economics: buy 3 hosts versus rent 3 instances for a nightly patch window

**Additional original givens:** Capacity equivalent to **three hosts** needed for **four hours nightly** = **120 hours/month**. One host costs **₹600,000** to purchase, spread evenly over **48 months**, plus **₹7,500/month** for power/space/support. Equivalent public-cloud instance rents for **₹38/hour**.

**Part A — monthly owning cost for one and three hosts:**

    One-host monthly depreciation = 600,000 / 48 = ₹12,500
    One-host monthly running cost = ₹7,500
    Total one host = ₹20,000/month
    Three hosts = 3 × 20,000 = **₹60,000/month**

**Part B — renting for 120h:**

    Rental = 3 instances × ₹38/hour × 120 hours
           = **₹13,680/month**

**Part C — break-even renting hours per single host:**

    Hours = 20,000 / 38 = **526.3158 hours/month**
    Typical 730-hour month utilisation = 526.3158/730
                                        ≈ **72.1%**

**Part D — recommendation:** **Rent** for 120 hours/month. Under the stated assumptions it costs **₹13,680 versus ₹60,000** to own, saving **₹46,320 per month**. State the trade-offs: availability at required time, service equivalence, data-transfer/egress and migration work, security/compliance and operating-model restrictions.

**Spoken slip to avoid:** Teacher briefly said "128 hours", but supplied requirement and multiplication yielding ₹13,680 are **120 hours**, not 128. Monthly overhead is **₹7,500**, not 7,000, because ₹12,500+₹7,500=₹20,000.

### 6.11 One-screen summary of all answers

| Asked | Correct worked result |
|---|---:|
| Usable RAM/host | **240 GB** |
| Total fleet | **150 VMs** |
| Fleet CPU | **840 vCPU** |
| Fleet RAM | **3360 GB** |
| CPU-only active hosts | **9** |
| Memory-only active hosts at 1:1 | **14** |
| Binding constraint | **RAM** |
| Add one spare | **15 total** |
| Purchase beyond 12 existing | **3 hosts** |
| Failure-survivor CPU overcommit | **1.875:1** |
| RAM overcommit alternative | **1.25:1** |
| RAM-overcommit total with spare | **13** |
| Purchase under alternative | **1** |
| Own 3 hosts/month | **₹60,000** |
| Rent 3 for 120h/month | **₹13,680** |
| Break-even usage | **~526.3 hours/month per host** |

## 7. EXAM WORKED PROBLEM 2 — identify AWS architecture components from a diagram and read L1–L4 logs [Lecture ~1:00–1:08]

The instructor displayed a VPC architecture diagram with **four missing question-mark labels** and later a four-line diagnostic log table. Its exact image is on the **new worked-examples slides that have not been uploaded**, so do not invent the original layout; the recorded explanations identify the intended roles.

### 7.1 Original four missing-component questions and correct names

| Missing role in professor's explanation | AWS component | Why it is needed |
|---|---|---|
| **?1: EC2 instance identity** | IAM role attached through an EC2 instance profile | Supplies temporary credentials for an EC2 workload |
| **?2: permission to access an AWS resource** | IAM permission policy (with other effective policies) | Authorises action such as S3 GetObject |
| **?3: route to object storage** | VPC network route, often an S3 Gateway VPC endpoint for private S3 access | Provides network path to S3 |
| **?4: DB connection security** | Security group inbound/outbound rules | Permits required network port flow |

**Bus-driver analogy from lecturer:** A company's bus-driver role identifies who is allowed to act, the permissions describe what they may do, routes govern where they travel, and access gates/security control passage.

**Precision:** IAM officially means **Identity and Access Management**, not “Identity Access Manager”. An IAM role and IAM policy are distinct; role association is typically via an instance profile. ?3's exact provider resource cannot be proven from the transcript alone without the missing slide image. This table gives the intended conceptual matching.

### 7.2 The four log messages from class

| Log | Wording (paraphrased from transcript) | Primary classification | Corresponding question mark |
|---|---|---|---|
| L1 | Caller identified but "AccessDenied: not authorized to perform s3:GetObject" | Permission denied, not necessarily absent identity | **?2** |
| L2 | "Unable to locate credentials" | Missing usable identity credentials | **?1** |
| L3 | "Connect timeout on endpoint URL" while contacting S3 | Object-storage reachability, routing/endpoint | **?3** |
| L4 | "Database client connection to port ... timed out" | Likely network/firewall/db-port rule | **?4** |

**Professor's explicit match:** **L2→?1; L1→?2; L3→?3; L4→?4**.

### 7.3 Distinguish error causes

**Original exam ask:** Explain how error wording distinguishes a permission issue from a network problem.

- **No credentials:** SDK/application could not find usable credentials. Check instance role/profile, metadata access and credentials chain.
- **AccessDenied:** A request reached an authorisation decision; inspect IAM role policy, bucket policy, SCP, explicit deny and resource permissions.
- **Connection timeout:** Packet/connection could not complete. Check DNS, endpoint configuration, network route tables, NAT/endpoint, security groups, NACL and target health.
- **DB port timed out:** Could be SG/NACL/routing/DB outage. Classroom expects a security-group match because four missing components are being paired once; real troubleshooting must not assume a timeout uniquely proves a firewall rule.

**Real-life analogy:** Showing a bus ticket but being denied entry is **authorisation**. Having no ticket/identity is **credential absence**. Having a valid ticket but the road is cut off is **routing**. Reaching a locked gate is **network access**.

## 8. EXAM WORKED PROBLEM 3 — Kubernetes six checkout Pods, three workers, only three Running [Lecture ~1:09–1:13]

### 8.1 Given from the professor's question

- Checkout application Deployment desires **6 Pod replicas** (there is also a report service in scenario).
- **3 worker nodes**.
- Each worker has **4 vCPU capacity**.
- **0.4 vCPU/node reserved** for Kubernetes/system.
- **2 vCPU/node already requested** by other workloads.
- Each checkout Pod requests **1.5 vCPU** — inferred from professor's statement that two require 3 vCPU; the original updated slide itself has not been provided.
- Observed: **3 Running; 3 Pending**.
- Event: "0/3 nodes are available: insufficient cpu".

**Transcript slip:** Professor says "3 minus 0.4 = 2.6" then corrects himself: start is **4**, so 4−0.4=3.6 and 3.6−2=1.6. He also uses "six services" loosely; these six are **replicas**, not six distinct Kubernetes Service resources.

### 8.2 Step-by-step mathematical solution

    CPU per worker = 4.0 vCPU
    Reserve = 0.4 vCPU
    Allocatable after system reservation = 4.0 - 0.4 = 3.6 vCPU
    Existing Pod requests = 2.0 vCPU
    CPU available for new checkout requests = 3.6 - 2.0 = **1.6 vCPU**

Now place checkout Pods:

    One Pod needs = 1.5 vCPU -> fits within 1.6
    Two Pods need = 3.0 vCPU -> do not fit within 1.6

    Fit per node = floor(1.6/1.5) = **1**
    Total nodes = 3
    Running = 3 × 1 = **3 Pods**
    Pending = 6 desired - 3 Running = **3 Pods**

**Conclusion:** All three nodes are short of CPU request capacity for a second checkout Pod. **3 Running and 3 Pending** is expected even if momentary actual CPU use appears low.

### 8.3 Explain the related theory

**CPU request:** Resource quantity scheduler accounts for while placing a Pod. **CPU limit:** Maximum execution CPU rate enforced by runtime; limit is **not the scheduler's placement quantity**. A node with insufficient **requests/allocatable** keeps Pod Pending.

**Exam improvement:** Raising the limit does not solve insufficient requested/allocatable CPU. Options are adding nodes, safely lowering measured overestimated requests, redistributing workloads or configured priority/preemption, each with trade-offs.

**Diagnosis commands (supplementary):**

    kubectl get pods -o wide
    kubectl describe pod POD_NAME
    kubectl describe node NODE_NAME

Read Events, allocatable CPU and allocated requests. See the detailed [Chapter 11 §7](CHAPTER-11.md) requests/limits explanation.

## 9. Comprehensive-exam question categories and template answers

### 9.1 Numerical capacity problems

**Answer format:** Original ask → givens/units → usable capacity → total demand → each resource independently → choose maximum/binding resource → spare/failure proof → cost comparison → final recommendation/risk.

**Practice question:** With VIMALA data, why is 9 not the answer? **Answer:** 9 only satisfies CPU demand under 3:1. Memory requires 14 active hosts under 1:1, so memory binds and one spare makes total 15.

### 9.2 Missing-component identification

**Answer format:** Name component exactly, state role in the diagram, optionally state what breaks without it.

**Practice:** Which AWS object grants EC2 temporary principal credentials? **Answer:** IAM role attached via instance profile. What specifies S3:GetObject permission? A role's effective IAM permissions, subject to resource policies/denies.

### 9.3 Log diagnosis

**Answer format:** Quote decisive wording → classify identity/permission/route/port → map to missing element → one verification step.

**Practice:** "Unable to locate credentials" versus "AccessDenied" are **not synonyms**. First lacks usable authentication credentials; second encounters an authorisation denial.

### 9.4 Recommendation / bridge question

**Answer format:** Recommend choice, reason with cost/capacity math, show risks and state assumptions.

**Practice:** Rent three equivalent cloud instances for 120 hours rather than owning three full-time hosts; ₹13,680 vs ₹60,000 monthly, with provider capacity/compliance/network trade-offs.

## 10. Exam guidance, what is tentative, and source limitations [Lecture ~1:13 onward]

| Point in transcript | Confidence/boundary |
|---|---|
| Numerical, missing link, log/scenario and recommendation problems | Directly described as practice question categories |
| Post-midsem/new topics about 60%, earlier about 40% | **Approximate faculty guess; NO fixed split** |
| Exactly 3–4 questions | Faculty initially guessed; students referenced a notice with **six** |
| Students reported 3 questions/30 marks plus 3 questions/10 marks | **Student description of Teams notice, not independent official confirmation** |
| 40-mark comprehensive exam | Repeated in conversation; formal bulletin prevails |
| Open book; watermarked slides/notes | Teacher said **confirm allowed material with BITS faculty/exam team** |
| Full Dockerfile/IaC-writing question? | Lecturer thought unlikely but did not guarantee exclusion |
| Mark/quiz portal and mid-sem make-up grace scores | Administrative discussion **not verified resolved** |
| Additional worked examples | Teacher said uploaded to Teams; **distinct slide deck not attached in chat** |

**Instructor's final study advice:** Prioritise **Kubernetes and capacity management**, then explain concepts to yourself, work problems rather than memorise, practise exact command words and reserve dedicated study time. Learn trade-offs because questions integrate topics.

## 11. Fully answered exam review checklist

**Q1. What changed in cloud workloads?** From generic compute/storage to data-intensive AI/ML, edge, specialised accelerators and environmental constraints.

**Q2. Why bring computation to data?** Reduce copying/transfer of huge data and send back small results.

**Q3. ML lifecycle?** Data preparation, training, evaluation, deployment, monitoring and feedback/retraining.

**Q4. Why edge?** Process closer to source/user for latency, resilience or bandwidth.

**Q5. GPU versus QPU?** Classical parallel arithmetic versus specialised quantum algorithms.

**Q6. What is a qubit?** Quantum state measured probabilistically; not a continuous ordinary classical bit.

**Q7. Neuromorphic vs wetware?** Electronic neural-inspired computation versus biological-neuron experimentation.

**Q8. Photonics?** Optical data transmission or computation with design-specific bandwidth/energy benefits.

**Q9. Green cloud challenges?** Electricity, cooling, water, land and emissions; choices must still meet cost and service needs.

**Q10. Usable RAM/host?** 256 - 16 = **240 GB**.

**Q11. Fleet vCPU?** 90×4+60×8=**840**.

**Q12. Fleet memory?** 90×16+60×32=**3360 GB**.

**Q13. CPU-only and RAM-only hosts?** ceil(840/96)=**9** and ceil(3360/240)=**14**.

**Q14. Binding constraint/total with spare?** RAM; 14+1=**15** hosts, buy **3** beyond 12.

**Q15. One-host failure CPU verification?** 840/(14×32)=**1.875:1**, below 3:1. RAM=14×240=3360.

**Q16. 1.25 memory overcommit result?** 240×1.25=300; ceil(3360/300)=12 active+1 spare=**13** total; buy **1**.

**Q17. Memory reclaim and downside?** Ballooning or swapping; sudden shared memory pressure can cause slowdowns/OOM.

**Q18. Own three hosts monthly?** 3×(600000/48+7500)=**₹60,000**.

**Q19. Rent three for 120 hours?** 3×38×120=**₹13,680**.

**Q20. Break-even hours/month?** (600000/48+7500)/38 = **526.3 hours** per host. Rent for 120h if equivalent.

**Q21. Missing AWS identity?** IAM role/instance profile supplies credentials.

**Q22. Missing permission?** IAM policy and applicable resource/organization policies authorize the operation.

**Q23. Match four errors?** L2→?1 credentials; L1→?2 permissions; L3→?3 routing/endpoint; L4→?4 DB security-group/port.

**Q24. Kubernetes capacity remaining per worker?** 4−0.4−2 = **1.6 vCPU**.

**Q25. Why three Pods Pending?** One 1.5-vCPU-request Pod fits each of three workers; 3 run, desired 6, 3 Pending.

**Q26. How answer Recommend?** Select, justify with evidence, list risk and trade-off.

**Q27. What should be studied most carefully?** The instructor specifically highlighted Kubernetes and capacity; use fully worked scenarios, not memorised names.

## 12. Source-to-chapter audit

| Content spoken November 29 | Section |
|---|---|
| Evolving cloud, compute-to-data | §2 |
| AI/ML training lifecycle, edge/IoT, GPU | §2 |
| Quantum, neuromorphic, photonic | §3 |
| Green cloud, cooling and power | §4 |
| Exam question types and command words | §5 |
| VIMALA 12 hosts, 32 cores, 256 GB, 16 GB reserved | §6 |
| 90/60 VMs, CPU and RAM totals, 3:1 overcommit | §6 |
| Failure, 1 spare, 1.25 memory overcommit | §6 |
| Ownership/rent 600000/48, 7500, 38/h, 120h | §6 |
| Four AWS blanks and L1–L4 error diagnosis | §7 |
| Checkout six replicas across three workers | §8 |
| Exam pattern/marks/printouts/quiz discussions | §10 |
| Study priorities and last lecture guidance | §10 |

**Source gap:** The professor's **new worked-examples slides** from Teams would improve exact fidelity of the AWS architecture picture and original problem text. This reconstruction uses only spoken values and clearly identified derivations. The other earlier PPT contains related concepts but should not be silently substituted for newly uploaded examples.

[Cloud Computing Master Index](README.md) · [Previous Chapter](CHAPTER-12.md) · [IaC Exam Guide](IAC-EXAM-PREPARATION.md)
