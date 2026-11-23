# Chapter 9 — Virtual Infrastructure Management, VM Provisioning and VM Migration

**BITS M.Tech Cloud Computing ZG527 | Prof. Arun Vadekkedhil | October 25, 2026**

**Sources:** (1) October 25 lecture transcript, recording 1h 56m 56s; (2) Cloud_Computing_Slides (2).pdf, **271 PDF pages**; (3) ZG527_Lab_Manual_VM_Provisioning_Migration_Capacity.pdf, **29 pages**, dated October 24. **Important:** Slide deck generated November 14, after the recorded lecture, and contains many future topics. The lab manual describes **six labs across Sessions 10–13**, not six labs performed October 25.

**Notation:** **Taught** = transcript describes it; **Demonstrated** = professor walked through it; **Slide-only** = supplementary slide content, not necessarily taught; **Manual-only** = future/independent lab instructions; **Supplementary** = a newly constructed teaching illustration. Do not treat illustrative numbers as actual execution evidence. [Previous: Chapter 8 — Cloud Service Models](CHAPTER-08.md).

## 1. Why manage virtual infrastructure? [Taught, ~5–35 minutes; slides PDF pp.8–15]

### 1.1 One VM is not an application

**Original question:** If we can create a virtual machine using the AWS console in a minute, why do we still need Virtual Infrastructure Management (VIM)?

A modern application may require a web tier, API tier, database, cache, load balancer, storage, network and identity resources. **Virtual Infrastructure Management** coordinates virtual machines over a pool of physical resources, selects capacity, enforces rules, monitors health, secures services, manages cost and returns resources to the pool.

**Professor's analogy:** Managing one child differs from managing several children who interact. Likewise, managing one standalone VM differs from managing multiple collaborating resources. A VIM is not automatically sufficient: SRE/DevOps staff design the policies, capacity and operational safeguards that it enforces.

**Supplementary example:** FreshCart runs 2 web replicas, 3 API replicas, 1 cache and 1 DB. If an API node fails, an operator must understand available capacity, placement policy, endpoint access, cost and recovery. Merely clicking Launch does not solve those dependencies.

### 1.2 VIM vs hypervisor vs IaC vs cloud-init

| Component | Actual job | Example |
|---|---|---|
| Hypervisor | Runs and isolates VMs on physical hosts | Xen, KVM |
| Virtual Infrastructure Manager | Manages VM lifecycle, capacity, images and networks across hosts | VMware vSphere, OpenNebula |
| Infrastructure as Code (IaC) | Declares resources/configuration for repeatable creation | CloudFormation, Terraform |
| Container orchestrator | Schedules/reconciles containers across nodes | Kubernetes |
| cloud-init | Runs guest-OS startup setup based on metadata and user-data | Install nginx on newly launched Ubuntu |

Do not confuse an AMI image with IaC declaration or confuse cloud-init with a cloud control-plane scheduler.

### 1.3 Private cloud, public cloud and quotas

**Taught:** Private cloud capacity is bounded by a known physical pool. Public cloud is more elastic and looks almost unlimited, but still has account quotas and occasional insufficient-capacity constraints. Resources need allocation policies, advance reservations for time-sensitive use, and cost controls.

**Professor's Konkan Railway analogy:** A railway with constrained track sections must schedule trains and sometimes let a high-priority train pass first. Similarly, a cloud scheduler arbitrates scarce compute capacity. **Preemption** can interrupt lower-priority work, but a running VM or stream must be able to preserve/recover state; otherwise interruption may lose data or work. Scheduling, guest CPU preemption and whole-VM migration are different operations.

**Professor's staffing analogy:** Hiring a large team before a project is certain wastes money if the project is delayed. Reserving cloud resources without forecasting demand similarly wastes budget. Tags, quotas, ownership and cleanup are part of engineering.

### 1.4 Declarative configuration and reconciliation

**Full question:** Desired: three application replicas. Actual: two healthy replicas. What should a controller do, and is success guaranteed?

The controller observes the missing replica and **tries to schedule or replace one**. If no eligible host, quota or network is available, desired state stays unmet. IaC/declarative configuration expresses the *goal*; controllers repeatedly compare **desired versus observed** state. The professor compared this to project review meetings correcting variance between plan and reality.

    Desired = 3
    Observed = 2
    Shortfall = 3 - 2 = 1
    Reconciliation = attempt to create 1 missing replica

