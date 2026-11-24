# Chapter 11 — VIM, Workloads, Scheduling, Capacity and SLAs

**BITS M.Tech Cloud Computing · Prof. Arun Vadekkedhil · November 15, 2026 · 2h 10m 55s**

**Basis:** November 15 transcript; previously provided full Cloud Computing PPT (includes future lectures). **[Taught]** indicates material discussed; **[Supplementary]** denotes an added illustrative explanation. No capacity lab was demonstrated live on November 15. [Previous chapter](CHAPTER-10.md) · [Separate IaC Exam Guide](IAC-EXAM-PREPARATION.md)

## 1. Virtual Infrastructure Manager (VIM) and OpenNebula [Taught, first 20 min]

**Original question:** Does VIM replace a Virtual Machine Monitor (VMM)/hypervisor? **No.** VIM orchestrates placement, quotas, networking, images, VM lifecycle and monitoring; the hypervisor performs the actual execution of the guest. **Professor's orchestra analogy:** the conductor coordinates musicians but does not play every instrument. OpenNebula communicates with appropriate hypervisor drivers or public-cloud APIs; requests can fail for unavailable host resources or permissions. "Desired state" in IaC does not guarantee actual capacity.

**Video shown:** OpenNebula **Sunstone** administrator and cloud/end-user views; example backends included KVM, vCenter, LXD, AWS and Azure; quotas, security groups, virtual networks, datastores, marketplace images, VM templates, virtual datacentres and OneFlow services. A Windows VM was instantiated from a template in the video. This was not a live BITS installation.

**Comparison:** OpenNebula is an infrastructure-management/cloud platform; OpenStack is a broader open-source infrastructure-cloud stack; vCenter and CloudStack serve related but different purposes. The lecturer's cars/suits/commuting analogies emphasised evaluating **budget, operations skills, requirements and lock-in**.

**Exam nuance:** If a question specifies "one physical core = one vCPU" or another conversion, use **its stated assumption**. A vCPU is not universally identical to a physical core.

## 2. Cloud workload definition and types [Taught]

A **workload** is a unit of software/application work requiring processing, time, data and infrastructure to meet an objective. Classify by (a) CPU/memory/I/O/GPU intensity, (b) steady/bursty/periodic/seasonal arrival, (c) latency/security/data location and SLA, (d) VM/container/serverless deployment, (e) preemption tolerance and checkpointing.

**FreshCart example [Supplementary]:** customer-facing API traffic needs responsive service; midnight sales reports can run as scheduled batch. **Car versus taxi analogy:** committed infrastructure may make sense for predictable sustained use; usage-based capacity may make sense for intermittent work. Pricing/availability varies by product, so this is a decision framework, not a universal price rule.

**Anatomy taught:** **Lease → Application → Job → Task.** A lease expresses time/resource allocation; the application is the whole service; jobs and tasks decompose work. The professor's lease model uses **start/arrival, duration and preemptible yes/no**. Actual cloud billing contracts need not use exactly this research-scheduler lease structure.

**Resilience:** A cloud job that may be interrupted should support safe checkpoints, replay, external state or idempotent restart, where applicable. Not every virtual machine can be arbitrarily suspended by every cloud manager.

## 3. Why IaC desired state may not be achieved [Taught]

**Professor's unlimited-buffet question:** If the declared specification asks for four VMs, must all four be delivered? **No.** The scheduler is constrained by CPU/RAM capacity, quotas, availability zone, compatibility, policies, permissions and budget. A declarative specification tells a controller **what is wanted**, not an unconditional promise to provide it.

**Supplementary example:** Four requested 2-vCPU VMs require 8 allocatable vCPUs. If only 4 eligible vCPUs are available, at most two fit under the simple assumption. Remaining requests can queue/fail; fix capacity, placement requirements or honest sizing rather than declaring that the YAML itself creates resources magically.

## 4. Bin packing numerical — First Fit and First Fit Decreasing [Taught, ~48–59 min]

**Original problem:** Three hosts H1/H2/H3 each have **10 units** capacity. Jobs arrive in order **4, 5, 6, 3, 2**. Compare First Fit and First Fit Decreasing (FFD).

**First Fit:** Try jobs in arrival order, using the first host that has space:

| Job | Host chosen | Loads after placement |
|---|---|---|
| 4 | H1 | H1=4 |
| 5 | H1 | H1=9 |
| 6 | H2 | H1=9, H2=6 |
| 3 | H2 | H1=9, H2=9 |
| 2 | H3 | H1=9, H2=9, H3=2 |

