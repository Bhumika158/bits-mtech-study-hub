# Chapter 7 — Container Orchestration: Docker Swarm and Kubernetes

> **BITS M.Tech Cloud Computing (ZG527) · Professor Arun Vadekkedhil · Lecture of 11 October 2026**  
> **Status:** Complete *lecture-based first draft*; hands-on execution **not yet verified**.  
> **Source:** `CS7 - Swarm_K8s.pdf` (44 slides), and the 11 October 2026 lecture transcript (1 h 53 m).  
> **Reading method:** Start with the stated problem, follow the mechanism step by step, then attempt the checks. No original slides are needed to understand the narrative.

## 0. Scope and provenance

**[Lecture-supported]** The professor discussed the need for orchestration; desired state and imperative/declarative configuration; Docker Swarm cluster, manager, workers, Raft quorum, services/tasks, networking, placement, security, and limitations; Kubernetes control plane, pods, controllers, etcd, basic objects and the FreshCart lab outline. A recorded *Illustrated Children's Guide to Kubernetes* was played in class. He explicitly advised concentrating the practical work on Kubernetes if time/access are limited.

**[Slide-detail / not necessarily taught in depth]** The deck additionally gives component-level port numbers, command syntax, a detailed Kubernetes scheduler sequence, add-ons, the 7-pod Kubernetes deployment, cluster YAML anatomy and detailed deployment/network diagrams. These are documented below and identified as slide-derived rather than claimed live demonstrations.

**[Supplementary explanation]** Every independently constructed example, analogy extension, pseudocode and sample YAML is labelled. No cloud resource was created in preparing these notes. Instructor source code and laboratory setup instructions were described as forthcoming during this session; the full deployable code was **not supplied with these two files**. Therefore do not assume the lab can be reproduced from this chapter alone.

### Learning goals

After reading, you should be able to explain: why `docker run` / `docker compose` on one host are insufficient for multi-node production; the reconciliation loop; why a **stack** is not a **task**; manager quorum; how Swarm publishes an endpoint on a node without the target task; how Kubernetes schedules and heals **pods** without itself running their containers; which FreshCart services scale and which hold data; and how to reason about the placement of each workload.

---

## 1. The original problem: why container orchestration?

**Question.** Suppose an online shop has a frontend, API, Redis cache and PostgreSQL database. We deploy several copies on multiple virtual machines. What should happen when (a) one container crashes, (b) a host fails, (c) orders surge, or (d) a new version is released? Who detects each event, picks a machine, restores the desired number of copies, connects them, and preserves service availability?

### 1.1 Start from familiar tools

- **Image:** a packaged application and its runtime dependencies; not, by itself, a running process.
- **Container:** a running instance of an image under a container runtime. A container is not a full VM: it isolates processes while sharing the host kernel.
- **`docker run`:** starts a container on an individual Docker host.
- **`docker compose`:** manages a multi-container application configuration on a host, but does not by itself provide the distributed Swarm/Kubernetes control plane.
- **Node:** one physical or virtual machine in a cluster. **Cluster:** nodes managed together as one deployment environment.

**[Lecture-supported]** The professor traced the progression from VMs to containerized applications, then pointed out that real production applications have many interdependent services, copies, hosts, permissions, health concerns and load variations. He likened a container orchestrator to an orchestra conductor bringing different instruments into harmony (transcript approximately 3–13 min; slides 4–6).

### 1.2 Desired versus actual state

**Requirement:** exactly three API instances should be serving.

```text
Desired:  API replicas = 3
Actual:   API replicas = 2   (one container or node failed)
Difference: 3 - 2 = 1
Action:   start/schedule one replacement
Observe:  API replicas = 3
Repeat:   continuously, not just once at deployment
```

This is called **reconciliation**: continuously compare the **desired state** with the **observed/actual state** and act to reduce the difference. The orchestration platform coordinates placement, lifecycle, health information, discovery and rollout; the **container runtime** does the actual running.

**Important nuance:** restoring a *replica count* does not guarantee the replacement is *ready* to receive traffic, or that a database's data is recovered. Readiness, persistent storage and appropriate health checks are separate responsibilities.

### 1.2.1 A shop at 9 a.m. versus 7 p.m. — why controllers matter (supplementary)

Imagine **FreshCart**, a grocery app with a website, an API, a cache and a database. At 9 a.m. only a few shoppers are browsing; by 7 p.m. there is a sale and thousands arrive.

- **Without orchestration:** An engineer notices that the API is struggling, logs into a machine, runs another container, edits routing, and hopes that the new container is healthy. If a machine dies during the sale, the engineer has to find another machine and repeat the setup.
- **With orchestration:** The team describes the expected replicas and the placement/networking requirements. The orchestrator watches what exists, arranges replacements for failed units and exposes eligible copies under stable service names. Scaling can be manual or automated depending on tool and configuration.
- **What orchestration cannot fix by itself:** A broken SQL query, missing database backups, an API that returns errors while its process is running, or a server fleet with no spare capacity. Those still need application engineering, health checks, data protection and/or added infrastructure.

**Mental model:** *A container runtime starts one worker; an orchestrator coordinates the workforce across machines.*

### 1.3 Responsibilities (slides 5–7)

| Problem | Orchestrator capability | Concrete interpretation |
|---|---|---|
| Deployment | Provision/schedule | Start a workload on a node with available resources |
| Crash / lost node | Self-healing / rescheduling | Replace a failed task/pod to restore desired replicas |
| High traffic | Scaling | Increase copies when commanded; automatic scaling depends on platform and configuration |
| New release | Rolling update / rollback | Replace old copies gradually; recover after a bad rollout |
| Service-to-service calls | Service discovery | Reach `api` by stable name instead of a transient container IP |
| Client entry | Service publishing / load balancing | Route client requests to eligible copies |
| Security | Secrets, identities, network configuration | Protect sensitive configuration and cluster communication |
| Placement | Scheduling and constraints | Place a database only on a designated disk-bearing node |

---

## 2. Imperative vs declarative: the key conceptual distinction

**Original classroom ask:** What is the difference between imperative and declarative configuration, and what does it mean for desired-state management? (Slides 7–8; discussion approximately 23–37 min.)

**Imperative = prescribe actions ('HOW').** Example: 'start container A; then start B; then stop C'. A series of commands changes a system's state. Repeating a poorly designed provisioning script might create another set of VMs. The professor described an AWS script which, absent existence checks, could create six more instances every run.

**Declarative = specify an outcome ('WHAT').** Example: 'the API should have three running replicas'. A controller observes the system and tries to maintain that target. If one replica fails, it starts/replaces one instead of blindly recreating all three.

| | Imperative | Declarative |
|---|---|---|
| You specify | Ordered operations | Desired end-state configuration |
| Typical analogy | TV remote: press buttons to change channel | Thermostat: set target temperature |
| Subsequent drift | Not inherently corrected | Reconciliation loop can correct drift |
| Example | `docker run ...` repeatedly | Swarm service `replicas: 3`, Kubernetes Deployment `replicas: 3` |
| Main exam phrase | HOW | WHAT plus ongoing reconciliation |

