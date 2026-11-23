# Chapter 10 — Live VM Migration, QEMU Lab and Capacity Management

**BITS M.Tech Cloud Computing | Prof. Arun Vadekkedhil | 1 November 2026 (2h 10m)**

Sources: November 1 lecture transcript (52 pages); full Cloud_Computing_Slides (2).pdf (271 pages, includes future lectures); ZG527_Lab_Manual_VM_Provisioning_Migration_Capacity.pdf (29 pages). Read [Chapter 9](CHAPTER-09.md) for VM provisioning fundamentals.

**Source rule:** [Taught] means stated in the Nov 1 recording, [Demo] means demonstrated in class, [Manual] means provided in lab instructions but not necessarily performed in class, [Supplementary] means an independently provided explanation. The slide deck was generated November 14, after this lecture, and future slides are not treated as taught.

## 1. Lecture coverage and scope

| Approximate time | Taught content |
|---|---|
| 0–15 min | Reasons for VM migration; hot, cold, storage, and live-with-storage migration; platform compatibility |
| 15–35 min | Xen iterative pre-copy; Hyper-V video; application checkpointing; IP/network questions |
| 35–58 min | **QEMU live-migration demo** in AWS lab (guest resumes at destination) |
| 58–81 min | IaC, declarative desired state, tagging, controls, and migration Rs |
| 81–94 min | Migration failure, rollback, latency, storage dependency and Q&A |
| 94–120 min | Capacity management, SLA, percentiles, demand forecasting, host sizing |
| Final minutes | Exam and later lecture guidance |

**Important boundary:** November 1 included **Lab 2A's initial idle QEMU migration**. The manual's busy-memory and auto-converge experiments were discussed or assigned to try, not established as completed live. Lab 2B (cold/storage), Lab 2C (CloudFormation), Lab 3 (capacity reservations) and Lab 4 (Kubernetes scheduling) remain future/manual exercises.

## 2. VM migration concepts [Taught]

**Original question: Why migrate VMs at all?** The professor identified failing hardware, planned maintenance, load balancing, disaster recovery, movement between clouds, consolidation, cost and performance. Infrastructure administrators often control hypervisor-level live migration; regular EC2 customers cannot simply invoke AWS's internal host live migration.

| Migration type | How it works | Downtime/limitation |
|---|---|---|
| Hot/live | Guest remains active during most RAM/state transfer; brief final switch | Short pause, compatible hosts/storage/network required |
| Cold | Power off VM, move/reconfigure, then start at destination | Outage during transfer/start |
| Live storage | Move or alter disk backing while guest remains running where supported | Storage compatibility, I/O load and consistency |
| Live migration with storage | Coordinate transfer of VM execution and disk blocks | Extra complexity and transfer time |

**Beating-heart surgery analogy:** a live VM keeps operating while most migration happens; the final switchover can still briefly pause processing.

**Teleprompter analogy:** copying a board while it is continually updated requires your copying rate to exceed the update rate to catch up.

**Technical distinction:** A dirty memory *page* is RAM changed since copying. It is not a database “dirty read,” although the professor mentioned the database term as an analogy.

## 3. Complete Xen-style pre-copy stages [Taught; PDF pp.34–37]

**Full question:** How can a running VM be moved while its application keeps changing memory?

1. **Stage 0, pre-migration:** Host A is running; identify need, feasibility and destination candidates.
2. **Stage 1, reservation:** Reserve compatible CPU/memory, virtual devices, network and storage on Host B.
3. **Stage 2, iterative pre-copy:** Copy RAM from A to B while A runs. Repeat only memory pages modified after earlier copies.
4. **Stage 3, stop-and-copy:** Pause A; send remaining dirty pages plus final CPU/device state; hand off network operation.
5. **Stage 4, commitment:** Verify consistent state has reached B, coordinate safe ownership and do not prematurely retire the source.
6. **Stage 5, activation:** Resume guest on B, reconcile network/devices and validate service.

The lecturer sometimes refers to five steps; the slides number **0 through 5**, counting pre-migration as Stage 0.

**Migration time** is the total procedure duration. **Downtime** is the shorter period in which the guest/service is paused during final handoff.

### Dirty pages and convergence