## 2. VM lifecycle and EC2 states [Taught ~36–43 minutes; slides pp.16–18]

### 2.1 Organisational lifecycle

**Question:** Describe the lifecycle from needing a VM to relinquishing its resources.

1. **Request** machine requirements (OS/image, CPU, RAM, network, storage, role).
2. **Validate/approve** identity, permissions, quota and host capacity.
3. **Provision and bootstrap** the machine and application setup.
4. **Operate/monitor** health, backup, patching, security and scale.
5. **Release** VM and dependent resources when no longer required.

### 2.2 EC2 state transitions

    pending --> running --> stopping --> stopped
                   |                       |
                   |                       +--> start --> pending
                   +--> shutting-down --> terminated

**pending:** instance placement/boot in progress. **running:** VM powered on; it may still be installing packages and therefore *not application-ready*. **stopped:** compute is stopped but EBS disks/snapshots may still cost money. **terminated:** instance is retired; volume retention depends on deletion settings. **reboot** is not stop/start. **Hibernate** (if supported) saves guest memory to disk before stop.

**Professor's conference-room preemption analogy:** If someone urgently needs a booked room, you may need a short pause to save work and leave safely. Similarly, applications may require graceful shutdown/checkpointing before forced interruption. Not every long-running stream can safely pause.

### 2.3 First-boot versus every-boot configuration

**Original classroom question:** Which configuration should happen once and which repeatedly? A class member suggested security patches, but the professor clarified these are not a one-time lifetime responsibility.

**Answer:** (1) one-time setup: initial toolchain and stable machine role; (2) boot-time setup: start required services and restore transient settings; (3) periodic/as-needed changes: approved security updates, credentials and application refreshes. **Technical precision:** default cloud-init shell user-data runs **at first boot once per instance**, not automatically on each reboot. Other cloud-init modules/configurations may use different frequencies. Production patching should be controlled, not indiscriminately upgraded at every boot.

## 3. How VM provisioning really works [Taught ~43–60 minutes; PDF pp.19–26]

### 3.1 From empty VM to working server

**Full question:** A user requested an EC2 instance. What work occurs before it can serve an HTTP request?

1. **Validate:** AWS checks effective permissions (IAM and organisational SCP), quotas, parameters.
2. **Place:** choose eligible physical capacity / Availability Zone.
3. **Image:** prepare root disk from an AMI-backed snapshot.
4. **Network:** allocate interfaces/private IP, subnet, security group.
5. **Boot:** start the VM.
6. **Contextualise:** cloud-init inside VM reads metadata/user-data; installs/configures software.
7. **Health:** verify platform instance status and *separate* application readiness.

**Lecture-specific limitation:** The BITS AWS lab restricted instance types with organisation policies; this does **not** mean other EC2 types are prohibited for all AWS accounts.

### 3.2 Define every image/config term

| Term | Meaning |
|---|---|
| **AMI (Amazon Machine Image)** | EC2 boot-image metadata plus backing disk snapshot(s), used to create new instances |
| **EBS snapshot** | Persistent disk-block snapshot; **not live RAM/CPU state** |
| **Bootstrap** | Start from relatively plain image and install/configure during first boot |
| **Golden image** | Reusable preconfigured disk image with software already installed |
| **User-data** | Startup text/script attached to launch request |
| **cloud-init** | Guest program reading metadata and user-data and performing setup |
| **Image template** | Prebuilt disk content, e.g., AMI |
| **IaC template** | Declarative resource configuration, e.g., CloudFormation |

**Important correction:** A transcript explanation loosely refers to memory being copied by a snapshot, but **an AMI/EBS snapshot does not capture a running VM's RAM**. The supplied slide explicitly says disk only. Preserve the class's takeaway without reproducing that misconception.

### 3.3 Nginx user-data used by Lab 1

From the supplied lab manual, PDF p.6 (shown here as a readable code example):

~~~bash
#!/bin/bash
apt-get update -y
apt-get install -y nginx
echo "<h1>ZG527 demo 1</h1><p>content written at first boot on host $(hostname)</p>" > /var/www/html/index.html
systemctl enable --now nginx
~~~