**Walkthrough: thermostat.** You set 24°C. A sensor reports 27°C, so the controller cools the room; later the sensor reports 24°C, so cooling is reduced. The user specifies the target, not each compressor action. **That feedback loop**, rather than the *syntax*, is the important idea.

**[Supplementary clarification]** YAML itself is just a data serialization format; writing YAML does **not** automatically make a system declarative. A program can read YAML and execute imperative commands, too. Likewise, 'infrastructure as code' is usually abbreviated **IaC**, whereas **IaaS** normally means *Infrastructure as a Service*. The transcript sometimes calls infrastructure-as-code 'IaaS'; keep the professor's example but use the standardized distinctions in your exam answers. SQL queries are generally declarative; Java/Python are languages capable of both styles, not intrinsically one or the other.

**Professor's live Q&A:** A student asked what a 'check' is. The answer is the continuing comparison of a requested replica count, configuration and status with the actual environment; the hotel-room-reservation analogy was used (transcript approximately 31–35 min). Another student asked why the YAML contains a DB image when their production DB is already hosted elsewhere: the course demo **runs its own PostgreSQL container**, but a real application can instead connect through a configured external DB endpoint (approximately 35–37 min).

---

## 3. Docker Swarm — one cluster of Docker hosts

### 3.1 What problem does Swarm solve?

**Question:** How can three separate Docker machines behave like one manageable system for a web/API application?

**[Lecture + slides 9–10]** Docker Engine's Swarm mode groups Docker hosts into a cluster. You declare a **service** such as 'run 3 API replicas'. The Swarm manager decides which eligible nodes run its tasks, supervises status and restores tasks when necessary. Swarm mode has been integrated into Docker Engine since Docker 1.12 (2016). `docker swarm init` initializes a swarm on the current host.

### 3.2 Cluster roles — mentally reconstruct the architecture (slides 10–11)

```text
                    Operator / Docker CLI
                            |
                 service/stack commands
                            v
             +------------------------------+
             | MANAGER NODE                 |
             | API | orchestrator | Raft    |
             | allocator | scheduler        |
             | dispatcher                  |
             +------------------------------+
                  /                \
           task assignment     task assignment
                v                    v
        +----------------+    +----------------+
        | WORKER NODE 1  |    | WORKER NODE 2  |
        | Swarm agent    |    | Swarm agent    |
        | Docker Engine  |    | Docker Engine  |
        | containers     |    | containers     |
        +----------------+    +----------------+
          status/heartbeat      status/heartbeat
                  \                /
                   ----> manager <---
```

**Inside the manager (slide 11):**

1. **API** accepts service and stack requests.
2. **Orchestrator** compares requested replicas with available/running tasks.
3. **Allocator** manages network-related resources such as addresses.
4. **Scheduler** selects eligible nodes for new tasks.
5. **Dispatcher** assigns work and receives node heartbeats/status.
6. **Raft store** replicates the cluster's authoritative state across managers.

**Inside a worker:** **Swarm agent** receives tasks and reports state; **Docker Engine** actually starts/stops containers. A manager can also execute workloads by default; the lab intentionally mixes roles on its small cluster. For a production manager dedicated to control-plane duties, configure/drain it appropriately (class Q&A approximately 57–59 min).

**Communications (slide 11):** `2377/tcp` swarm management; `7946/tcp+udp` node discovery/communication; `4789/udp` overlay data traffic. Mutual TLS protects control-plane/node communications. **[Slide-detail]** These are Swarm-relevant ports, not arbitrary application ports; security groups must still be properly configured.

### 3.2.1 Manager and worker — a concrete failure story (supplementary)

Suppose Swarm has **one manager M** and **two workers W1 and W2**. The API service asks for **three running replicas**. M schedules API tasks onto eligible nodes, and the worker agents report what is happening.

If the API task on W1 crashes, the manager compares the running count with the service definition and schedules a replacement task. The worker's Docker Engine runs the container. The **manager decides** what must be true; the **worker executes** the assigned task.

If **W1 itself disappears**, Swarm can place replacement tasks on another *eligible* node, subject to CPU, memory and placement constraints. If there is no eligible capacity, the tasks can remain pending. If the **only manager M** disappears, the existing containers may continue serving, but new scheduling and service changes are impaired until management is restored. A second worker does not automatically become a new manager.

**Contrast with an organization:** The manager assigns a job and checks whether it is completed; an employee actually performs the job. The analogy is only about responsibilities, not about automatic human replacement or exact timing.

### 3.3 Stack → service → task → container (slides 12–13)

**Original ask:** If FreshCart has four components and seven running copies, what is a *stack*, *service*, *task* and *container*? Why are the numbers different?

```text
FreshCart STACK (entire app)
├── web SERVICE       (desired replicas = 2)
│   ├── web.1 TASK -> web container
│   └── web.2 TASK -> web container
├── api SERVICE       (desired replicas = 3)
│   ├── api.1 TASK -> API container
│   ├── api.2 TASK -> API container
│   └── api.3 TASK -> API container
├── redis SERVICE     (desired replicas = 1) -> one task/container
└── postgres SERVICE  (desired replicas = 1) -> one task/container

Total: 4 services, 2 + 3 + 1 + 1 = 7 tasks/containers
```

- **Stack:** overall multi-service application deployed together.
- **Service:** definition of one application component and its desired configuration/replicas.
- **Task:** an individual scheduled unit for a service. A *running* task hosts one container; a replacement may be a new task after a failure.
- **Container:** process environment executed by Docker Engine for that task.

**Do not confuse:** *one service* can require *several tasks*; a node can host several containers; 'one node equals one task' is false.

### 3.4 Raft majority and failure tolerance (slides 12, 21; transcript ~50–61 min)

**Original slide question:** A Swarm has **3 managers**. How many can fail before the cluster loses management quorum? Why is **4 managers no better than 3** for failures?

Raft-based managers require a **majority** of the configured manager set to agree and make cluster-management decisions:

**Readable formulas (no special math renderer needed):**

```text
N = total number of Swarm manager nodes
Quorum = floor(N / 2) + 1
Maximum manager failures tolerated = N - Quorum
                                   = floor((N - 1) / 2)
```

Here **floor** means *round down to the nearest whole number* (for example, floor(1.5) = 1). It is **not** the modulo/remainder operator. A majority means **more than half**, not just half.

**Worked example — 3 managers:**

1. Total managers: N = 3.
2. Half of 3 is 1.5; round down to get 1, then add 1. **Quorum = 2**.
3. If one manager crashes, two managers are still available; 2 meets the quorum.
4. If two crash, only one remains; 1 is below quorum. The cluster cannot make new agreed control-plane decisions.
5. Therefore **maximum failures tolerated = 3 - 2 = 1**.

**Worked example — why 4 is no better than 3:**

1. N = 4. Half is 2; floor(2) + 1 = **3 managers needed for quorum**.
2. One failure leaves 3: quorum survives. Two failures leave 2: quorum is lost.
3. Therefore 4 managers still tolerate **only one failure**. To tolerate two, use 5 managers (quorum 3; two may fail).

**Real-life analogy (supplementary):** A committee must have *more than half its voting members present* before making binding decisions. Three members need two; four members need three. An absent committee member is like a failed manager; ordinary workers are not automatically voting committee members.

