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

**Four-node lease exercise:** lecturer discussed existing L1–L4 and incoming L5/L6 (arrival, duration, preemptible). The transcript does not contain an unambiguous complete table, so no unique allocation is invented. **Exam method:** draw node timelines, determine current occupancy at each new lease start, check resource count and preemption flags, use free hosts first, then allowed preemption. State assumptions before deciding acceptance or deferral.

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

## 7. Kubernetes requests, limits, pending Pods and multitenancy [Taught, ~77–98 min]

**CPU request:** scheduler's placement quantity and CPU share under contention. **CPU limit:** CPU usage can be throttled. **Memory request:** placement input; **memory limit:** going over can cause OOM kill, rather than simple CPU-style throttling. A high limit does not automatically evict another workload.

**Worked supplement:** A node has 1000m CPU allocatable. Each Pod requests 500m. Only two such Pods can be admitted by CPU request on that node under the simplified conditions; a third may remain **Pending** even if the first two are currently idle. Read scheduling Events for actual cause.

**Professor's FreshCart vs StaleCart scenario:** Two applications compete for capacity after failure. Relative priority, resource eligibility, QoS and SLA determine outcome; payment alone is not a portable universal Kubernetes scheduling rule. Replica counts in this verbal scenario differ from an earlier FreshCart class: preserve it as a fresh illustrative scenario, not an edit to the canonical architecture.

**Capacity/SLA/cost triangle:** Use measured percentiles (such as P95/P99), workload-specific headroom and explicit budgets. Do not overrequest CPU/memory because the scheduler treats these as reserved placement needs.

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

**Q9. Scheduling types?** Immediate, best-effort, advance reservation; differ by start guarantees/interruption.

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