**Line-by-line:** first line selects Bash; apt updates package list; next line installs nginx; echo writes a webpage to the HTTP document root; systemctl starts nginx and enables it at boot. The expression **$(hostname)** is evaluated on the original machine *when that shell script runs*. The output becomes literal HTML text on disk.

**Security:** Do not put passwords/API keys into user-data or a golden image. Authorised API callers and guest processes with appropriate access may be able to retrieve them.

## 4. Lab 1 — bootstrap versus golden AMI [DEMONSTRATED ~1:01–1:25; manual pp.5–9]

**Original lab goal:** Start the same web server in two ways. **Path A** boots from Ubuntu and installs nginx using user-data; **Path B** starts from an AMI captured after A was configured and needs no fresh install. Measure time to first successful HTTP 200, interpret the difference, and remove all resources.

**Preconditions:** BITS AWS account; region **ap-south-1 (Mumbai)**; CloudShell; and the instructor's **scripts ZIP**. The ZIP was **not among the three uploads**, so do not pretend it can be executed from Git without obtaining it. Scripts in this manual were written for allowed lab sizes including **t3a.micro**.

### 4.1 Upload and inspect actual scripts

In AWS Console → CloudShell → Actions → Upload file, upload the instructor-provided archive. **If** named scripts.zip and extracted to scripts:

~~~bash
unzip scripts.zip
cd scripts
chmod +x *.sh *.py
ls
cat demo1_image_provisioning.sh
~~~

Read scripts before running them. The manual's more focused command to inspect embedded user-data is:

~~~bash
sed -n "/<<'UD'/,/^UD$/p" demo1_image_provisioning.sh | sed '1d;$d'
~~~

### 4.2 Step 1: launch server A with user-data

~~~bash
./demo1_image_provisioning.sh step1
~~~

The script launches an Ubuntu 24.04 **t3a.micro** instance, opens HTTP port 80, installs nginx through guest cloud-init and polls for a working webpage. **Observed lecture result:** The instructor reported **A ready in 58 seconds**. Its webpage was tied to A's hostname/private address, **172.31.15.137**. The manual's example value of **95 seconds** is not the same live classroom measurement.

### 4.3 Step 2: snapshot A and register a reusable AMI

~~~bash
./demo1_image_provisioning.sh step2
~~~

A running instance has an EBS root disk. The script captures a snapshot, then produces an AMI referring to it. The lab manual discusses a possible snapshot/register-image workaround, **but the uploaded actual `demo1_image_provisioning.sh` contains no such fallback**. It directly uses `aws ec2 create-image --no-reboot`, then waits for the AMI to become available. If the BITS account denies `CreateImage`, this particular script can fail without modification. The instructor showed **zg527-demo1-golden** as the resulting image.

**What is captured?** Installed nginx, website files and other *disk contents*. **Not** running RAM/CPU state. Snapshotting a busy database without application consistency controls is risky.

### 4.4 Step 3: start server B from AMI, without new user-data

~~~bash
./demo1_image_provisioning.sh step3
~~~

**The professor's original question:** Server B has a new private IP (**172.31.10.45**), so why does the webpage still contain Server A's address (**172.31.15.137**)?

**Five-step answer:**
1. A's first-boot script expanded $(hostname) while running on A.
2. It wrote that name into /var/www/html/index.html.
3. A's disk was snapshotted **after** the file was written.
4. B's disk was cloned from the golden AMI; no user-data ran to regenerate that page on B.
5. Hence B serves **stale text belonging to A**, although B has its own actual identity.

**Real-life analogy from lecture:** Photocopy a photograph containing the date/location watermark: every photocopy keeps the original watermark. A machine image freezes previously generated per-host content.

**Safe design:** The golden image should contain common software/packages, not baked-in machine identifiers or secrets. Set per-instance hostname-dependent configuration **during the new instance's own launch** or through another controlled startup mechanism.

### 4.5 Compare and clean up

~~~bash
./demo1_image_provisioning.sh compare
./demo1_image_provisioning.sh cleanup
~~~

**Why B often starts faster:** nginx is already installed; B avoids package installation during first boot. But AMI block hydration, VM startup, network and health checks can change the result. The manual illustrates **95s for A and 40s for B**; those are **sample outputs**, not established actual October 25 timings. Only the 58s A observation is clearly stated in the recording.