Let M = memory to copy (GiB), B = effective bandwidth (GiB/s), D = dirty-page generation rate (GiB/s).

First pass time = M / B. New dirty data while copying amount R is approximately R × D / B. If D is lower than B, subsequent rounds tend to get smaller. If D is equal or greater than B, iterative pre-copy can fail to converge without throttling, more bandwidth or alternative controls.

**Professor's laundry analogy:** if dirty laundry accumulates faster than the laundry service washes it, the backlog never clears.

### Full worked slide question — 8 GiB

**Given:** 8 GiB RAM, 1 GiB/s transfer bandwidth, 0.2 GiB/s dirty rate, and a 0.3 GiB threshold for final copying.

| Round | Copy amount | Copy time | New dirty amount | Decision |
|---|---:|---:|---:|---|
| Initial | 8 GiB | 8 s | 1.6 GiB | Continue |
| 1 | 1.6 GiB | 1.6 s | 0.32 GiB | Continue |
| 2 | 0.32 GiB | 0.32 s | 0.064 GiB | Stop pre-copy |
| Final | 0.064 GiB | 0.064 s | 0 | Resume |

**Answer:** simplified transfer time = 8 + 1.6 + 0.32 + 0.064 = **9.984 seconds**. Final memory-copy pause = **0.064 seconds or 64 milliseconds**, excluding network/device cutover overhead. The professor walked through these numbers in the November 1 recording, correcting the loose verbal units by the slide's consistent values.

## 4. Hyper-V video and application recovery [Taught]

The professor played a Hyper-V demonstration moving a VM from Hyper-V36 to Hyper-V37 while FTP transfer continued. Progress briefly hesitated around final cutover but did not restart.

**Original question:** Even if infrastructure offers live migration, could the application still break?

**Full answer:** Yes. A VM pause or delayed network response can trigger timeouts, failed transactions, disconnected streams or missed events. The application needs carefully designed retries, idempotent operations, checkpoints or replayable queues. Smooth hypervisor cutover does not guarantee perfect application behaviour.

**Professor's automation example:** a seven-step UIPath/ERP workflow contained expensive ~45–50-minute steps. A late failure restarted all work, wasting hours. A better design records completion of each safe step and resumes from the first unfinished step, validating output and avoiding duplicate side effects.

**Network Q&A:** Guest virtual IPs can stay unchanged on a compatible same-network live migration, even though physical host addresses differ. Cross-network relocation may need IP, route, firewall and endpoint updates. The transcript contains differing blanket statements about IPs; actual behaviour depends on topology.

## 5. Lab 2A — live migration on QEMU [Demonstrated ~35–58 min; lab manual pp.10–14]

**Objective:** Watch execution state of an emulated mini VM move from EC2 Host A to Host B. AWS ordinary EC2 users cannot initiate an underlying live-host migration themselves. QEMU in software emulation mode runs a guest *inside* each EC2 host.

### Exact roles

- **Host A:** source EC2 host.
- **Host B:** destination EC2 host.
- **A1 terminal:** source's emulated VM printing incrementing tick counter.
- **A2 terminal:** controller initiating migration and reading QEMU status.
- **B terminal:** destination QEMU guest waiting for migrated state.

The professor sometimes says “two instances of A”; these were two terminal windows for A, not necessarily two separate EC2 source instances.

### Commands from the manual — not independently executed

The instructor supplied a ZIP of original lab scripts, but that ZIP was **not uploaded to this chat**. Once the actual scripts are uploaded into AWS CloudShell in ap-south-1 and inspected, the manual has these commands:

~~~bash
./demo2a_launch_hosts.sh up
./demo2a_launch_hosts.sh status
~~~

Wait for the installer to create READY inside ~/migdemo. Retrieve destination B's **private IP** from the status output.

~~~bash
# Terminal B:
cd ~/migdemo && DIRTY=0 ./start_guest.sh dst

# Terminal A1:
cd ~/migdemo && DIRTY=0 ./start_guest.sh src

# Terminal A2 (replace placeholder with actual B private IP):
cd ~/migdemo && BW_MB=20 ./migrate.py 172.31.y.y
~~~

**What each means:** DIRTY=0 simulates an idle guest; BW_MB=20 caps migration bandwidth; migrate.py requests and monitors QEMU migration over B's private IP.