**First Fit = 3 hosts.** Even though the total demand is 20, the fragmentation means three hosts.

**FFD:** Sort descending to **6, 5, 4, 3, 2**, then apply First Fit:

| Job | Host chosen | Loads after placement |
|---|---|---|
| 6 | H1 | H1=6 |
| 5 | H2 | H1=6, H2=5 |
| 4 | H1 | H1=10, H2=5 |
| 3 | H2 | H1=10, H2=8 |
| 2 | H2 | H1=10, H2=10 |

**FFD = 2 hosts**, so one host is saved for this problem. FFD is a **heuristic** and does not always deliver the mathematical optimum for every instance.

## 5. Scheduler filtering, scoring and leases [Taught, ~60–77 min]

**Filter:** discard candidates lacking allocatable CPU/memory, required zone, image/hypervisor compatibility, or required policies. **Score:** rank eligible nodes using placement/cost/efficiency preferences. **Bind:** assign to selected node. If none qualifies, request remains Pending/queued or fails depending on platform. Preemption is policy-driven, not unconditional.

**Three scheduling modes:**

| Mode | Classroom example | Technical interpretation |
|---|---|---|
| Immediate | Last-minute ticket | Request resources now, subject to capacity |
| Best effort | Goods trains waiting for tracks | Run when space exists; may wait/be interrupted |
| Advance reservation | Seat booked for a future trip | Capacity designated for a later start/duration |

These teaching modes should not be conflated precisely with AWS price models. **On-Demand**, **Spot** and **On-Demand Capacity Reservations** have specific separate conditions; Spot can be interrupted.

### Four-node lease scheduling — FULL original PPT problem and worked analysis [PPT PDF p.118; Lecture ~1:17]

**Original slide question (all values transcribed from PDF page 118):** A cloud provider has a **four-node cluster** to accept workloads. A lease is described by **start time**, **duration** and whether it is **pre-emptable**. The service provider has L1–L4 allocated to the indicated nodes. Two new workloads **L5 and L6** arrive. Decide whether each can be accepted, whether anything must be preempted, and what assumptions the answer depends on.

| Node | Existing lease | Start | Duration | Preemptible? | Expected occupied interval if "now" = 1 PM |
|---|---|---|---|---|---|
| Node 1 | L1 | 1:00 PM | 1 hour | **Yes** | 1–2 PM |
| Node 2 | L2 | 1:30 PM | 1 hour | **No** | 1:30–2:30 PM |
| Node 3 | L3 | 1:00 PM | 3 hours | **No** | 1–4 PM |
| Node 4 | L4 | **Now** | 2 hours | **No** | 1–3 PM |
| Unassigned | **L5** | **Now** | 1 hour | **No** | Requests 1–2 PM |
| Unassigned | **L6** | **1:30 PM** | 2 hours | **Yes** | Requests 1:30–3:30 PM |

**What the PPT does and does not specify:** It lists the lease attributes, but **does not supply a full scheduling policy, priority order, preemption/restore policy, or an explicit numerical value for "now."** The professor spoke of taking **now ≈ 1 PM** in this discussion. For an exam-style evaluation below we assume **now = 1:00 PM**, each lease requires one whole node, existing **non-preemptible** reservations must be honoured, and preemption of L1 is *permitted* but requires a chosen policy.

#### Step 1: First draw the commitments before admitting L5 or L6

~~~text
Time             1:00       1:30       2:00       2:30       3:00       3:30       4:00
Node 1 / L1      [====================]                               1–2 PM, can preempt
Node 2 / L2                 [====================]                     1:30–2:30, cannot preempt
Node 3 / L3      [==================================================]  1–4 PM, cannot preempt
Node 4 / L4      [==================================]                  1–3 PM, cannot preempt
New L5          [====================]                                  1–2 PM, cannot preempt
New L6                      [==================================]       1:30–3:30, can preempt
~~~

The diagram is schematic; **rows are requests/commitments, not an already valid combined schedule**.

#### Step 2: Can non-preemptible L5 run immediately at 1 PM?

At 1 PM:
- **Node 1:** occupied by L1 (but L1 is marked *preemptible*).
- **Node 2:** free **only until 1:30 PM**, when protected L2 must start. L5 needs a **continuous 1 hour**, so Node 2 cannot safely run L5 1–2 PM without violating its non-preemptible nature or L2's reservation.
- **Node 3:** occupied by non-preemptible L3.
- **Node 4:** occupied by non-preemptible L4.