**Cleanup:** Terminate servers, deregister AMI, delete snapshot and extra storage, remove security group; verify with AWS console. A stopped VM can still have chargeable disks. Do not merely trust the terminal saying done.

### 4.6 All seven Lab 1 questions with full answers [manual p.9]

**Q1. Who ran user-data commands, and how can you prove it?** cloud-init **inside A**, not the console user manually and not the AWS host OS. Inspect EC2 stored user-data and guest cloud-init boot/console output.

**Q2. Why did B not need user-data?** Its AMI already contained nginx and the written index.html. Newly generated per-host content would need explicit additional setup.

**Q3. Why does B display A's name?** Disk-image cloning retained static HTML generated by A. Golden images should avoid hardcoded per-server information.

**Q4. Why might B not be faster? Give two reasons.** First block reads from snapshot backing storage can take time; OS startup/network/health checks may dominate. Other possible causes: new per-boot work or different host placement.

**Q5. Next month nginx is patched: what happens on each path?** Bootstrap must use a tested, patched package at next launch. Golden-image workflow must rebuild/test/version the patched AMI for future launches. Existing deployed servers still need patching or replacement under both methods. At very large scale a validated golden image generally avoids repeated install time.

**Q6. Why is a password in user-data dangerous? Give two exposure paths.** Users with permission can query launch user-data through EC2 API; users/processes authorised inside the VM may retrieve instance metadata, boot logs or saved scripts. Use appropriate scoped roles and secrets management.

**Q7. When would you choose bootstrap versus golden image?** Bootstrap for flexible, frequently revised small fleet installations with acceptable boot delay; golden image for many identical, fast-launch, pretested instances, provided image rebuilding/sanitisation is reliable.

## 5. Why and how VMs migrate [TAUGHT ~1:25–1:55; slides pp.28–37]

### 5.1 What motivates migration?

**Original classroom question:** Why migrate rather than leave a VM running permanently?

Reasons: failing hardware, scheduled host maintenance, end-of-support OS/application, vulnerability, disaster recovery, load balancing, consolidation, moving on-prem to cloud, moving between clouds, reducing cost and improving performance.

**Goal:** Protect user service with as little interruption as feasible. The professor used the analogy of **beating-heart surgery**: repair is performed while the heart operates. In migration, much work can occur while the VM runs, followed by a short cutover.

### 5.2 Migration types

| Type | Main distinction | Downtime implication |
|---|---|---|
| Cold/non-live migration | Stop VM before moving/changing execution environment | VM unavailable during stop/move/restart |
| Hot/live migration | Move execution state while source operates for most of transfer | Usually short pause at final cutover |
| Live storage migration | Move/change virtual disk backing while VM runs, where supported | Often avoids complete shutdown |
| Live migration with storage | Transfer live execution state and storage | More complicated/data intensive |

**Caveat:** A public-cloud customer generally cannot assume access to hypervisor-level live host migration. The lab manual explicitly states users cannot directly trigger such a move for standard EC2 instances.

### 5.3 Source/destination compatibility

**Professor's house-moving analogy:** If two houses are built to identical specifications, furniture transfer is easier; if they have very different layouts, migration becomes difficult. Virtual CPU features, hypervisor, virtual devices, available RAM, networking, and storage compatibility determine whether live migration is feasible.

**Original question:** Are we moving the physical CPU or the remote database? **No.** Migration recreates/copies **virtual execution state**, such as guest memory and virtual CPU/device state. Disk backing must be available/moved. Separately hosted database, identity, queue, storage or API services remain *external dependencies*; the migrated VM continues reaching them via endpoints. An **in-VM database** is different: its disk state must be moved consistently.

### 5.4 Migration time versus downtime

**Migration time:** the full elapsed transfer and activation interval. **Downtime:** interval guest/service execution is unavailable during cutover. Example **[supplementary]**: 120 seconds of transfer with a 0.2-second pause yields migration time 120s and downtime 200ms. The values are illustrative.

### 5.5 Xen-style live pre-copy: all six stages [Taught at the end; slides pp.34–36]

**Original technical question:** How can we transfer a VM's RAM while software keeps writing new values?