### Exact classroom result

**Professor observed:** Source A stopped at **tick 107** and destination B continued at **tick 108**. This demonstrates preservation of guest execution/counter state. It does **not by itself measure or prove zero downtime**.

The manual contains illustrative example output **11,000 ms total migration time and 120 ms downtime**; do not misquote these as measured live on November 1.

### Extension experiments students were asked to explore

**Experiment 2, busy memory [Manual]:** start source/destination with DIRTY=150 and a bandwidth cap of 20 MiB/s. Dirty rate may keep migration from converging; the script may cancel after 150 seconds.

**Experiment 3, auto-converge [Manual]:** set AUTOCONVERGE=1 to throttle guest CPU, slowing dirty-page generation and allowing migration to finish, at a cost to application performance.

**Important:** if a migration was cancelled, restart destination's waiting process before retrying. Use the instructor script and follow the actual manual. For cleanup:

~~~bash
./demo2a_launch_hosts.sh down
~~~

Verify EC2 hosts, disks/security groups are removed to avoid charges. Do not expose this temporary lab network configuration as a production design.

### All seven Lab 2A questions answered

**Q1. Why is downtime smaller than migration time?** Memory is largely copied in the background; downtime covers the final pause. The result fields are total-time and downtime.

**Q2. Why more iterations for busy VM?** Memory written again after transfer has to be resent, increasing dirty-sync rounds and total bytes.

**Q3. Convert dirty-pages-rate to MiB/s.** 4,096 bytes per page, so MiB/s = (pages/s × 4096) / 1,048,576 = pages/s / 256. **Supplementary example:** 6,400 pages/s = 25 MiB/s, higher than a 20 MiB/s network cap, making straightforward convergence unlikely.

**Q4. Why auto-converge? Its cost?** CPU throttling reduces dirty writes; guest work slows and latency may rise.

**Q5. Why retain A after a failed migration?** Source is still the authoritative known-good running VM and enables recovery; retiring it prematurely risks loss.

**Q6. What can block live migration despite a fast link?** Incompatible CPU feature sets or non-migratable passthrough hardware/local storage.

**Q7. Why can't this move an arbitrary running VM across clouds?** Provider hypervisor access, guest hardware profiles, network interfaces, storage formats and policies are not directly interoperable.

## 6. IaC, desired state and migration approaches [Taught ~58–81 min]

**Original question from Sneha:** In production, do we write a new script for every scenario?

**Answer:** The instructor explained that real teams maintain tested, reusable tools and desired-state policies. They use the VIM/controller to keep resource counts and rules aligned with the environment. Lab commands are deliberately manual so students learn the underlying mechanisms.

**Imperative:** how to perform specific actions, step-by-step. **Declarative:** what resulting infrastructure must exist, so a tool figures out the operations/reconciliation. Most modern platforms combine these.

Typical declarations and controls: names, **Owner/Project/Env** tags; image and instance type; first-boot actions; identity/IAM/SCP; allowed regions; quotas/budgets; validation gates; cleanup.

### Six migration R decisions explained

| Strategy | Meaning | Supplementary example |
|---|---|---|
| Rehost | Lift-and-shift mostly unchanged | Move legacy server VM |
| Replatform | Limited infrastructure/platform optimisations | Move compatible DB to managed DB |
| Repurchase | Replace with purchased/SaaS app | Adopt SaaS CRM |
| Refactor / rearchitect | Substantial code/architecture change | Decompose monolith when justified |
| Retain | Keep temporarily as is | Special legacy dependency |
| Retire | Decommission unused service | Remove obsolete duplicate app |

The professor mentioned “six Rs” and spoke the variants restructure/refactor/rearchitect. These labels are not separate extra required choices unless the question specifies a different migration taxonomy.

## 7. Migration failure, rollback and access questions [Taught ~1:21–1:34]

**Q1. Network breaks midway — what happens?** During pre-copy, source A usually continues; migration can abort. During final commitment, recovery is more delicate; robust implementations coordinate ownership and fencing to avoid two diverging active copies. The professor cautioned that migration success is not guaranteed under failure.