**One possible admission decision:** If scheduling policy permits L5 to take precedence over preemptible L1, suspend/evict **L1 on Node 1**, then allocate **L5 to Node 1 from 1–2 PM**.

**Important nuance:** The PPT does **not** state that L5 *must* outrank L1. If policy prohibits preempting L1 or requires L1 to retain service, immediate admission of L5 may be rejected/deferred. **Preemptible = eligible to be interrupted; not automatically interrupted.**

#### Step 3: Can L6 start at its requested 1:30 PM?

Under the **L5-admitted-on-Node-1** scenario, at 1:30 PM:

| Node | Occupant at 1:30 PM | Can it be displaced to start L6? |
|---|---|---|
| Node 1 | L5 (1–2, **not preemptible**) | No |
| Node 2 | L2 (1:30–2:30, **not preemptible**) | No |
| Node 3 | L3 (1–4, **not preemptible**) | No |
| Node 4 | L4 (1–3, **not preemptible**) | No |

**Result: L6 cannot be guaranteed admission at 1:30 PM in this scenario.** L6's own **Yes** flag permits *L6* to be interrupted after starting; it does not authorize L6 to interrupt other workloads. If **L5 was not admitted** and L1 remains, L1 is still the only presently preemptible existing lease; admitting L6 would then require a policy allowing L1 to be displaced and L6 to use that node.

#### Step 4: What happens to preempted L1 and delayed L6?

The slide does **not specify** a preempted-job resume rule (resume from saved checkpoint, restart, extend duration, or lose its remaining service). Accordingly, we **cannot compute a unique completion time for L1**.

If L6 may **start late**, it could use a node released later (e.g. Node 2 after L2 finishes at 2:30 PM), provided scheduler policy permits the delayed start, resources remain available, and any preempted L1 obligations are respected. That is **not** the same as satisfying L6's requested 1:30 PM start.

#### Full exam-style answer

**Assuming now = 1 PM and 1 node/lease:** L5 needs an uninterrupted node 1–2 PM. Node 2 is free for only 30 minutes and cannot accommodate it. If preemption policy allows it, L1 can be displaced on Node 1 and L5 can run there 1–2 PM. At 1:30 PM, L5, L2, L3 and L4 occupy all four nodes and none is preemptible, so **L6 cannot start then**, even though L6 itself is preemptible. L6 must be deferred/rejected, or a *different* admission policy must be stated. The PPT does not specify priority/resumption rules, so do not present a single global schedule as uniquely mandated.

**Exam traps:** (1) "preemptible Yes" describes the lease that **can be interrupted**, not whom it may interrupt; (2) Node 2's 1–1:30 PM gap is **insufficient** for non-preemptible L5; (3) existing future reservations must be considered even if a node is idle now; (4) state what "now" means; (5) if asked for guaranteed admission with no preemption policy, explain why the slide's data alone are insufficient to infer priorities.

**Illustration [Supplementary]:** Think of four meeting rooms. Room 2 is free only 1–1:30 PM because of a confirmed 1:30 booking; you cannot offer it to someone needing an uninterrupted full hour. You might move an interruptible meeting from Room 1, but only if organisational priority rules permit that change.



## 6. Amdahl's Law — fully worked [Taught, ~65 min]

**Original example:** Job takes **100 minutes** on one processor; **10 minutes serial**, **90 minutes parallel**. How long with 10 and 100 processors?

    Runtime(N) = 10 + (90 / N) minutes
    Speedup(N) = 100 / Runtime(N)

| Processors | Runtime | Speedup |
|---:|---:|---:|
| 1 | 100 min | 1.00× |
| 10 | 10 + 9 = **19 min** | 100/19 = **5.26×** |
| 100 | 10 + 0.9 = **10.9 min** | 100/10.9 = **9.17×** |
| Very large N | Approaches **10 min** | Approaches **10×** |

More workers cannot remove serial 10 minutes. **Transcript correction:** the lecturer accidentally says "10.9 hours" in one sentence; with the given data the unit is **minutes**.

## 7. Kubernetes requests, limits, Pending Pods and multitenancy — complete beginner explanation

**Question being answered:** When multiple applications share a limited number of worker machines, how does Kubernetes decide what fits, what it can consume, and what happens when capacity runs out?