0. **Pre-migration:** source VM running on Host A; decide if transfer is feasible.
1. **Reservation:** reserve adequate compatible resources on Host B.
2. **Iterative pre-copy:** transfer whole RAM while A runs; repeat copying pages dirtied after their earlier transfer.
3. **Stop-and-copy:** pause A briefly, send remaining memory plus final CPU/device state, redirect guest networking.
4. **Commitment:** B confirms consistent transferred state; old source can be retired after safe agreement.
5. **Activation:** start execution at B, reattach devices/update networking and verify service.

    Source A RUNNING ---> copy RAM ---> B
      continues writing -> copy changed pages -> B
      repeat ... -> [PAUSE A] -> final state -> [RUN ON B]

**Key subtlety:** Host A remains available during pre-copy if transfer fails; transaction/cutover logic must not run two independent conflicting copies.

### 5.6 What are dirty pages and convergence? [Taught]

A **dirty page** is RAM changed after it was copied. Let:
- **M** = initial RAM GiB.
- **B** = effective transfer bandwidth GiB/s.
- **D** = memory dirtying rate GiB/s.

A simple first round takes **M / B** seconds. While copying amount R, the source creates approximately **R × (D / B)** GiB more dirty data. For convergence, generally **D must be less than B**. If dirtying outpaces copying, the backlog fails to shrink.

**Professor's laundry analogy:** If a hotel generates 100 dirty items per minute and the washing line cleans only 80, backlog never clears; if it cleans 120, it can catch up.

**Practical consequences:** migration may need increased bandwidth, workload throttling/auto-converge, longer pause or alternative technique. Real algorithms have overhead and may use other stopping policies.

### 5.7 Slide numerical worked example — additional reference, not claimed as solved live [PDF p.38]

**Full question:** M = **8 GiB**, B = **1 GiB/s**, D = **0.2 GiB/s**; stop iteration when residual data is below **0.3 GiB**. Calculate rounds and final pause.

| Round | Copied (GiB) | Time (s) | Dirtied during transfer (GiB) | Decision |
|---|---:|---:|---:|---|
| 0 | 8 | 8 | 1.6 | > 0.3; repeat |
| 1 | 1.6 | 1.6 | 0.32 | > 0.3; repeat |
| 2 | 0.32 | 0.32 | 0.064 | < 0.3; pause |
| Final stop-and-copy | 0.064 | 0.064 | 0 (paused) | resume at B |

**Detailed arithmetic:** 8 / 1 = 8 s; 8 × 0.2 = 1.6 GiB changed. Next 1.6 / 1 = 1.6 s; 1.6 × 0.2 = 0.32 GiB changed. Then 0.32 / 1 = 0.32 s; 0.32 × 0.2 = 0.064 GiB changed. Final 0.064 / 1 = **0.064 seconds = 64 milliseconds**. Total modeled copying time **8 + 1.6 + 0.32 + 0.064 = 9.984 seconds**. Actual downtime also includes cutover/network/device overhead.

**Do not confuse:** 9.984s simplified total transfer with 64ms bandwidth-only pause. Nor should you claim the recording actually ran this numerical example.

## 6. Lab manual scope beyond this lecture [MANUAL ONLY, not performed October 25]

The lab manual describes **six** exercises across planned Sessions 10–13. This lecture performed **Lab 1**. The following are useful future references but have **not been marked as demonstrated**.

| Lab | Manual pages | Later practical | Main concept |
|---|---|---|---|
| 2A | 10–14 | QEMU live migration of idle/busy VM, auto-converge | Dirty pages, transfer rate, short downtime |
| 2B | 15–16 | AWS gp2-to-gp3 storage change, cold instance resize | Running storage change vs VM stop |
| 2C | 17–19 | CloudFormation template, change set, drift | Declarative IaC |
| 3 | 20–23 | Quotas, capacity reservation and lease scheduling | Constrained resources |
| 4 | 24–27 | Kubernetes requests, limits, HPA and resizing | Workload scheduling/autoscaling |

**Manual-only technical reminders:** QEMU is used for migration because AWS does not expose direct EC2 host live migration to the lab student. A busy VM can fail pre-copy convergence; CPU throttling via auto-converge can make it finish at a performance cost. AWS cold resize stops/starts the instance, while supported EBS volume modification can proceed with EC2 running. CloudFormation **template** is desired infrastructure, **stack** is created resources, **change set** previews proposed changes, and **drift detection** reports (but does not automatically repair) differences.

