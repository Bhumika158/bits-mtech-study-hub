# Chapter 12 — SLA Lifecycle, Multi-Tenancy and Cloud-Native Application Development

**BITS M.Tech Cloud Computing ZG527 | Professor Arun Vadekkedhil | Lecture: 22 November 2026 | Recording: 1h 57m 53s**

**Sources:** November 22 transcript (46 pages); previously supplied complete Cloud_Computing_Slides (2).pdf (271 pages, including slides from multiple classes). [Chapter 11 — capacity and SLA introduction](CHAPTER-11.md) · [IaC Exam Guide](IAC-EXAM-PREPARATION.md).

**Source convention:** [Lecture] is explicitly covered on November 22; [Video] is the Google SRE/DevOps video played in class; [PPT] is supporting or supplementary content from the shared slides; [Supplementary] is independently written explanation, example or technical correction. This is a self-contained textbook, not a verbatim lecture transcript. The class did **not** execute a deployment or multitenancy lab during this recording.

## 0. What was taught and why it connects

The lesson completes the theory course by linking five ideas:

1. **SLA / SLO / SLI:** How can a business make service reliability measurable and contractual?
2. **SLA lifecycle and application onboarding:** When may a cloud provider promise performance, and what checks must happen before hosting legacy software?
3. **Multi-tenancy:** How can one application serve multiple distinct organisations without mixing their data or letting one monopolise the system?
4. **Cloud-native application construction:** Why separate monoliths/microservices, state, configuration and backing systems?
5. **Delivery/operations:** How do APIs, CI/CD, observability, deployment choices and human oversight keep a service dependable?

The professor said this lecture finished the main theory and planned scenario-based exam revision at the following meeting.

## 1. SLI, SLO and SLA — what Google's SRE video demonstrated [Video ~0–9m]

### 1.1 Original problem: developers want faster releases; operations wants fewer incidents

If developers and SREs argue over whether an application is “reliable,” neither side can decide until reliability has a **common quantitative meaning**. The video described three steps: define the reliability measurement, agree on an appropriate target, and decide beforehand how to respond when that target is missed.

| Term | Expanded name | Role | FreshCart illustration [Supplementary] |
|---|---|---|---|
| **SLI** | Service Level Indicator | Real measurement | Last month's actual checkout success rate |
| **SLO** | Service Level Objective | Numerical reliability/performance target over a time period | At least 99.9% eligible checkouts succeed monthly |
| **SLA** | Service Level Agreement | Customer/provider commitment, terms, consequences/remedies | Service credit if contractually defined availability is below threshold |

**Remember:** SLI = observed; SLO = objective; SLA = agreement. These are connected, not interchangeable.

**Examples from video:** P99 response latency of the previous five minutes below **300 ms**, or the error proportion over five minutes below **1%**. The metric/measurement is an SLI; the target over a defined window forms an SLO.

### 1.2 Worked success-rate exercise [Supplementary]

**Question:** FreshCart processed 100,000 eligible requests and 99,940 succeeded. Its monthly SLO is **99.9%**. Did it meet the target?

    SLI success rate = 99,940 / 100,000 × 100
                     = 99.94%
    SLO = 99.9%
    99.94 >= 99.9 -> SLO MET.

**But is the SLA met?** Not necessarily: the commercial SLA can use a different window, downtime minutes, exclusions and measurement rules. Read its actual conditions.

### 1.3 Why not demand 100% reliability?

As reliability approaches perfect availability, additional engineering investment grows and may delay valuable features. The video recommended an **appropriate** reliability target agreed across product and operations, not blindly pursuing 100%. An **internal SLO may be stricter than a contractual SLA**, providing early-warning headroom.

**Simple time-availability arithmetic [Supplementary]:**

    Minutes per 365-day year = 365 × 24 × 60 = 525,600
    99.9% allowed downtime = 525,600 × 0.001 = 525.6 minutes
                           = 8h 45m 36s
    99.999% allowed downtime = 525,600 × 0.00001
                             = 5.256 minutes

**Important:** The video loosely mentioned “nine hours”; **8h45m36s** is the more precise 365-day figure. A request-success SLO and a time-availability SLA must not be conflated.