**Important:** A lost control-plane quorum is not identical to every running container immediately stopping. Existing application containers can continue to run, but the managers cannot reliably agree on new changes or replacements until quorum returns.

| Managers N | Quorum | Failures tolerated |
|---:|---:|---:|
| 1 | 1 | 0 |
| 2 | 2 | 0 |
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |
| 7 | 4 | 3 |

**Answer:** 3 managers tolerate **one** manager failure, because the other **two** still form a majority. With 4 managers, you need **three** voting managers, so you still tolerate only **one** failure. That explains the preference for odd manager counts in a small HA control plane.

**Crucial distinction from class Q&A:** This counts **manager failures**, not worker failures. An ordinary worker does **not** automatically take over as a manager if the only manager fails. A surviving **manager** can assume Raft leadership when quorum survives. Existing worker containers may continue running temporarily even when control-plane management is unavailable; do not equate loss of quorum with immediate termination of all user traffic.

**[Supplementary correction]** The slide prints `Mod{((N-1)/2)}` for max failures. Use the **floor** function above, not a modulo/remainder operation. The numeric 3-manager result is the same, but the printed notation is imprecise.

### 3.5 Networking: overlay, ingress routing mesh, service DNS and VIP (slide 14)

**Original problem:** Browser sends an HTTP request to `node-2:80`, but **node 2 runs no web replica**. Does the request fail?

**Answer:** If the Swarm service has **published port 80 in ingress/routing-mesh mode**, that node can receive the request and forward it via the routing mesh to an eligible web task on another node. It does not need to have a local web container. This is the answer to **slide 21 Q3**; it assumes published ingress mode and a reachable, healthy task.

Separate four ideas:

1. **Overlay network:** logical private container network spanning multiple Docker hosts, carried over their host/underlay network. Example: the web container on worker 1 can reach the API container on worker 2.
2. **Ingress routing mesh:** accepts traffic on a published service port on eligible Swarm nodes and forwards to service tasks, including remote tasks.
3. **Built-in DNS:** containers contact a service by name (e.g. `api` or `http://api:3000`) instead of a transient container IP.
4. **Service VIP:** service name resolves to stable virtual address by default; Swarm distributes connections to tasks. DNS round-robin mode instead returns task IPs.

**Packet-path reconstruction [supplementary, conceptual]:**

```text
Browser -> worker-2:80  [published Swarm ingress]
             |
             v
       routing mesh -> web task (e.g., on manager)
                           |
                           +--> api service name over overlay
                                         |
                                    eligible API task
                                         |
                              Redis/Postgres on backend network
```

**Not the same thing:** An overlay provides **inter-node container connectivity**; routing mesh handles **external entry to a published service**. The professor specifically discussed the fact that the overlay uses the host network as its underlying transport (class Q&A ~1:05–1:07).

### 3.5.1 Two networks, two very different jobs (supplementary)

Imagine a browser calling **http://node-A:80**. Node A is part of FreshCart's Swarm, but only node B hosts a healthy web-service task.

1. **Ingress routing mesh:** Port 80 has been published in ingress mode. Node A can accept the browser's connection even though the web task is on B.
2. **Routing:** Swarm's routing mesh forwards the connection to an eligible web task, such as the one on node B.
3. **Internal overlay network:** The web container calls the API using a service name such as `api:3000`. Containers attached to the same overlay network can communicate even if they are on different hosts.
4. **Service discovery/VIP:** The stable API service name hides the changing IP addresses of individual API tasks.

**Analogy:** A shopping mall has a **public front gate** (ingress) and **internal corridors** connecting shops (overlay network). Reaching the mall entrance does not mean the shop must be beside the entrance.

**Common error:** An overlay network is a *logical network built over the physical/host network*; the underlying machines still need functioning network connectivity and required ports. Do not assume simply defining an overlay allows traffic through every firewall.

### 3.6 Stack file and deployment mechanics (slide 15)

**Question:** Where do you specify which images to run, how many replicas to maintain and how components communicate?

**Answer:** The application's Swarm **stack file**, here described as `deploy/swarm/stack.yml` in the instructor's project. It lists services, images, environment references, secrets, replicas, placement rules, resources and networks.