**Sources:** November 15 lecture (~77–98 min), supplied full PPT slide **Requests vs Limits**, and Lab 4 in the instructor manual (pp.23–25). The professor did not execute Lab 4 on November 15. Added hypothetical examples are labelled supplementary.

### 7.1 First understand the infrastructure

- **Cluster:** Kubernetes-managed group of machines.
- **Node:** machine/VM that runs application Pods.
- **Pod:** Kubernetes deployable unit containing one or more containers.
- **Scheduler:** chooses an eligible node for a new Pod. The node's kubelet and runtime actually start containers.
- **Allocatable:** capacity remaining for Pods after reserving system/Kubernetes needs.

**Analogy (supplementary):** A hotel booking desk assigns rooms based on reservations. Just because guests are outside their rooms does not mean the hotel can promise the rooms to extra guests.

### 7.2 Requests and limits are different

The supplied Lab 4 has nginx Pods using this resource specification:

~~~yaml
resources:
  requests:
    cpu: '500m'
    memory: '128Mi'
  limits:
    cpu: '1000m'
    memory: '256Mi'
~~~

| Field | Meaning | Common misunderstanding |
|---|---|---|
| CPU request 500m | Scheduler accounts for **half a CPU** | Does not mean constantly consuming 500m |
| CPU limit 1000m | Runtime restricts CPU to **one CPU-equivalent** | Does not mean whole CPU reserved for placement |
| Memory request 128Mi | Scheduler accounts for **128 MiB** | Not the maximum memory allowed |
| Memory limit 256Mi | Memory usage is limited; exceeding it when not reclaimable may cause **OOMKilled** | Not normal CPU-style throttling |

**Unit conversion:** 1000m = 1 CPU, 500m = 0.5 CPU, 100m = 0.1 CPU. CPU and memory request values guide scheduling; limits are runtime ceilings. Actual usage is a separate measurement.

### 7.3 Why a Pod stays Pending even when actual CPU usage is low

**Full worked question (supplementary):** One node has **1000m CPU allocatable** and enough memory. Pods A, B and C each request 500m. Can all three be placed?

1. Node has 1000m.
2. Place Pod A: remaining request-accounted CPU = 1000 - 500 = **500m**.
3. Place Pod B: remaining = 500 - 500 = **0m**.
4. Pod C requests 500m and cannot fit on this node; if no other eligible node exists, it **remains Pending**.

~~~text
Node total: [ Pod A: 500m ][ Pod B: 500m ] 1000m accounted
Pod C:    [ 500m ] -> cannot fit by requests
~~~

**Why?** A and B may be idle *now*, but can suddenly become busy. The scheduler accounts for declared requests rather than trusting instantaneous utilisation.

**PPT's actual worked values:** A node with 2 vCPU physical capacity has about **1.9 CPU allocatable**, i.e. 1900m. Three 500m Pods = 1500m fit, but four = 2000m exceed 1900m, so the fourth cannot fit on that node.

**Lab manual actual exercise:** Scale 2 replicas to **10** while each Pod requests 500m => **5000m = 5 CPUs requested**. The manual's illustrative result is roughly **6 Running / 4 Pending** across two small workers, depending on capacity and other workloads. Scheduler Events may report **Insufficient cpu** or control-plane taints. Lowering the request to 100m can let more Pods fit **on paper**, but may introduce runtime contention if the real workload needs more.

**How to investigate:** Run `kubectl get pods`, then `kubectl describe pod POD_NAME` and inspect **Events** for Insufficient cpu, Insufficient memory, untolerated taints, topology or affinity. Pending has other causes; lack of CPU is just the scenario being taught.

### 7.4 When a Pod uses more than its request or limit

**Question:** A Pod requests **500m CPU** and is limited to **1000m**. What if its process wants 800m? What if it wants 1500m?

- **800m needed:** can be used if capacity is available, because 500m request is *not* a hard cap.
- **1500m needed:** 1000m CPU limit may **throttle** execution, causing slower processing/timeouts.
- **More than 256Mi memory:** if the memory cannot be reclaimed, the container can be **OOMKilled**. This is not ordinary CPU throttling.

**Professor's mobile FUP analogy:** a mobile subscription can slow after an allowance. This helps explain how throttled CPU can harm response-time SLAs. Do not equate a CPU request with a monthly data allowance, and do not apply the same behaviour to memory.

### 7.5 What multitenancy and noisy neighbour mean here