**Extra [Supplementary]:** An error budget is the allowance implied by a target: 99.9% success permits 0.1% failures, or 100 failed eligible requests out of 100,000. The video announced a separate future discussion of error budgets; the professor did not conduct a full error-budget policy lesson here.

## 2. The SLA lifecycle: five phases [Lecture ~9–15m; PPT SLA Life Cycle]

The master PPT lists exactly these five phases:

| Phase | What the provider/customer does | Real-life analogy |
|---|---|---|
| **1. Contract definition** | Provider specifies standard service catalog, measurement, exclusions, shared responsibilities and baseline SLA | Restaurant publishes menu and service terms |
| **2. Publishing and discovery** | Provider advertises service options so customers can find/compare them | Customer reviews the menu |
| **3. Negotiation** | Customer and provider evaluate actual workload and agree feasible customized terms | Discuss allergies, event size and price |
| **4. Operationalization** | Activate service, measure SLIs, manage incidents, report compliance | Deliver and continuously monitor service |
| **5. Decommissioning** | Close contract, retire resources, address data export/retention and billing | End the engagement, return assets |

**Original EULA question:** We habitually scroll past an app's end-user license agreement and click “agree.” Does that make an EULA the same as SLA? **No.** The lecturer used it as a familiar analogy for publishing terms; an SLA specifically governs service levels and remedies, not just software-use rights.

### 2.1 Why negotiation is more than choosing a percentage

**Professor's scenario:** Customer wants every request below 1 ms or expects the application to remain below 3 seconds, but its DB is unindexed, unpartitioned and growing quickly.

**Reasoning:** Provider may guarantee **infrastructure availability** but cannot reasonably claim its own platform patching will fix the customer's inefficient SQL. Parties must establish responsibility boundaries, users, workload intensity, DB growth, dependencies and conditions. The provider risks accepting impossible terms without due diligence.

**Supplementary example:** A payment API's DB query takes 4 s before migration. Moving its VM to a more available cloud does not logically make it a 1-ms API. Profile and fix the query or establish realistic guarantees.

### 2.2 Operationalization is not “sign and forget”

    Publish SLI definitions -> Collect metrics -> Compare with SLO window
          -> Alert/diagnose -> Resolve incident -> Review SLA performance
          -> Capacity/security/renewal decisions -> End of service

**SLA protects both sides:** It gives the customer explicit expectations and protects the provider from being held responsible for every unrelated application bug.

## 3. Application-hosting/onboarding lifecycle: distinct from SLA phases [Lecture ~15–28m]

The professor described actual work required to move a legacy/on-prem application into managed hosting.

### 3.1 Three feasibility assessments

**Full question:** Before hosting an old application in cloud, what should the provider check?

1. **Technical feasibility:** supported OS, runtime, applications, drivers, network protocols, dependencies and migration compatibility. Professor's analogy: a device that only supports an incompatible mobile-radio technology cannot access every newer network automatically.
2. **Infrastructure feasibility:** sufficient CPU/memory/storage/network capacity and the right host shapes; do you need unusual dedicated hardware?
3. **Financial feasibility:** will extra equipment, operations or support cost exceed the value of the contract? Both parties must agree sustainable economics.

**Application profiling [Lecture]:** Look beyond “it starts.” Investigate memory leaks, object lifecycle, database indexes, SQL execution, parallelism, peak load, security vulnerabilities and growth. Testing with only a few users might miss production pressure.

### 3.2 Data at rest versus data in motion: original cloud/on-prem database question

**Given:** Bank API moves to cloud; core database remains on-prem.

**Question:** Does retaining the database on-prem automatically mean customer data stays out of cloud? **No.**

    Customer -> Cloud API -> Private network -> On-prem database
                         <- records/response <-
                Cloud memory/cache/logging/analytics may process data

**At rest** = persistently stored on disk/database. **In motion** = records travelling through networks. Data can also exist temporarily **in use**, in process RAM. Evaluate encryption in transit, authentication, network boundaries, residency, caching, logging, DLP and whether moving the data is legally/contractually allowed. Merely leaving disks on-prem does not eliminate exposure.

### 3.3 Packaging, onboarding, parallel testing, cutover