**[Supplementary illustrative snippet — not the professor's complete stack file]**

```yaml
version: '3.8'
services:
  api:
    image: ghcr.io/example/freshcart-api:v1  # illustrative placeholder
    networks: [frontend, backend]
    deploy:
      replicas: 3
      restart_policy:
        condition: any
      resources:
        reservations:
          cpus: '0.10'
          memory: 96M
networks:
  frontend:
    driver: overlay
  backend:
    driver: overlay
```

Meaning: three API tasks are desired, scheduled on suitable nodes; the API attaches to two overlay networks. The placeholder image is **not guaranteed to exist**. With `docker stack deploy -c ... freshcart`, the Swarm deployment semantics apply. Do **not** assume that `docker compose up` interprets every Swarm-specific `deploy` option in the same way as `docker stack deploy`; the deck emphasizes that distinction.

**Practical note:** All participating nodes need access to an image registry; building an image *only* on the manager does not make it automatically available to workers.

### 3.7 Task placement and resource constraints (slide 16)

**Original question:** PostgreSQL must run on a node with the correct durable disk. API replicas may run anywhere. How do we express this?

| Placement mechanism | Meaning | Example |
|---|---|---|
| Replicated mode | Exactly N copies across eligible nodes | `replicas: 3` for API |
| Global mode | One task per eligible node | logging/monitoring agent |
| Constraint | **Hard** requirement | `node.labels.db == true` |
| Placement preference | **Soft** choice | spread across availability zones |
| Resource reservation | Node must have requested spare resources | 0.1 CPU and 96 MB memory |
| Default scheduling | Spread/choose according to Swarm's algorithm | no explicit rule |

**Step-by-step placement:** (1) identify desired new task; (2) remove nodes that violate constraints/resources; (3) prefer nodes matching preferences; (4) schedule on an eligible node; (5) if none are eligible, task remains **Pending** until placement is possible.

**[Supplementary nuance]** A placement constraint is **not** a backup policy. Pinning a stateful database to a local-disk node increases its affinity to that disk; if that node is destroyed and no backup/replicated volume exists, simply rescheduling the container does not recreate its data.

### 3.8 Security (slides 17–18)

- **Node TLS certificates**: identity and mutually authenticated manager/worker communications.
- **Join tokens**: authorize nodes joining as workers or managers; treat as sensitive credentials.
- **Swarm secrets/configs**: deliver sensitive/configuration material to eligible service tasks; do not bake database passwords into public images/source.
- **Autolock**: optional protection requiring an unlock key after manager restart, guarding sensitive Raft data at rest.

**Slide-only practical vocabulary:** `docker swarm init`, `docker swarm join`, `docker node ls`, `docker service create`, `docker service ls`, `docker service ps`, `docker service scale`, `docker stack deploy`, `docker stack services`, `docker service logs`. Their exact flags depend on environment; the instructor did **not** supply an executable lab run-through in this transcript.

### 3.9 Benefits and limits (slides 19–20, class discussion ~1:14–1:17)

Swarm is built into Docker, simpler to introduce, supports orchestration/rolling updates/routing/discovery/secrets and uses comparatively few components. The deck's main limitations: **no native automatic metric-based service autoscaler**, fewer advanced workload/storage ecosystem features and a smaller cloud/operator ecosystem than Kubernetes. Scaling still can be done manually or through custom automation.

**[Supplementary correction]** The lecture informally says Swarm cannot dynamically scale *nodes*. Swarm can in fact join additional nodes and scale replica counts; the meaningful limitation is lack of an integrated Kubernetes-like autoscaling ecosystem, not absolute inability to add nodes. Keep this distinction when revising.

---

## 4. Kubernetes (K8s) — same fundamental goal, richer controllers

### 4.1 Why introduce Kubernetes if Swarm already exists?

**Original ask (slides 23–25):** Both tools keep requested containers running. What additional problems motivate Kubernetes?

**[Lecture-supported]** The professor presented Kubernetes as a more feature-rich, declarative, open-source orchestration platform, originally open-sourced by Google in 2014, with stronger scaling and extensibility patterns. The term comes from Greek for 'helmsman'; **K8s** abbreviates eight letters between K and s. He warned that real production operations are complex; do not mistake the happy-path demo for effortless production reliability.

**[Slide-detail]** Kubernetes supplies a wide ecosystem for storage, autoscaling, scheduling controls, workload isolation, standardized APIs and managed cloud support. It does **not** itself execute containers; on each worker a compatible **container runtime** runs them.

### 4.2 Control plane and workers (slides 26–30)

```text
       YOU: kubectl apply -f deployment.yaml
                           |
                           v
                kube-apiserver (entry point)
                       /         \
                    etcd       other control-plane components
                [cluster state]  | kube-scheduler
                                 | kube-controller-manager
                                 | cloud-controller-manager (where used)
                       | watched desired/actual state
          --------------+-----------------
          |                              |
   WORKER NODE A                    WORKER NODE B
   kubelet                          kubelet
   kube-proxy*                      kube-proxy*
   container runtime                container runtime
   [Pod][Pod]                       [Pod][Pod]

* Common implementation in this course; networking implementation can vary.
```

**Core parts with exact jobs:**

| Component | Location | What it does | What it does **not** do |
|---|---|---|---|
| `kubectl` | Operator client | Sends API requests | It is not the cluster controller |
| `kube-apiserver` | Control plane | Authenticates, authorizes, admits and validates API requests; exposes cluster API | Does not directly run application containers |
| `etcd` | Control plane datastore | Stores authoritative Kubernetes API objects/state consistently | Not an application database for FreshCart orders |
| `kube-scheduler` | Control plane | Selects a node for an unscheduled Pod | Does not start the Pod's containers |
| `kube-controller-manager` | Control plane | Runs reconciliation controllers (Deployment/ReplicaSet, node, jobs, etc.) | Not a worker container runtime |
| `cloud-controller-manager` | Cloud-integrated control plane | Connects cloud-specific node/route/load-balancer logic | Not needed in every on-prem setup |
| `kubelet` | Every worker | Watches assigned Pod specs and gets the runtime to start/monitor containers | Does not decide cluster-wide replica count |
| `kube-proxy` | Nodes in typical setup | Implements Service networking/load-balancing rules | Does not directly host app Pods |
| Runtime (`containerd`) | Workers | Downloads images, starts and manages containers | Does not make global scheduling decisions |
| Pod | Workers | Smallest K8s schedulable object; holds one or more closely coupled containers sharing networking/storage context | Not identical to a VM or the container runtime |

**Why etcd matters (lecture ~1:20–1:29):** In a bank analogy, it is the control plane's ledger. If authoritative cluster state is lost, recovery is difficult without a valid etcd backup and a recovery procedure. Losing **one member** of a healthy multi-member etcd ensemble is not the same as losing **the entire replicated datastore**. The professor described a simulated lab problem requiring restoration from backup; the full root cause was not established in the transcript.

### 4.3 What happens after `kubectl apply`? (slides 27, 32, 35)

**Original problem:** You submit a Deployment asking for three API pods, but only two exist. Which component does what, and in what order?

1. **Client:** `kubectl` sends the Deployment object to `kube-apiserver`.
2. **API processing:** authentication, authorization, admission/validation; accepted desired state is persisted through API server into **etcd**.
3. **Controller reconciliation:** Deployment/ReplicaSet controllers notice that 3 are wanted but only 2 exist, and create a new **Pod object**.
4. **Scheduling:** the new Pod initially has no assigned node; the **kube-scheduler** filters ineligible nodes, scores remaining candidates and binds it to one node.
5. **Node execution:** that node's **kubelet** sees the assigned Pod and directs its **container runtime** to pull image/start containers.
6. **Observation:** kubelet reports Pod status; controllers observe reported state. Network/readiness configuration determines if it receives traffic.
7. **Recovery:** if a Pod is irrecoverably lost, its owner can create a replacement Pod, which can be placed elsewhere. If only a container within a Pod dies, kubelet may restart that container according to Pod restart policy.

```text
       DESIRED: three API pods
                 |
        observed: two ready/existing
                 |
        controller creates missing Pod
                 |
        scheduler chooses worker B
                 |
        worker B kubelet -> runtime starts container
                 |
        Pod status and readiness reported
                 |
       reconciliation repeats continuously
```

**[Supplementary accuracy note]** A Deployment ordinarily delegates replica maintenance through a ReplicaSet; the scheduler chooses nodes for Pods, not Deployments. Do not claim 'etcd deploys pods' or 'the API server starts the container.' The slide's short diagrams compress these distinct responsibilities.

### 4.3.1 Pod crash versus node failure — do not confuse them (supplementary)

**Case A: API process crashes but its Pod still exists.** A worker's `kubelet` observes the container's state. Based on the Pod's restart policy, it can ask the container runtime to restart the container **within the same Pod**. This does not require the scheduler to choose a new machine every time.

**Case B: The worker node disappears.** After failure detection and relevant eviction/replacement behavior, a workload controller can create a **replacement Pod**, and the scheduler can place it on a different eligible node. Storage and placement constraints may restrict recovery.

**Case C: A new Pod starts but fails its readiness check.** It may be running, but should not be treated as a ready backend for normal Service traffic. **Running is not the same as Ready.**

This explains why the flow diagram shows several components rather than a single 'Kubernetes restarts everything' box.

### 4.4 Scheduling: filter → score → bind (slide 27)

**Independent conceptual example:** An API Pod requests 0.5 CPU and 300 MiB RAM; node A only has 200 MiB free, node B has 1 GiB, node C has a disallowed taint. Which node can run it?

- **Filter:** reject A (insufficient memory) and C (Pod has no relevant toleration).
- **Score:** B is the only eligible node, so it receives the highest selection outcome.
- **Bind:** record B as the Pod's chosen node. The **kubelet**, not the scheduler, starts its container.

Labels/selectors, affinity, taints/tolerations, CPU/memory *requests* and topology constraints contribute to scheduling. The professor did not work through a full scheduler numerical scoring example in this lecture.

### 4.5 The Kubernetes YAML object: desired vs observed (slide 32)

**Original question:** In a YAML resource, what do `apiVersion`, `kind`, `metadata`, `spec` and `status` mean? Which fields do *you* set?

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: freshcart
  labels:
    app: api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: example.invalid/freshcart-api:v1 # placeholder only
```

- **`apiVersion` + `kind`:** identifies Kubernetes object type and API version.
- **`metadata`:** name, namespace, labels/other identification.
- **`spec`:** the desired configuration you declare; here, **three pods**.
- **`status`:** the observed state written and maintained by Kubernetes, visible via `kubectl get deployment api -n freshcart -o yaml`. Do **not** manually put current ready counts in an applied spec and expect them to control replicas.

**Why an image placeholder?** The source includes instructor-specific registry and manifests but does not include a runnable image/config bundle in these uploads. This example illustrates object anatomy, not an executable FreshCart deployment.

### 4.6 Pod, Deployment, ReplicaSet, Service, labels, namespace (slides 31–35)

**Original problem:** Three API Pods have IPs `10.x.x.a/b/c`; a Pod restarts with a different IP. How do web Pods keep reaching the API without editing their configuration?

**Answer:** Kubernetes **Service** provides stable discovery and forwarding to eligible pods selected by **labels**; clients use a DNS service name rather than memorizing Pod IPs.

```text
Service "api" (selector: app=api)
                |
       +--------+--------+
       |        |        |
   Pod api-1 Pod api-2 Pod api-3       Pod web-1
   app=api   app=api   app=api         app=web
                                  (NOT selected)
```

**Terminology:**

- **Pod:** smallest schedulable K8s unit, often one app container, sometimes several tightly coupled containers that share IP and volumes.
- **Deployment:** declaratively manages replaceable/stateless application Pods through ReplicaSets, supporting revisions/rollouts.
- **ReplicaSet:** maintains the designated number of matching Pod objects.
- **Service:** stable logical address and way to discover/reach a set of endpoint Pods.
- **Label:** `key: value` tag (e.g. `app: api`, `tier: backend`).
- **Selector:** query for labels; a Service selector `app: api` chooses matching API Pods, not web Pods.
- **Namespace:** a name/organizational boundary such as `freshcart`, with namespaced resources, access policies and quotas. **Not** an automatic physical or network isolation boundary by itself.
- **ConfigMap / Secret:** non-secret versus sensitive application configuration.
- **PersistentVolumeClaim (PVC):** request for persistent volume storage used by stateful Pods.
- **StatefulSet:** controller used for ordered/identifiable stateful Pods such as `postgres-0`.

**Add-ons [slide-only details]:** a **CNI** networking plugin (course example: Flannel), **CoreDNS** for service discovery, **metrics-server** for common metrics/autoscaling support, **CSI** for storage drivers, an **Ingress controller** for HTTP routing, and external observability tools such as Prometheus/Grafana.

### 4.6.1 Why a stable Service name matters — an address-book example (supplementary)

Suppose three API Pods have temporary addresses **A**, **B** and **C**. The web application is configured to send requests only to address A. When A is replaced with address D, requests to A fail until the web configuration is updated.

Instead, configure the frontend to call **`api.freshcart.svc.cluster.local`**. That is the stable DNS name of a Kubernetes Service in the `freshcart` namespace. The Service's backend endpoints are kept up to date with matching, ready API Pods. As A disappears and D becomes ready, the client can keep using the **same Service name**.

**Analogy:** You phone a restaurant's main number, not the personal mobile number of whichever waiter happens to be on shift. Staff change; the restaurant's published number remains.

**Why labels are essential:** A Service with selector `app: api` finds matching API Pods. A Pod labelled `app: web` is not a valid API backend even if it is on the same node.

**Important caveat:** The Service does not repair an unhealthy API or guarantee zero downtime. Readiness, sufficient replicas, network health and rollout behavior still matter.

### 4.7 The children's-guide video — what each metaphor actually taught

**[Lecture-supported — the recording played a narrated illustrative video (~1:30–1:39)]** An isolated app named **Fippy** finds a home in a container; that container needs networking, coordination and a platform. A captain's ship is the Kubernetes cluster. **Labels** identify things; a **Pod** accommodates a container; replication makes multiple runnable copies; a **Service** gives stable discovery as individual replicas come and go; a **volume** gives storage; a **namespace** groups related resources. The video is introductory and uses older controller terminology; the current chapter uses Deployments/ReplicaSets for the FreshCart implementation.

---

## 5. FreshCart: reconstruct the entire practice case

**Original assignment context:** The professor built a small grocery/quick-commerce demo to show the same application on **Swarm and K8s**, and planned to share complete scripts and a repository after finishing them. The goal is to understand the platform, rather than develop the entire shopping app. (Slides 37–42; transcript ~50–57 min, ~1:39–1:45.)

### 5.1 What is being deployed?

A shopper opens a website, views products, adds items to cart and orders. That requires **four logically separate services**:

```text
   Shopper Browser (React runs in browser)
                    |
                 HTTP :80
                    v
          WEB / Nginx (2 replicas)
          serves frontend; proxies /api/*
                    |
                  HTTP
                    v
          API / Node.js Express (3 replicas)
            /api/products  /api/cart
            /api/orders    /api/healthz
            /api/ready
              /                  \
             v                    v
   REDIS (1 replica)       POSTGRES (1 replica)
   Shopping carts          Products, stock, orders
   :6379                   :5432 + durable disk
```

**Slide 40 configuration and intent:**

| Component | Replicas | Holds data? | Important settings | Health endpoint/check |
|---|---:|---|---|---|
| `web` | 2 | Stateless | `API_HOST`, `API_PORT` | `/healthz` |
| `api` | 3 (optional HPA range 2–8) | Stateless; carts in Redis | `DB_HOST`, DB secret, `CART_STORE`, `SALE_PERCENT` | `/api/healthz`, `/api/ready` |
| `redis` | 1 | Yes, **disposable** for course cart data | demo defaults | not listed on slide |
| `postgres` | 1 | Yes, **durable** orders/products | PostgreSQL password, init/seed SQL | `pg_isready` |

Each response can carry `X-Served-By` (web replica) and `X-Api-Replica` (API replica), allowing the demo operations panel to demonstrate which copy handled requests. **These headers are application behavior, not automatic orchestration headers.**

### 5.2 Infrastructure and code source (slide 39)

**Shared instructor assets:** public source at `avees-coder/freshcart` (as printed on slide), GitHub Actions builds images, pushes web/API images into `ghcr.io/avees-coder`, while Redis/Postgres base images come from Docker Hub. **This is documentation of the deck, not a live check that URLs or tags currently work.**

**Per-student planned infrastructure:** 6 AWS EC2 VMs total if both clusters are built:

| Swarm cluster | VM type | Role |
|---|---|---|
| `swarm-mgr` | `t3.small` | manager |
| `swarm-w1` | `t3.small` | worker 1 |
| `swarm-w2` | `t3.small` | worker 2 |
| Kubernetes cluster | VM type | Role |
| `k8s-cp` | `t3.medium` | control plane |
| `k8s-w1` | `t3.small` | worker 1 |
| `k8s-w2` | `t3.small` | worker 2 |

The lab mentions two AWS security groups `zg527-swarm` and `zg527-k8s`, in one region/VPC. **Cost caution:** EC2 instances, public IPs, EBS volumes and related infrastructure can incur charges; terminate unused resources. The professor repeatedly reminded the class that a growing worker cluster incurs cost.

### 5.3 Deployment in Swarm (slide 41)

**Question:** How are 7 running containers distributed over 3 machines?

The slide provides **one possible scheduler outcome**:

```text
swarm-mgr (manager; db=true)   swarm-w1 (worker)     swarm-w2 (worker)
  web.1                         api.1                web.2
  api.2                         redis.1              api.3
  db.1
  dbdata local disk
```

The application is deployed as **one stack, four services, seven tasks**. Database is **constrained** to the node labelled `db=true`; other task placements are examples rather than fixed requirements. The network is split into **frontend** (`web` ↔ `api`) and **backend** (`api` ↔ `redis`,`db`) overlays. Browsers visit `http://<any-swarm-node>:80` because the web service publishes port 80 through Swarm's routing mesh.

**Why is the database on the manager in the diagram?** For the small classroom setup it is permitted; the professor says a production manager may be dedicated to management rather than application load, and production data placement needs extra care (Q&A ~57–59 min). *'Allowed in a demo'* does not mean *'recommended for every production installation'.*

### 5.4 Deployment in Kubernetes (slide 42)

**Question:** How does the *same* FreshCart application map onto K8s resource types?

```text
Namespace: freshcart
  Deployment web, replicas=2    -> 2 web Pods
  Deployment api, replicas=3    -> 3 API Pods
  Deployment redis, replicas=1  -> 1 Redis Pod
  StatefulSet postgres, size=1  -> postgres-0 Pod + PVC

Services:
  web       -> NodePort 30080
  api       -> ClusterIP
  redis     -> ClusterIP
  postgres  -> headless Service
Optional:
  API Horizontal Pod Autoscaler -> min 2, max 8
```

**Exact count** in the example: **2 + 3 + 1 + 1 = 7 Pods**. The control-plane machine is shown tainted, so FreshCart application pods are placed on the two workers rather than the control plane. This is a **sample** distribution, not a guaranteed scheduler result. The database's `postgres-0` remains associated with its local-path PVC/disk; migrations of stateful data require separate consideration.

- Browser uses `http://<any-node>:30080` in this lab (a NodePort Service exposes the web workload).
- Web can reach API through a Kubernetes Service.
- **CoreDNS** resolves names, including `api.freshcart.svc.cluster.local`.
- **Flannel CNI** supplies the pod network in the provided design.
- `kubelet`, `kube-proxy` and `containerd` operate on the workers in the slide's configuration.

**Comparison of exposures:** Swarm demo uses **published port 80 / routing mesh**; K8s demo uses **NodePort 30080**. Both can accept traffic through a node that lacks the selected web replica, assuming healthy endpoints/network configuration. They use different implementations.

### 5.5 End-to-end walkthrough: one browser request

**[Supplementary reconstruction combining slides 38–42 — not demonstrated packet by packet in class]**

1. Shopper navigates to the FreshCart node address (port **80 in Swarm**, **30080 in K8s**).
2. The entry routing mechanism forwards to one healthy web copy.
3. Nginx serves the React application and forwards requests under `/api/` to the API service.
4. API handles `/api/products`, `/api/cart` or `/api/orders`.
5. API consults Postgres for products/orders and Redis for cart state, as appropriate.
6. Response travels back to web/client; the app's replica headers can identify which copies responded.
7. If an API copy fails, the orchestrator works to restore the desired count; client success still depends on readiness, routing, data, timeouts and retry behavior.

### 5.6 What the professor expected students to do — and did not yet supply

**[Lecture-supported]** He intended to share scripts, a repository and runbook; students would create/SSH into EC2 instances, initialize a Swarm or Kubernetes cluster, pull public images, deploy the four services, and verify them through the browser. Because of AWS/BITS-account permissions and available time, he suggested prioritizing **Kubernetes** practice rather than spending too long on Swarm. A student suggested **Minikube** as a local fallback; the instructor did not confirm a final lab method. **Do not treat either lab choice as a finalized assignment instruction.**

**Outstanding questions from class (~1:46–1:48):** A student asked about *vertical scaling* CPU/RAM for containers versus increasing EC2 instance size. The professor explicitly said he needed to check. Distinguish:

- **Horizontal Pod Autoscaling:** change replica count (e.g., API 2–8) according to metrics.
- **Vertical workload scaling:** change a Pod's CPU/memory request/limit using supported mechanisms/controllers.
- **Node/VM vertical scaling:** change EC2 instance class or node resource capacity; different from changing Pod count.

The original transcript does **not** establish a final answer about automatic vertical scaling or which mechanism the lab should use. This remains **unresolved in the lecture**.

---

## 6. Swarm vs Kubernetes — exam comparison

| Dimension | Docker Swarm | Kubernetes |
|---|---|---|
| Cluster leadership | Swarm manager(s); Raft replicated store | Control plane; etcd state store (Raft consensus) |
| Worker agent | Swarm agent + Docker Engine | kubelet + container runtime (e.g., containerd) |
| Application grouping | Stack → services → tasks | Namespace; Deployments/StatefulSets → Pods |
| Small running unit | Service task containing a container | Pod containing one or more containers |
| Declaration | Swarm stack/service spec | Kubernetes API objects in YAML/JSON |
| Placement | Swarm scheduler, constraints/preferences | kube-scheduler, filter/score/bind |
| Internal discovery | Swarm service DNS + VIP | CoreDNS + K8s Services |
| Client entry in FreshCart | Ingress routing mesh on published port 80 | NodePort Service 30080 |
| Self-healing | Task reconciliation | Pod/controller reconciliation; kubelet restarts containers |
| Autoscaling | No built-in metrics-based service autoscaler | HPA and ecosystem tools, if configured |
| Stateful services | volumes, constraints; external care needed | StatefulSet, PVC/CSI ecosystem |
| Strength | Simpler Docker-integrated setup | Extensibility and richer cloud-native ecosystem |
| Cost/operations | Fewer moving parts, fewer native capabilities | More platform complexity and operations expertise needed |

**Instructor's message:** These platforms have essentially the same *desired-state orchestration objective*, but different internal mechanisms, operational costs and breadth of features. Use the actual workload needs, not just a fashionable choice of platform.

---

## 7. Fully stated exam and classroom questions

**How to work through these questions:** First identify what the user/operator declares; then identify who notices a mismatch, who makes placement decisions, and who executes the process. When the question contains a number, write the intermediate arithmetic before the final answer. The scenarios below use the lecture's FreshCart application; supplementary operational examples are explicitly labelled.

### Q1. Why is orchestration necessary if Docker already starts containers?

**Given:** An application has four services, three machines, variable traffic and possible failures. **Asked:** Explain at least four responsibilities beyond `docker run`.

**Step-by-step explanation:** (1) `docker run` starts a container on one host. (2) Production FreshCart has web, API, Redis and Postgres components, sometimes with multiple copies on different machines. (3) The system must recover after crashes, find suitable hosts, expose stable service addresses, control new versions and handle capacity changes. (4) These are *coordination tasks*, rather than merely starting an individual process. (5) An orchestrator coordinates them while Docker/containerd-style runtimes still execute the containers.

**Example (supplementary):** When the sole API container on machine A fails, manually starting it on machine B and updating routing is an engineer's job without orchestration. With a declared replica target and healthy eligible nodes, the orchestrator can replace the missing copy and preserve discovery.

**Exam answer:** Orchestration adds cross-node scheduling, desired-state reconciliation/self-healing, service discovery/routing, placement, and controlled scaling or rollouts to basic container execution.

### Q2. Desired=3 API replicas, actual=2. What happens and who does it?

**Given:** Declarative spec of three replicas; one copy disappears. **Asked:** Why is this declarative and who repairs it?

**Worked answer:**

1. **Desired:** 3 API copies. **Actual:** 2 copies. **Shortfall:** 3 - 2 = **1 copy**.
2. The *declarative* part is the stored requirement 'maintain three replicas', not a one-time command 'start a third process'.
3. In **Swarm**, the manager reconciles its service/task state, decides where a replacement task can run, and the relevant Docker Engine executes it.
4. In **Kubernetes**, a Deployment/ReplicaSet controller maintains the requested Pod count, the scheduler selects an eligible node for a new Pod, and that node's kubelet asks the runtime to start the container.
5. Reconciliation continues: if the replacement also fails, the system continues trying, subject to policy and available capacity.

**Analogy (supplementary):** A hotel promises three staffed reception desks. If only two are staffed, the manager arranges a replacement; the target is still three regardless of who is on duty.

**Watch for:** A created replica might be **not ready**. A shortage of eligible nodes can prevent the target from being reached immediately.

### Q3. Three managers; one crashes. Four managers; one crashes. Explain.

**Given:** Raft majority voting. **Asked:** How many failures can each set survive and why?

**Worked solution (using the section 3.4 formulas):**

- **3 managers:** quorum = floor(3/2) + 1 = 1 + 1 = **2**. Tolerable failures = 3 - 2 = **1**.
- **4 managers:** quorum = floor(4/2) + 1 = 2 + 1 = **3**. Tolerable failures = 4 - 3 = **1**.
- **5 managers for comparison:** quorum = floor(5/2) + 1 = 2 + 1 = **3**. Tolerable failures = 5 - 3 = **2**.

**Why?** Raft requires the majority of configured **managers** to agree. Two surviving managers are a majority of three but not a majority of four. Adding a fourth manager increases required votes without increasing the number of failures that can be tolerated.

**Analogy (supplementary):** Think of a voting committee that can make decisions only with more than half its members present. Do not count nonvoting employees (worker nodes) as votes.

### Q4. Difference between Swarm *service* and *task*?

**Given:** API service has `replicas: 3`. **Asked:** What is created?

**Worked explanation:** The **service** is the durable *instruction* 'run three copies of FreshCart API from this image with these network/port settings'. The **tasks** are the three individual scheduling assignments that fulfill the service. Each running task has a container created by Docker Engine.

```text
1 service: freshcart_api (desired replicas = 3)
  -> task api.1 -> API container on node A
  -> task api.2 -> API container on node B
  -> task api.3 -> API container on node C
```

**Analogy (supplementary):** 'Operate three checkout counters' is one service-level requirement; staffing each specific counter is a separate task. Replacing the staff at counter 2 does not create a second checkout *policy*.

**Exam trap:** 3 replicas does **not** mean 3 distinct services, nor does it guarantee each task is on a different node.

### Q5. A browser calls port 80 on a Swarm node with no web task. What happens?

**Given:** Web service publishes port 80 in ingress routing mesh mode; another node hosts a healthy web task. **Asked:** Does it respond?

**Trace the request:**

1. Browser connects to **node A, port 80**, a published ingress port for the web service.
2. **Node A has no web task**; this is not automatically a failure because Swarm's routing mesh can accept the connection on participating nodes.
3. Swarm forwards the connection to an available web task on **node B**.
4. That task handles the HTTP request, and the response reaches the browser.

```text
Browser -> node A :80 -> Swarm ingress routing mesh -> node B's web task
```

**Analogy (supplementary):** A building receptionist accepts your request on the main number even though the specialist sits in another office.

**Necessary assumptions:** The service published port 80 in **ingress** mode, network/firewall connectivity works, and an eligible task is reachable. This is different from *host-mode* published ports, where the receiving node may need to run the task.

### Q6. The FreshCart web service has 2 replicas, API 3, Redis 1, Postgres 1. Count services/tasks.

**Given:** Four service definitions with respective replica counts. **Asked:** Compute total desired tasks.

**Count carefully:**

| FreshCart component | Service definitions | Desired copies |
|---|---:|---:|
| Web | 1 | 2 |
| API | 1 | 3 |
| Redis | 1 | 1 |
| PostgreSQL | 1 | 1 |
| **Total** | **4** | **7** |

**Calculation:** 2 + 3 = 5; 5 + 1 + 1 = **7**.

**Interpretation:** In a healthy Swarm deployment this means **four service specifications leading to seven running tasks**, one container per running task. In the supplied Kubernetes example it means **seven intended Pods**, using different controllers (including a StatefulSet for PostgreSQL). **Tasks/Pods are not extra services.** If a copy fails, *actual ready copies* may temporarily be fewer than seven.

### Q7. Why is Kubernetes scheduling not the same as running containers?

**Given:** A new API Pod requires a worker. **Asked:** Trace components.

**Component-by-component explanation:**

1. `kubectl apply` requests a Deployment through the **API server**, which handles API validation and persistence.
2. The **Deployment/ReplicaSet controllers** ensure the requested number of Pod objects exists.
3. A newly created Pod initially has **no node**. The **scheduler** filters out unsuitable nodes (resource requests, constraints, taints) and scores eligible nodes.
4. Scheduler **binds** the Pod to the selected node; it does **not** execute the application's process.
5. The node's **kubelet** asks its **container runtime** to fetch/start the required containers and reports status.
6. Readiness determines when this new Pod should serve normal Service traffic.

**Analogy (supplementary):** A school timetable coordinator assigns a class to Room 12; the coordinator does not teach the class. The assigned teacher performs the lesson. Scheduler = room assignment; kubelet/runtime = execution. This is not a literal mapping of every school role.

### Q8. Why Service selectors instead of Pod IPs?

**Given:** API Pod replacement may receive a new IP. **Asked:** How does frontend remain connected?

**Trace the failure:** An API Pod previously had IP A and is replaced by a Pod with IP D. If the frontend hard-coded A, requests will keep going to the stale address. A Kubernetes **Service** instead exposes a stable name, such as `api.freshcart.svc.cluster.local`, and its endpoint membership follows appropriate matching/ready Pods.

**Selectors solve the identity question:** `app: api` includes API-labelled Pods while excluding the web Pod labelled `app: web`.

**Real-life analogy (supplementary):** Calling a hospital's central appointment number remains useful even when the doctor handling your appointment changes.

**Exam answer:** Labels identify eligible backend Pods, selectors choose them, and the Service provides stable discovery/routing while Pod IPs are ephemeral. The Service does not automatically make an unhealthy backend healthy.

### Q9. Why should Postgres use a persistent volume?

**Given:** Postgres holds products/orders, and a Pod may be replaced. **Asked:** What breaks without durable storage?

**Think through a lost database container:**

1. A FreshCart customer orders three items. **PostgreSQL must retain** the order after the HTTP request completes.
2. If Postgres writes to a container's ephemeral writable layer, deleting/replacing that container can remove the data along with the container.
3. A **PersistentVolumeClaim (PVC)** requests storage backed by a PersistentVolume. With a compatible volume and placement arrangement, a replacement PostgreSQL Pod can attach/reuse durable data.
4. **StatefulSet** gives the database Pod a stable identity (the FreshCart slide uses `postgres-0`) and can manage stable volume claims.
5. A PVC is **not a backup**. Disk loss, corruption, zone failure and mistaken deletion still require an appropriate backup/restore and resilience design.

**Analogy (supplementary):** Replacing a cashier should not erase the store's accounting book. The database process is the cashier; persistent storage is the durable book; an independent backup is an extra copy kept for disaster recovery.

### Q10. What is the difference between API HPA (2–8) and larger EC2 VMs?

**Given:** APIs see more load; an HPA min=2/max=8 is mentioned on the slide. **Asked:** Distinguish mechanisms.

**Distinguish three separate changes:**

1. **Horizontal Pod Autoscaler (HPA):** Based on configured metrics and policies, vary *the number of API Pods*, here between a stated minimum of **2** and maximum of **8**. This is *horizontal application scaling*.
2. **Larger EC2 VM:** Increase CPU/RAM capacity of a *machine/node* (vertical infrastructure scaling). It does **not** automatically create extra API Pods.
3. **Add more worker nodes:** Increase the number of *machines* available for scheduling (horizontal infrastructure scaling). It does **not** mean HPA will necessarily run more Pods; HPA requires its own trigger/policy.

**Example (supplementary):** If 8 API Pods need 0.5 CPU each, their combined requested CPU is 4 CPU units before other workloads and overhead. If the cluster only has room for 4 Pods, the others can remain pending until sufficient eligible node capacity is available. HPA cannot create missing CPU resources by itself.

**Exam point:** HPA is Pod-count autoscaling; vertical VM scaling changes node capacity; cluster node autoscaling is a separate mechanism. The transcript did not provide a completed vertical-scaling lab.

---

## 8. Misconceptions and source-sensitive corrections

1. **'Kubernetes runs containers'** — K8s orchestrates; a container runtime on workers runs them.
2. **'A pod is a container'** — A Pod is a scheduling/networking unit containing one or more containers.
3. **'Swarm task = service'** — A service spec can yield several tasks.
4. **'If a manager crashes, a worker becomes leader'** — Raft leader election is among surviving managers with quorum; worker promotion is a separate administrative operation.
5. **'With 4 managers we can tolerate 2 failures'** — Wrong; 4 needs quorum of 3.
6. **'K8s scheduler starts containers'** — Scheduler binds a Pod to a node; kubelet/runtime perform execution.
7. **'etcd holds shopping orders'** — etcd holds Kubernetes cluster/API state; FreshCart orders live in Postgres.
8. **'Namespace secures all traffic automatically'** — Namespaces organize names/policies; network isolation requires separately enforced policy mechanisms.
9. **'YAML always means declarative'** — Syntax alone does not determine operational model; reconciliation does.
10. **'Docker Swarm cannot add worker nodes at all'** — Inaccurate. Swarm supports node joins and manual replica scaling; it lacks built-in Kubernetes-style autoscaling integration.
11. **'IaC and IaaS are the same'** — IaC means *Infrastructure as Code*, IaaS means *Infrastructure as a Service*. The class transcript sometimes mixes these abbreviations.
12. **'The slide's `Mod` Raft formula is a modulo'** — Failure tolerance is mathematically `floor((N-1)/2)`.
13. **'K8s always makes a crashed app instantly available'** — Recovery, readiness, data and application design determine service impact.
14. **'The lecture supplied and executed every FreshCart script'** — No; the professor said the runbook/scripts were still being completed and would be shared.

---

## 9. Quick recall sheet

- **Orchestration:** deployment + scheduling + self-healing + scale + discovery + updates + security.
- **Declarative:** desired state + continuous reconciliation, rather than an action sequence.
- **Swarm:** stack → service → task → running container; manager → dispatcher/scheduler → workers.
- **Raft:** quorum=`floor(N/2)+1`; tolerate=`floor((N-1)/2)` failed **managers**.
- **Swarm networking:** overlay for inter-node containers; ingress mesh for published ports; service DNS/VIP for discovery.
- **Swarm placement:** hard constraint, soft preference, resource reservation, replicated/global mode.
- **K8s:** `kubectl` → API server → etcd; controllers create Pods; scheduler binds; kubelet/runtime run containers.
- **K8s Pod:** smallest schedulable unit; Service uses selectors; Deployment manages replaceable Pods; StatefulSet/PVC support stable stateful identity/storage.
- **FreshCart:** 4 services, 7 copies; web=2, API=3, Redis=1, Postgres=1.
- **FreshCart ports:** Swarm browser **80**; K8s browser **30080**; internal API **3000**, Redis **6379**, PostgreSQL **5432**.
- **Unresolved:** vertical workload vs node autoscaling answer, exact lab method/access, full instructor scripts and running cluster verification.

## 10. Source / coverage audit

| Source region | What it contributes | Coverage in this chapter |
|---|---|---|
| Slides 1–8; transcript ~3–37 min | Why orchestration; lifecycle; imperative/declarative; IaC discussion | §§1–2 |
| Slides 9–13; transcript ~37–61 min | Swarm design, manager/worker internals, Raft, stack/service/task | §§3.1–3.4 |
| Slides 14–20; transcript ~1:04–1:17 | Networking, stack YAML, placement, secrets, commands, advantages/limitations | §§3.5–3.9 |
| Slide 21 | Three explicit Swarm classroom questions | §§3.4, 3.5, 7 |
| Slides 22–31; transcript ~1:17–1:30 | Kubernetes rationale, core/worker components, add-ons | §§4.1–4.4 |
| Slides 32–36; transcript ~1:30–1:40 | Objects, namespace/service/labels, Pod lifecycle, children's video | §§4.5–4.7 |
| Slides 37–42; transcript ~1:39–1:49 | FreshCart application, cluster sizes, deployments and lab choices | §5 |
| Slides 43–44 | Q&A and credits | No additional technical mechanism |
| Transcript ~1:46–1:48 | Vertical-scaling question unresolved | §5.6 |
| Transcript ~1:52–end | Administrative assignment late-submission Q&A | Not part of core Cloud Computing chapter |

**Audit limitations:** Slide diagrams have been reconstructed in text and explained, but no supplied lab scripts/images were executed. The transcript includes auto-transcription errors and colloquial approximations; explanatory technical corrections are labelled rather than passed off as verbatim teaching. Once the instructor shares the exact lab repository/runbook or a new lecture, revise the *existing* chapter and separately record what was verified.