**Infrastructure multitenancy:** FreshCart and StaleCart may share cluster hosts, CPU, memory and networking. A **noisy neighbour** is one tenant/workload whose heavy consumption degrades another tenant's performance. This is distinct from SaaS tenant-data security: one involves resource contention, the other isolation of customer information.

**Student's question (~1:32):** If requests from several organisations are distributed among Pods and capacity is strained, how can we know whether our workload or another tenant will be affected?

**Professor's central answer:** There is no fixed winner. Scheduling policy, resource availability, priority and SLA obligations determine the outcome.

### 7.6 FreshCart versus StaleCart — professor's original illustration (~1:33–1:37)

| Application | Verbal workload split | Total |
|---|---|---:|
| FreshCart | Approximately **4 API + 2 DB + 1 cache** | **7** |
| StaleCart | Approximately **3 API + 4 DB + 1 cache** | **8** |

The professor sometimes called these **nodes**, but the example is about workload/service copies competing for cluster resources; it does not prove there are fifteen dedicated physical worker nodes. The class's seven-copy FreshCart composition also differs from Chapter 7's earlier illustrative application, so do not merge them silently.

**Full question:** A cluster/node fails. FreshCart pays more than StaleCart. Must Kubernetes remove StaleCart Pods to bring FreshCart back?

**Step 1 — recover from failure:** controllers detect missing/unavailable desired Pods and try to create replacement Pods.

**Step 2 — try spare capacity first:** scheduler filters available nodes. If a host has enough requested CPU/memory and satisfies taints/affinity/policy, replacement can be placed without harming StaleCart.

**Step 3 — no spare capacity:** professor discussed protecting a priority/SLA workload, throttling another service or accepting degraded FreshCart performance. **Technical clarification:** standard Kubernetes does not throttle or evict arbitrary neighbours merely because an application *pays more*. Explicit priority/preemption/resource controls must be configured; eviction of eligible lower-priority Pods is possible only under relevant policy and constraints.

**Step 4 — service impact:** If a high-priority Pod still cannot be scheduled, it can remain Pending. If the application operates with fewer replicas or CPU is throttled, response time may worsen. A Running Pod is not proof of meeting the application's SLA.

**Answer:** FreshCart's higher payment may translate into configured contractual priority, but no automatic universal rule guarantees FreshCart wins. The professor compared the VIM to a crowd-control manager deciding whom to serve based on available resources, priority and penalties.

### 7.7 Capacity, SLA and cost triangle

- **Over-request CPU/memory:** Pods can be Pending while real usage is low; additional nodes and costs may be unnecessary.
- **Under-request:** scheduler places too many Pods together; at peak demand, performance can degrade and memory pressure can trigger eviction.
- **Too-low CPU limit:** throttling reduces throughput and can violate response-time objectives.
- **Too-low memory limit:** OOMKilled causes restart/service instability.
- **Extra redundancy/headroom:** protects service during failures/spikes but costs money.

**Right-sizing [Lecture + supplementary clarification]:** measure real workload utilisation/peaks and P95/P99 distributions, select requests/limits based on application behaviour and service objectives, load-test, and review monthly. Percentiles are measurements, not a universal formula or guarantee.

### 7.8 Full-answer exam questions

**Q1. A node has 1000m CPU and three Pods request 500m each. How many fit?** Two (1000/500=2); the third remains Pending if there is no other eligible node.

**Q2. Why can a Pod be Pending while CPU utilisation is low?** Existing Pods' *requests* use all allocatable accounting, even if actual CPU use is temporarily low. Check scheduler Events for the exact reason.

**Q3. Is 500m request a maximum?** No. An application may use more when CPU is available, subject to its configured limit and contention.

**Q4. CPU limit versus memory limit?** CPU over limit can be throttled; un-reclaimable memory use exceeding limit can cause OOMKilled.

**Q5. Does FreshCart paying more force Kubernetes to kill StaleCart?** No. First check spare capacity; only configured scheduling/preemption and actual policies permit displacement.

**Q6. What is a noisy neighbour?** A colocated tenant/workload consuming shared resources and harming another's performance.

**Q7. Why not always lower requests to solve Pending Pods?** Underestimated requests can overpack nodes and lead to contention, latency and memory pressure.

**Q8. Why do capacity, SLA and cost conflict?** Reserving too little risks unmet SLAs; reserving too much wastes money. Right-sizing balances real demand, resilience and cost.

**Q9. Was Lab 4 performed on November 15?** No. The instructor discussed concepts and directed students to study/demonstrate the lab independently.