**Original lifecycle:**
1. Profile and approve technical/infrastructure/financial fit.
2. Package and onboard app into hosting platform, configuring its virtual/cloud environment.
3. Run in **pre-production** similar to real production and test with limited users.
4. Run **old and new systems in parallel** where safe, reconcile functionality/performance, obtain acceptance.
5. Promote to production and serve full user base.
6. Decommission at end of service and honour data and contractual obligations.

**Supplementary warning:** For a financial application, a parallel run must not result in both systems posting the **same payment** to the ledger. Establish write authority and reconciliation.

## 4. Multi-user, multi-instance and multi-tenant: professor's course-app question [Lecture ~32–43m]

**Original question:** Professor builds one app with lectures and labs and gives every student a **separate copy**. Is it multi-tenant because many customers use it?

**Answer: NO.** That is normally **multi-instance**. Multi-user means many users can access a system (perhaps all from one organisation). Multi-tenant means **logically distinct customer organisations share the same application service architecture**, with isolated data, identity and configuration.

### 4.1 Draw the four architecture variants

**A. Multi-instance with dedicated application and DB:**

    Tenant A -> Application A -> Database A
    Tenant B -> Application B -> Database B
    Tenant C -> Application C -> Database C

**B. Shared application with separate tenant databases:**

    Tenant A --\
    Tenant B ---> Shared application -> Tenant registry/router -> DB A / DB B / DB C
    Tenant C --/

**C. Shared application and tenant-aware shared table:**

    Tenant A --\
    Tenant B ---> Shared application -> Shared DB
    Tenant C --/                       tenant_id isolates records

**D. Multiple replicas of one logically multi-tenant application:**

    Tenants A,B,C -> Load balancer -> App replica 1 / App replica 2
                                   -> Tenant-aware shared DB

**Technical clarification:** “Single instance” is a helpful classroom abstraction; multitenant services can have **multiple physical runtime replicas** without becoming one independent custom app per tenant.

### 4.2 Why businesses use multitenancy

Professor's **one house versus apartment building** analogy: the same plot/utility infrastructure can serve more families efficiently. Similarly shared software can reduce separate upgrades, repeated code maintenance, infrastructure duplication and feature-release delays. But sharing requires secure boundaries and introduces operational contention.

### 4.3 Salesforce quotation / CPQ example

**Original problem:** Tenant A requires manager approval for high-value sales quotations; Tenant B allows salesperson approval without escalation. How does one Salesforce platform accommodate both?

**Answer:** Core application logic is common; **tenant-specific metadata, feature flags, workflows and permissions** select each tenant's rule. **Supplementary process:**

    Authenticate user -> resolve trusted tenant_id -> fetch that tenant's quote rules
       -> quote requires approval? yes -> manager workflow
                             no -> issue quote

**Never accept any client-supplied tenant ID without verifying authorisation**, or a user could retrieve another organisation's rules and data.

## 5. Evolution: from dedicated custom software to a genuine multitenant platform [Lecture ~49–63m]

| Maturity stage | Architecture | Customer-specific functionality | Main challenge |
|---|---|---|---|
| **Custom instances** | Independent code branches and deployments | Modify source per client | Patches, features and upgrades repeated everywhere |
| **Configurable instances** | Separate deployments but common extension/report/form designers | Modify configuration rather than core program | Many independently managed deployments remain |
| **Shared application, hybrid databases** | Common application and per-tenant DBs | Tenant metadata + routing | Per-tenant DB upgrade/connection/security complexity |
| **Fully multi-tenant application** | Common service logic and tenant-aware storage | Tenant registry/configuration, shared release | Data isolation, noisy neighbours, governance |

**Professor's historic example:** Crystal Reports and report designers allowed customers to define extra reports without branching source. Some systems added generic extra attributes or key-value extensions instead of constantly revising the base employee table.

**Student Q&A about AI:** If AI can generate a custom version quickly for every customer, is multitenancy obsolete? **No.** Rapidly writing 100 variants does not remove the ongoing complexity of maintaining, patching, securing, testing and deploying 100 independent instances. AI may accelerate development, but system design/operations still matter. The professor emphasized human comprehension and oversight.

## 6. Full worked HRIS multi-tenant schema exercise [Lecture ~65–75m + Supplementary SQL]

### 6.1 Exact problem