**Q2. Why use cold migration instead?** A planned outage allows stopping writes, copying/checking data, validating B and retaining A as rollback. Choose when live dirty-write rate, network link, device/storage compatibility or multi-step cutover is too risky.

**Q3. Target VM says healthy, yet app fails — why?** The professor gave a Florida-to-Midwest data-centre case in which bots could not access shared storage over destination network. VM boot success does not prove filesystem mounts, remote databases, routing, firewall permissions and end-to-end transactions work.

**Q4. What is safe rollback practice?** Keep old VM/configuration for a verified period, avoid simultaneous conflicting writes, obtain user/business confirmation before final retirement.

**Q5. How can automation fail separately from infrastructure?** Bad scripts, timeouts, missing checks and retries can independently break migration, even if network and hosts are adequate. Test gates and reserve a fallback path.

## 8. Capacity management — first lecture [Taught ~1:34–2:00]

**Definition as taught:** Provide enough capacity at the right time and cost to meet demand/SLAs without excessive waste.

**Birthday-party/catering analogy:** Forecast number of adults/children, meal types and headroom. Shortage disappoints guests; massive oversupply wastes money.

**Five main challenges taught:**
1. Unknown/bursty demand: too little capacity causes failures; too much costs money.
2. Automation and control: enforcement of desired resource state.
3. Tenant isolation and security: noisy neighbours or greedy tenants.
4. Scale-up versus scale-out: one bigger machine versus several smaller machines.
5. “Just in case” habit: idle standby and reserved resources can still have carrying costs.

**Planning horizons:** strategic = long-term directions/investment; tactical = monthly/quarterly forecast and allocation; operational = daily/hourly usage and scaling. The lecture's spoken labels were somewhat loose; these standard meanings explain the intended three horizons.

**SLA:** service-level agreement defines service expectations and potentially remedies. Professor cited **five nines** (99.999%) as an example of high availability, not an SLA every provider offers.

**Supplementary mathematical exercise:**

    Minutes/year = 365 × 24 × 60 = 525,600
    Downtime fraction at 99.999% = 1 - 0.99999 = 0.00001
    Allowed downtime = 525,600 × 0.00001
                     = 5.256 minutes/year

This arithmetic assumes a 365-day year; actual SLA scope and exclusions vary.

### P95 and P99 — not average

**Original professor's advice:** Do not size everything using average CPU load. Use high-percentile demand (P95/P99), characterise whether workload is steady, cyclical, bursty or seasonal, forecast growth and add suitable headroom.

**Definition:** P95 is a demand value at/below which roughly 95% of measured samples fall (method-dependent); P99 similarly about 99%. A supplied P95 of 120 vCPUs **does not mean** the VM runs exactly at 120 vCPUs for 95% of the time. The professor clarified that **120 is already given** in the example rather than requiring percentile computation.

### Original worked classroom sizing problem

**Full question:** Online retailer, private cloud. Each physical host offers **48 vCPUs**. Current P95 demand **120 vCPUs**. Expected growth **15%**, additional headroom **25%**, and add **one spare host**. How many hosts?

**Step 1:** Forecast = 120 × 1.15 = **138 vCPUs**.

**Step 2:** With headroom = 138 × 1.25 = **172.5 vCPUs**. Round demanded vCPUs up to at least 173 if counting whole vCPUs.

**Step 3:** Active hosts = ceil(172.5 / 48) = ceil(3.59375) = **4**. Four × 48 = 192 vCPUs available.

**Step 4:** Add one spare for failure/maintenance = **4 + 1 = 5 hosts**.

**Final answer: 5 physical hosts planned.**

**Why not three?** Three hosts have 144 vCPUs, sufficient for forecast 138 but **not** the 25% headroom requirement 172.5.

**Supplementary what-if:** If each host had 64 vCPUs, ceil(172.5 / 64) = 3 active + 1 spare = **4 total**.

### Cloud purchasing caution

The professor used “spot price” loosely when describing buying extra on-demand burst capacity. **AWS On-Demand and Spot are distinct purchase models**; Spot may be interrupted. Capacity selection must reflect required reliability.

## 9. Exam guidance [Taught final minutes]