**Source boundary:** Classroom explanations of resource throttling and priority were conceptual; the stricter scheduling/runtime behaviour above is a technical clarification using the supplied slides and manual, not a claim that every mechanism was shown live.

## 8. SLA vs SLO vs SLI [Taught, ~1:38–1:54]

**SLA = Service Level Agreement:** customer/provider commitments, scope and remedies. **SLO = Service Level Objective:** quantifiable target (e.g. at least 99.9% successful valid API requests in a month). **SLI = Service Level Indicator:** actually measured service level (e.g. 99.95% successful valid requests measured).

**Supplementary measurement:** API SLI = successful eligible requests / all eligible requests × 100. An SLI of 99.95% satisfies an SLO target of 99.9% under the same measurement definitions, but contractual SLA compliance still depends on exclusions/windows.

**Availability worked example:** For five nines, 99.999%, over a 365-day year:

    Minutes in year = 365 × 24 × 60 = 525600
    Unavailable fraction = 1 - 0.99999 = 0.00001
    Downtime budget = 525600 × 0.00001 = 5.256 minutes/year

Redundancy for server/zone failure is **planned risk buffer**, not automatically waste. The lecturer's grocery/stocking analogy contrasts justified spares with overprovisioning.

## 9. Fully answered exam checklist

**Q1. VIM or hypervisor actually runs the VM?** Hypervisor; VIM coordinates and issues instructions through drivers/APIs.

**Q2. What does OpenNebula Sunstone show?** Admin/user interfaces, hosts, images, networks, quotas and VM templates/actions; the professor played a video rather than installing OpenNebula.

**Q3. What characterises a workload?** Resource intensity, arrival pattern, SLA/latency, deployment model and interruptibility.

**Q4. Lease/application/job/task?** Resource-time arrangement → business system → work unit → execution steps.

**Q5. Why might desired replicas not run?** Insufficient CPU/memory, quota, compatible hosts or permission; declarative code cannot eliminate constraints.

**Q6. First Fit result for 4,5,6,3,2?** H1=9, H2=9, H3=2: **3 hosts**.

**Q7. FFD result?** 6+4 on H1 and 5+3+2 on H2: **2 hosts**.

**Q8. Scheduler sequence?** Filter candidates, score eligible choices, bind; Pending/denied if no candidate.

**Q9. Scheduling types?** Immediate, best-effort, advance reservation; differ by start guarantees/interruption. **Original four-node L1–L6 lease numerical:** See the complete slide-derived scenario and conditional admission analysis in §5.

**Q10. Amdahl 10 workers?** 19 minutes, speedup about 5.26×.

**Q11. Amdahl 100 workers?** 10.9 minutes; speedup about 9.17×; maximum theoretical 10×.

**Q12. CPU requests versus limits?** Requests affect placement; limits constrain use. CPU throttles; memory exceeding limit may OOMKill.

**Q13. Why Pending?** No eligible capacity or violated placement requirements. Inspect scheduler Events.

**Q14. Who wins in multi-tenancy?** Depends on stated priority, policies, workloads and available resources, not one universal answer.

**Q15. SLA, SLO, SLI?** Contract, measurable target, observed measure.

**Q16. Five nines annual downtime?** About 5.256 minutes under simple 365-day assumption.

## 10. Exam guidance and source audit [Taught near end]

The professor described a **40-mark, open-book, analysis/scenario-based comprehensive exam** resembling mid-sem format; question count was uncertain. **Numerical questions expected.** Calculators only if allowed by official BITS rules. He explicitly said full **coding/IaC-script-writing questions would be avoided**. Understanding an existing configuration is still useful exam preparation, but is **not a promise that IaC code interpretation will definitely appear**.

He advised carrying selectively indexed, permitted notes; he said to follow official requirements such as binding materials and not rely on unapproved loose pages. A planned November 29 scenario review was discussed but not yet delivered in this transcript.

**Audit:** VIM and OpenNebula video (§1); workload profiling and leasing (§2); desired state (§3); bin packing (§4); scheduling (§5); Amdahl (§6); Kubernetes requests/limits and noisy neighbours (§7); SLI/SLO/SLA and availability (§8); exam guidance (§10). **Lab 3 capacity demo was suggested for self-study, not executed live in this recording.**

[Cloud Computing Master Index](README.md) · [IaC Exam Reading Guide](IAC-EXAM-PREPARATION.md)