Tenant A and B each have an employee table with **employee_id, employee_name, department, salary**. Design a **shared database** supporting both tenants without mixing their payroll records. Explain migration and per-tenant additional fields.

**Step 1: create the tenant register** [Supplementary SQL reflecting the professor's concept]:

~~~sql
CREATE TABLE tenants (
  tenant_id VARCHAR(20) PRIMARY KEY,
  tenant_name VARCHAR(100) NOT NULL
);
~~~

**Step 2: create a tenant-aware employee table**:

~~~sql
CREATE TABLE employees (
  tenant_id VARCHAR(20) NOT NULL,
  employee_id VARCHAR(20) NOT NULL,
  employee_name VARCHAR(100) NOT NULL,
  department VARCHAR(100),
  salary DECIMAL(12,2),
  PRIMARY KEY (tenant_id, employee_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);
~~~

**Why composite key?** Tenant A and B could each have employee ID 101; the pair (tenant_id, employee_id) prevents collision.

| tenant_id | employee_id | name | salary |
|---|---|---|---:|
| A | 101 | Anita | 75000 |
| B | 101 | Bilal | 82000 |

**Step 3: always enforce tenant authorization and scope queries.**

An unsafe query filtering **only employee_id = 101** can expose both tenants' records. A safe query uses the **authenticated and authorised tenant_id** AND the employee_id; enforce isolation across API, database, cache, export, search and job processing. **A tenant_id column by itself is not a security boundary**.

**Step 4: data migration and cutover.** Add tenant_id to all tenant-owned tables, backfill records for A/B, adjust joins, keys, indexes and foreign keys, migrate privileges and reports, reconcile counts/balances, perform negative cross-tenant tests and controlled cutover.

**Step 5: tenant-specific fields.** Historical approach: fixed columns like custom1...custom10; better extensibility can use metadata schemas/key-value pairs or carefully governed document fields. The professor linked this to the evolution of NoSQL/document storage.

**Technical qualification:** NoSQL is **not required** for multi-tenancy and is not inherently better than relational storage. Videos/audio are often stored as separate objects with metadata rather than squeezed into traditional scalar database columns. A shared relational schema plus row-level security may be appropriate for many services.

### 6.2 Architecture choice table

| Design | Isolation model | Strength | Cost/risk |
|---|---|---|---|
| Shared DB + shared tables | tenant ID per row | Highly efficient at scale | Cross-tenant query bug possible |
| Shared DB + dedicated tables | Each tenant has own tables | Some schema isolation | Schema sprawl |
| Dedicated database per tenant | Separate database credentials/state | Stronger data separation | Routing, provisioning and upgrade cost |
| Dedicated app + dedicated DB | Full silo | Customisation/failure boundary | Highest repeated operations |
| Shared app + dedicated DBs | Hybrid | Shared code, isolated storage | Tenant registry/connection complexity |

## 7. Multi-tenancy security, compliance and noisy neighbours [Lecture ~48–78m]

### 7.1 Original student question about data governance

**Question:** How can a common app/database satisfy customers with different compliance requirements and data-isolation obligations?

**Professor's answer:** Evaluate regulations/contract and **data at rest and in motion** before selecting pooled, separate or hybrid architecture. Some regulated systems may require separation; an inappropriate shared model can violate obligations.

**Technical nuance:** GDPR and other rules do **not automatically ban all multi-tenant cloud designs**. Compliance depends on actual data, region, controls, contracts and applicable law.

### 7.2 The apartment-building analogy

**Walls** = security/data isolation: neighbours should not hear your conversations or enter your home. **Shared lift/amenities** = CPU, memory, DB connections, network, cache and storage; one noisy tenant can monopolise common infrastructure. **Poor walls or plumbing** = a code defect leaking tenant records or a runaway workload slowing others.

**Controls [Supplementary]:** verified tenant identity, RBAC and row-level security, tenant-scoped encryption/cache/objects/logs, quotas and rate limiting, correct resource requests/limits, monitoring by tenant, tests for forbidden data access.

**Original professor concern:** A bucket/object written for Tenant A should never accidentally be returned to Tenant B. Isolation must be enforced at every read/write path, not left to developer memory.

### 7.3 Shared database with separate tenant routing

**Question:** One app but tenant A/B have independent DBs; how does app know which to use?

**Answer:** Authoritative tenant registry maps a verified tenant to its database settings and permissions. Request handler selects correct backend. Credentials/access must remain isolated, and routing must be tested for failures and misclassification.

### 7.4 Singleton Q&A

**Question:** Is a Singleton object pattern the same as a single multi-tenant app? **No.** Singleton constrains an object-instance inside a running process. Multi-tenancy describes tenant identity, configuration, access and resource separation. A singleton connection pool manager can exist *inside* a multitenant app, but does not provide isolation.

## 8. Monolith versus microservices [Lecture ~80–90m]

**Original shopping app example:** In a **monolith**, browse, search, payment, orders and account functionality ship as one deployable application. In **microservices**, selected capabilities become separate services with their own deployments and API/event interfaces.

**Kerala feast versus cloud kitchen analogy:** A fixed feast arrives as one combined selection; a takeaway menu lets you order specific portions. Similarly, microservices can scale a heavily used checkout/API independently instead of scaling all modules.

| Property | Monolith | Microservices |
|---|---|---|
| Release | Combined artifact/release | Can deploy service independently |
| Scaling | Scale combined app replicas | Target busy services individually |
| Communication | Often in-process calls | Network APIs/events |
| Operational burden | Lower for many smaller teams | Network reliability, observability, data consistency, many deployables |
| Failure | Coupled failures possible | Better isolation possible, but cascades remain |
| Best fit | Simpler cohesive product/team | Complex independent scaling/teams justify overhead |

**Professor's caution:** Monolith does **not** automatically mean bad software; microservices are not a magic bullet for all legacy applications.

**FreshCart application:** Prior example had multiple web/API/DB/cache parts. If API load rises faster than web load, independently increasing API replicas may be efficient—until database/cache/network limits become bottlenecks.

## 9. Serverless and MCP reference [Lecture]

**FaaS:** Small triggered functions run on managed infrastructure; provider handles function execution environments. Examples from lecture: **AWS Lambda** and **Azure Functions**. **Supplementary use case:** product image uploaded -> resizing function generates thumbnail, no permanently managed dedicated image VM required. Servers still exist; they are provider-operated.

**MCP terminology correction:** The lecturer called it “model control protocol” while using it as an analogy to documented tools. The established name is **Model Context Protocol**. MCP enables AI applications to connect to tools/resources via a defined protocol, but is **not equivalent** to ordinary REST microservices or just docstrings. Treat the comparison as a lecturer's analogy.

## 10. Twelve-factor application methodology [Lecture ~90–100m]

The lecturer mentioned all/most principles briefly, especially external configuration, backing services, stateless processes, logs and environment parity. The complete list below is **a study reference**; not all details were taught equally in the recording.

| # | Factor | What it means for a first-time reader | Lecture emphasis |
|---:|---|---|---|
| 1 | Codebase | One version-controlled source, many deployments | Mentioned |
| 2 | Dependencies | Declare and isolate external libraries | Mentioned |
| 3 | Config | Environment-specific settings outside code | **Detailed** |
| 4 | Backing services | DBs, queues, caches are attached resources | **Detailed** |
| 5 | Build, release, run | Separate compiling, environment release, runtime | Mentioned |
| 6 | Processes | Keep app processes stateless, state external | **Detailed** |
| 7 | Port binding | Expose service on explicitly declared port | Mentioned |
| 8 | Concurrency | Scale with multiple running processes/replicas | Discussed |
| 9 | Disposability | Fast startup, graceful shutdown | Mentioned |
| 10 | Dev/prod parity | Make dev/test/prod reasonably consistent | **Detailed** |
| 11 | Logs | Emit streams collected by platform | **Detailed** |
| 12 | Admin processes | Run one-off management tasks in same context | **Supplementary** |

### 10.1 Config in the environment

**Full question:** QA and PROD connect to different DBs and message queues; should you compile passwords and URLs into code? **No.** Same build uses appropriate external config/secret manager settings for each environment. Secrets need **access controls**; text files and environment variables alone do not inherently encrypt them.

### 10.2 Backing services

**Professor's queue analogy:** A producer sends messages to a queue; a worker consumes them. Durable queues also require acknowledgements, retries, duplicate handling and appropriate production/non-production isolation. Treat database, queue and cache as replaceable attached resources with explicit configuration.

### 10.3 Stateless processes

**Worked issue:** Login reaches A and stores session only in A's memory; next request reaches replica B and sees no session. Use shared session storage or correctly designed stateless tokens. Replicas should be disposable.

### 10.4 Logs as streams and environment parity

Application writes event logs to collector-managed streams so deletion of a Pod/VM does not destroy operational history. Development/testing/production should have comparable runtime/dependency shape to expose drift before release, without sharing sensitive production data.

## 11. APIs and API gateways [Lecture ~100m]

**API:** agreed request/response contract for another service. **Waiter analogy:** waiter carries a diner order to kitchen and returns the result, rather than preparing the food.

**Gateway:** single entry that can enforce auth, version routing, monitoring, rate limits and policies. **Restaurant usher analogy:** guide people and control admission/throughput.

**Original classroom scenario:** Old clients use API v1, newer clients use API v2. A gateway routes each path/version to supported service without insisting both client populations upgrade instantly.

    Client -> Gateway -> /v1/orders -> old service
                      -> /v2/orders -> new service

**Technical clarification:** Rate limiting may **reject excess traffic (HTTP 429)** rather than waiting in a queue. A gateway doesn't automatically solve incompatible API versions or ensure every throttle policy buffers work.

## 12. Synchronous versus asynchronous integrations [Lecture]

**Synchronous:** caller waits for downstream result; if downstream is unavailable, request can time out or fail.

**Asynchronous:** caller publishes work to a queue/event stream; consumer acts later and returns results through status/callback/event. Helps absorb bursts but requires managing retries, acknowledgement, dead-letter queues, idempotency and delayed success/failure.

**Supplementary example:** FreshCart receives order request -> emits order-processing message -> worker charges payment and updates order -> status/notification. Use idempotency keys so a retried message doesn't cause duplicate charges.

## 13. CI/CD: precisely what FreshCart did [Lecture ~104–108m]

**Professor's actual distinction:** FreshCart GitHub Actions built/pushed **web and API container images**; deployment still occurred on students' individual machines/environments. Thus the example had **CI**, **not a complete automatic production continuous deployment** mechanism.

**Pipeline example:**

    Developer change -> Pull request -> Review and tests
       -> Merge -> Build container(s) -> Publish artifact
       -> Deploy test -> Integration/security tests
       -> Approval or automatic policy -> Production deployment
       -> Monitor + rollback plan

**CI:** frequent merges/build/tests; **continuous delivery:** deployable release prepared, production may require approval; **continuous deployment:** automatically publish/deploy passing changes to production.

**Professor's risk:** fast automation also rapidly propagates defects. Verify dependencies, tests and rollback before allowing fully automatic promotion. The lecturer advised knowledgeable human oversight, including when AI agents help code, deploy or debug. Vulnerability Assessment and Penetration Testing (VAPT) remains relevant.

## 14. Observability and deployment options [Lecture ~108–112m]

| Signal | Actual meaning | Supplementary example |
|---|---|---|
| **Logs** | Individual event records | Checkout validation failed for an order |
| **Metrics** | Aggregated numerical measurements | 2% 5xx requests, p99 = 900 ms |
| **Traces** | One transaction's path through services | Gateway -> API -> DB, with timings |
| **Alerts** | Notifications from defined conditions | p99 too high for 10 minutes |

**Four golden signals mentioned:** Latency = request time; Traffic = workload volume; Errors = failed requests; Saturation = CPU/memory/storage and constrained system utilisation.

**Real-world diagnosis [Supplementary]:** Gateway CPU low, user latency high; trace shows DB wait is 1.8 s. Scaling gateway isn't the first solution: inspect DB, pool and indexes.

**Deployment models:** VMs/IaaS give OS control; containers improve portability but bring orchestration operations; PaaS simplifies application hosting with managed runtime; FaaS suits event-triggered units. Choose **least operational effort consistent with required control and constraints**, as the professor recommended.

**Public/private/hybrid/multi-cloud:** public = third-party pooled cloud; private = organisation-dedicated infrastructure; hybrid = joined use of private/on-prem and public cloud; multi-cloud = multiple cloud providers. They can overlap but are not synonyms. The lecturer used multiple OTT subscriptions as an analogy to choosing different provider strengths.

## 15. Fully answered exam revision — 25 questions

**Q1. SLI versus SLO versus SLA?** SLI is measured outcome, SLO a target over an interval, SLA a contracted promise/remedy. Example: 99.94% success measured vs 99.9% goal; commercial SLA might measure differently.

**Q2. Why avoid unconditional 100% SLO?** Reliability gains become expensive and slow feature delivery; choose user-appropriate goal and keep internal early warning before contractual breach.

**Q3. Annual downtime at 99.9% and 99.999%?** 525,600 minutes/year; 525.6 min = 8h45m36s and 5.256 min respectively, under simple time-based assumption.

**Q4. SLA lifecycle?** Contract definition, publishing/discovery, negotiation, operationalization, decommissioning: promise, find, adapt, run/measure, exit.

**Q5. What if provider is asked to guarantee 1-ms response for a slow database?** Profile application first, negotiate responsibility and realistic performance; VM infrastructure availability cannot fix bad SQL.

**Q6. Three feasibility checks?** Technical compatibility; infrastructure/resources; financial viability.

**Q7. Data at rest/in motion risk?** Records persist in on-prem DB yet travel through cloud APIs/networks/cache/logs; review classification, encryption and regulatory requirements.

**Q8. What is parallel run?** Operate old and new service under controlled testing/cutover, compare and reconcile, sign off; avoid duplicated financial side effects.

**Q9. Why separate app copies aren't multitenant?** They are independent deployments (multi-instance) even when code is identical, not one shared tenant-aware service.

**Q10. Can a multi-tenant app run multiple replicas?** Yes; one logical shared architecture can have many load-balanced identical processes.

**Q11. Four tenancy architectures?** Dedicated app+DB, shared app/separate DB, shared app/shared table with tenant ID, replicated shared app and tenant-aware data.

**Q12. Salesforce different quote approvals?** Resolve authenticated tenant, load feature/workflow rules, apply tenant-specific approval and authorisation.

**Q13. Convert two HRIS databases to shared?** Create tenants registry, tenant_id on every tenant-owned table, backfill, keys/indexes/joins, access enforcement, tests and cutover.

**Q14. Is tenant_id sufficient for security?** No. Every read/write/export/cache/job must enforce actual tenant authorisation, possibly with DB row-level security.

**Q15. Shared table vs dedicated DB?** Shared is cheap/efficient but isolation controls crucial; dedicated offers stronger separation but higher operations and routing cost.

**Q16. Noisy neighbour?** One tenant monopolises shared CPU, memory, DB pools or network and slows others; impose quotas/limits and monitor.

**Q17. Four maturity stages?** Custom code forks → configurable separate instances → shared app/hybrid DB → fully tenant-aware shared model.

**Q18. Is Singleton equivalent to multi-tenancy?** No, Singleton is object creation pattern; multitenancy is customer/config/data isolation architecture.

**Q19. Monolith versus microservices?** Monolith combined release/easier operational model; microservices independent release/scale with distributed-system complexity. Neither always wins.

**Q20. Three central 12-factor practices?** Externalize config/secrets, treat DB/queues as backing services, keep processes stateless, collect logs as streams and keep environments aligned.

**Q21. Why gateway instead of only individual APIs?** Central version routing, authentication, rate limits and observability; it can direct v1 and v2 clients to compatible backends.

**Q22. Sync versus async?** Sync waits for response; async queues background work and needs acknowledgement/retries/idempotency and status tracking.

**Q23. Is GitHub Actions image build already continuous deployment?** No. It is CI/build/push. Actual automated deployment must be configured for CD.

**Q24. Logs, metrics and traces difference?** Logs are events, metrics numerical trends, traces follow one transaction across components; alerts act on thresholds.

**Q25. Hybrid versus multi-cloud?** Hybrid integrates on-prem/private plus public. Multi-cloud means multiple providers; categories overlap but differ.

## 16. Common misconceptions and corrections

| Incorrect idea | Correct takeaway |
|---|---|
| SLI, SLO, SLA are synonyms | Measurement, target and contract |
| An SLA solves application bugs | Responsibilities must be defined/negotiated |
| Database is on-prem so data never enters cloud | API responses may cross into cloud |
| 100 independent copies = multi-tenant | That is multi-instance |
| Multitenant means only one physical process | Multiple replicas can share one logical design |
| Tenant_id in row automatically prevents leaks | Enforce authorisation on every access |
| GDPR always forbids shared infrastructure | Actual requirements and controls decide |
| NoSQL mandatory for multitenancy | Relational/hybrid also valid |
| Singleton means multitenancy | Entirely different abstraction |
| Microservices must replace all monoliths | Trade-offs depend on workload/team |
| Serverless has no real servers | Provider operates them |
| MCP stands for Model Control Protocol | **Model Context Protocol** |
| API gateway rate limits always queue | Requests can be rejected |
| Image build is continuous deployment | Deployment is separate pipeline stage |
| Observability equals log files | Metrics, traces, logs and alerts complement |
| Human review obsolete because of AI | Responsible design needs validations and accountable oversight |

## 17. Full November 22 transcript coverage audit

| Original taught topic / question | Chapter section | Boundary |
|---|---|---|
| SRE video: dev-vs-ops, availability, p99 and error ratio | §1 | Video shown |
| SLA/SLO/SLI and more lenient SLA | §1 | Video and teacher |
| Five SLA lifecycle phases, EULA analogy | §2 | Lecture/PPT |
| Negotiation, 1-ms requirement, slow database | §2 | Lecture |
| Three feasibility assessments, legacy profiling | §3 | Lecture |
| Onboarding, on-prem DB data in motion, preprod/parallel run | §3 | Lecture |
| OTT/SLA customer remedies anecdote | §2 context | Lecture example, not current fact |
| Course app copies vs genuine multitenancy | §4 | Lecturer's question |
| Salesforce CPQ quote/approval workflow | §4 | Lecture |
| Shared app, per-tenant DBs, tenant registry | §§4,7 | Lecture |
| AI student Q about creating many separate apps | §5 | Lecture |
| Student Q on legal/compliance/data isolation | §7 | Lecture |
| Customized branches, report/form designer, full maturity | §5 | Lecture |
| Apartment walls and noisy-neighbour analogy | §7 | Lecture |
| HRIS employee table + tenant table + tenant-specific fields | §6 | Lecture + worked SQL |
| RDBMS/NoSQL/key-value extension discussion | §6 | Lecture, technical nuance |
| Singleton pattern question | §7 | Lecture |
| Monolith/microservices and Kerala feast | §8 | Lecture |
| FreshCart per-service scale and serverless | §§8–9 | Lecture |
| MCP wording and AI oversight | §§9,13 | Lecture with correction |
| Twelve-factor concepts | §10 | Lecture emphasis, full reference supplementary |
| API waiter, gateway routing/throttling | §11 | Lecture |
| Sync/async queues | §12 | Lecture |
| FreshCart GitHub Actions CI, not automatic CD | §13 | Lecture |
| Logs/metrics/traces/alerts, golden signals | §14 | Lecture |
| Public/private/hybrid/multi-cloud and deployment choices | §14 | Lecture |
| Next class planned scenario revision and sample-paper request | Below | Lecture admin |
| A multi-tenancy lab successfully demonstrated? | **No** | No recorded run |

**End-of-class administration [Lecture]:** Professor said shared slide version could be printed, planned next-class recap and scenario question examples, had not authored earlier-year papers, and said Quiz 2 score display would be checked. He encouraged labs but did not run new ones in this class. Official open-book/binding/calculator requirements must still be confirmed with BITS.

**Scope and verification:** The class transcript plus previously supplied slides support this chapter's concept coverage. SQL and numeric FreshCart scenarios marked as examples are teaching reconstructions, not alleged copied source code or lab executions. Contemporary product/security/outage remarks are identified as classroom perspectives, not verified current vendor facts. No lecture PDF/transcript or proprietary slides were uploaded to GitHub.

[Cloud Computing Master Index](README.md) · [Chapter 11](CHAPTER-11.md) · [IaC Exam Companion](IAC-EXAM-PREPARATION.md)