- **Quiz 2**: focus on AWS concepts.
- **Comprehensive exam**: professor anticipated **scenario-based/problem-oriented** questions.
- **IaC**: be able to read a given script and explain its effects; detailed from-memory script writing was not expected.
- Later scheduling, broader capacity exercises and multi-tenancy were mentioned as upcoming, **not completed** November 1.

## 10. Fully answered exam revision checklist

**1. What is live versus cold migration?** Live transfers running VM state before brief pause; cold powers it off for the operation.

**2. Name four types.** Live, cold, live storage, live with storage (see §2 comparison).

**3. Why migration?** Maintenance, failures, balancing, DR, cloud relocation and cost/performance.

**4. Describe Xen stages.** Pre-migration, reservation, iterative pre-copy, stop-and-copy, commitment, activation.

**5. What is a dirty page?** RAM modified after previous copy; it must be copied again.

**6. When does pre-copy fail to converge?** Dirtying rate at/above effective copy bandwidth, after accounting for overhead.

**7. Why is downtime shorter?** Most memory transfer runs in background; only final consistent state requires suspension.

**8. What did the QEMU demo prove?** Source counter stopped at 107; destination resumed at 108, demonstrating guest-state continuity. It did not establish zero downtime.

**9. What exactly migrated in QEMU?** Nested/emulated mini guest state between two EC2 hosts, not the outer EC2 instances.

**10. Explain DIRTY/BW_MB.** Simulated memory-change workload and transfer cap; high DIRTY reduces convergence.

**11. Auto-converge trade-off?** Throttle guest CPU to reduce changes, decreasing guest throughput.

**12. How convert dirty pages/sec?** For 4KiB pages, divide pages/s by 256 for MiB/s. E.g. 6,400/256=25 MiB/s.

**13. What if network fails?** Keep source until transfer/commit is safe; abort or rollback with fencing and validation.

**14. Why can a migrated VM's app fail?** Remote storage/network, firewall, auth, routing or user-specific configuration can differ.

**15. Why use IaC?** Consistent, repeatable resource construction, policies, tags and safe reconciliation.

**16. Six migration R choices?** Rehost, replatform, repurchase, refactor/rearchitect, retain, retire.

**17. What is capacity management?** Balance service demand, SLA and cost using forecasting and controls.

**18. Explain P95/P99.** High-percentile measured demand thresholds, useful for peak-aware planning rather than average alone.

**19. What is five-nines downtime/year?** 5.256 minutes under 365-day simplified calculation, not universal service guarantee.

**20. Solve 120-vCPU sizing.** 120 × 1.15 × 1.25 = 172.5; ceil(172.5/48)=4 active; +1 spare=**5 hosts**.

**21. Why not overprovision?** Idle, reserved and standby capacity can cost money; justify headroom based on risk/SLAs.

**22. What was not demonstrated this lecture?** Manual's busy QEMU and auto-converge experiments, AWS cold/storage migration, CloudFormation, reservations and K8s scheduling. Multi-tenancy was future scope.

## 11. Coverage and asset audit

| November 1 source item | Status in this chapter |
|---|---|
| Migration definition, types, motivations, provider control | Explained §2 |
| Xen stages, dirty-rate convergence | Explained §3 |
| Hyper-V FTP video; temporary pause and app recovery | Explained §4 |
| **Class QEMU success: 107 → 108** | Reproduced and interpreted §5 |
| Manual Lab 2A commands and seven questions | Detailed/answered §5 |
| Student Q&A on IaC scripts and desired state | §6 |
| Migration Rs and operational guardrails | §6 |
| Rollback/IP/network/storage Q&A | §7 |
| Capacity five challenges and SLA, P95/P99 | §8 |
| **120 vCPU, 15%, 25%, 48/host, +1 spare = 5** | Fully worked §8 |
| Quiz 2, comprehensive exam, script-reading guidance | §9 |
| Later labs/deck sections | Marked future, not presented as taught |

**Optional missing artifact:** the professor's original scripts ZIP (including demo2a_launch_hosts.sh, start_guest.sh and migrate.py). The manual is enough for conceptual and command-level coverage, but line-by-line review of the *actual script implementation* requires that ZIP. The separate third-party Hyper-V video file is also not attached; its demonstrated behaviour is described in the transcript. No cloud commands were executed while preparing these notes.