**Do not run from this summary alone:** use actual manual steps and instructor-supplied scripts with authorised account and sufficient credit. The scripts ZIP is **not attached** in this turn.

## 7. Fully answered exam revision checklist

**R1. What is VIM, and why needed?** VIM coordinates VM lifecycle, resource pools, placement, networking, images and controls for an application spanning many resources. Launching one VM is not the same as running a secure, recoverable, economical service.

**R2. What differs between private and public cloud capacity?** Private has a visible fixed pool; public has a much larger pool but account quotas, availability constraints and prices. Priorities, reservations and quotas matter in both.

**R3. VIM vs hypervisor vs IaC vs cloud-init?** Hypervisor runs VM; VIM allocates/manages virtual resources; IaC declares infrastructure for repeatable automation; cloud-init performs guest startup configuration.

**R4. Explain VM lifecycle and EC2 states.** Request → approve/allocate → provision/configure → operate/monitor → release. Pending → running → stopping → stopped → pending on restart, or shutting-down → terminated. Persistent storage can still cost money when stopped.

**R5. List seven provisioning steps.** Validate IAM/SCP/quota; place on host/AZ; prepare AMI disk; attach network/security; boot; cloud-init setup; system and app health checks. Running is not proof of successful application installation.

**R6. Who executes user-data, and when?** cloud-init inside a compatible guest reads attached user-data. Default shell user-data runs on first instance boot, not every restart unless explicitly configured.

**R7. AMI versus snapshot versus golden image?** Snapshot = disk blocks; AMI = bootable EC2 launch definition referencing snapshots; golden = preconfigured, reusable disk image. None of these captures the live running RAM/CPU in a normal AMI.

**R8. Explain Server B displaying Server A's name.** A's script wrote A's hostname to index.html. Snapshot copied disk; B launched from it without regenerating the page. B's actual IP differs, but HTML text is unchanged. Fix by separating shared image from per-instance configuration.

**R9. Bootstrap versus golden image pros/cons?** Bootstrap is more flexible/current but potentially slower and dependent on installation; golden image often starts quicker and is consistent but must be rebuilt for patches and sanitised for secrets/host identity.

**R10. What are tags, permissions and cleanup for?** Identify owner/project/environment; prevent unauthorised resources; track health/cost; return capacity and avoid ongoing EBS/snapshot/instance charges.

**R11. Compare hot, cold, live storage and live-with-storage migration.** Cold powers off for change; hot copies running state before brief cutover; storage migration changes disks while running where supported; with-storage moves execution and storage together.

**R12. Why is migration downtime shorter than total time?** Most RAM copies while source runs; only final dirty pages/CPU state and network handover require a brief pause.

**R13. List Xen migration stages.** 0 pre-migration; 1 reservation; 2 iterative pre-copy; 3 stop-and-copy; 4 commitment; 5 activation. Explain each before exam; do not merely memorise names.

**R14. Dirty pages and convergence condition?** Changed memory needs recopy; simplified D < B is required for shrinking iterations. If D >= B, throttling, faster transfer or alternative mechanism is needed.

**R15. Solve slide M=8, B=1, D=0.2, threshold=0.3.** Copy 8s → 1.6GiB dirty; copy 1.6s → 0.32 dirty; copy 0.32s → 0.064 dirty; pause/copy 0.064s = **64ms**. Total copying time 9.984s excluding overhead.

**R16. Why is cross-cloud live migration not generally easy?** Providers differ in hypervisor, CPU/device, networking and storage interfaces and may not expose the operation. Rebuild/image migration + cutover is typical instead of direct live RAM transfer.

**R17. Does moving a VM move physical CPUs or remote services?** No; the destination gets compatible virtual CPU/memory/device state. VM storage must be accessible/transferred; external database/API services remain independently hosted and must be reachable.

**R18. Precisely what was demonstrated October 25?** Live demonstrated: user-data bootstrap A; root snapshot/AMI; B created from image; stale A hostname; cleanup. The migration concepts and dirty-page condition were **explained**, not accompanied by a successfully completed live QEMU lab in this recording. The remainder of the manual covers later sessions.

## 8. Transcript-to-document coverage audit

| October 25 activity | Approx. time | Where explained |
|---|---|---|
| Lab folder and cleanup/cost guidance | 0–5m | §4 |
| PaaS recap (Chapter 8) | 5–10m | Prior chapter, brief continuity |
| VIM, SRE, cloud resource/budget planning | 10–22m | §1 |
| Private/public capacity, Konkan Railway priority/preemption | 22–33m | §1 |
| Desired vs actual state; declarative reconciliation | ~33–37m | §1.4 |
| VM lifecycle/states and conference-room preemption | ~37–43m | §2 |
| User-data frequencies, tagging, IaC, seven steps | ~41–56m | §§2–3 |
| Vagrant (FYI, not key lab) | ~55–59m | Below |
| **Actual Lab 1 — A, golden AMI, B, cleanup** | **~1:01–1:25** | **§4** |
| Migration reasons, types and prerequisites | ~1:25–1:39 | §5 |
| Virtual versus physical resources, external dependencies | ~1:39–1:49 | §5.3 |
| Xen pre-copy stages and dirty-rate convergence | ~1:49–1:55 | §5 |
| 8GiB arithmetic | Slide p.38; later reference | §5.7 (slide-only) |
| QEMU/Cold/CloudFormation/capacity/K8s labs | Manual's later sessions | §6 (manual only) |

**Vagrant FYI:** The professor briefly mentioned Vagrant as a command-line tool for reproducible developer VMs. He explicitly did not treat it as the main practical path.

**Accuracy and verification boundaries:** The uploaded PPT is a **full future-course deck**, not an attendance record. Timing and IP values from the live recording are identified as such; other manual outputs are illustrative. The instructor's ZIP containing scripts was not uploaded. No AWS credentials, live lab execution, charge, or successful cleanup are claimed for this authored chapter.


## 9. Actual instructor scripts ZIP: verified Lab 1 source review (uploaded later)

**New primary code source:** `VM_Prov_Scripts.zip` (8 files, dated 24 October 2026). The following is verified against `demo1_image_provisioning.sh`, not guessed from the manual. This section supersedes any inconsistent earlier reference to a built-in snapshot/register-image fallback.

### What the actual script does (function-by-function)

| Source function | Observed implementation | Why it matters |
|---|---|---|
| `find_ami()` | Looks up a suitable Ubuntu AMI via AWS CLI | Do not assume a hardcoded AMI ID works everywhere |
| `ensure_sg()` | Creates/records a security group and HTTP access rules | Firewall configuration is part of deployment, not nginx |
| `launch()` | Calls `aws ec2 run-instances` and optionally attaches user-data | Both A and B use a common launch helper |
| `step1()` | Creates nginx user-data, starts A, waits for HTTP 200 and stores A's timing | “Running” VM is not equivalent to ready web app |
| `step2()` | Calls `aws ec2 create-image --no-reboot`, saves AMI ID, waits `image-available` | **No manual snapshot/register-image fallback in this ZIP** |
| `step3()` | Starts B from saved AMI **without user-data**, waits for HTTP 200 | Demonstrates reusing preconfigured disk and stale A hostname |
| `compare()` | Prints recorded A/B seconds | Measures launch to HTTP 200, not strictly kernel boot duration |
| `cleanup()` | Terminates both instances, deregisters AMI, deletes associated snapshots/security group | Prevents continued resource charges; verify actual AWS outcomes |

### Why the --no-reboot flag matters

The actual AMI creation call passes `--no-reboot`. AWS does not perform a normal guest shutdown to quiesce all application writes before imaging. The script explicitly warns that the resulting image is **crash-consistent**, not guaranteed application-consistent. This is acceptable for illustrating a simple nginx page but should not be treated as a production database backup procedure.

### Exact control commands in the uploaded file

~~~bash
./demo1_image_provisioning.sh step1
./demo1_image_provisioning.sh step2
./demo1_image_provisioning.sh step3
./demo1_image_provisioning.sh compare
./demo1_image_provisioning.sh cleanup
~~~

There is also an `all` branch that runs `step1; step2; step3; compare` sequentially; it does **not** run `cleanup` automatically. A learner using `all` must still run cleanup separately and verify cloud resources are gone.

**Source integrity:** We inspected the scripts as text; we did **not** execute AWS commands. Preserve the actual script as a separate attachment/reference if execution or further line-by-line source review is needed. The ZIP itself should not be treated as proof of successful cleanup or specific launch times.
