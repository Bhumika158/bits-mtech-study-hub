# Chapter 8 — Cloud Service Models: PaaS, SaaS, BaaS, FaaS, Azure

**BITS M.Tech Cloud Computing · Professor Arun Vadekkedhil · Lecture of 18 October 2026**

**Source boundaries:** October 18 lecture transcript; Cloud_Computing_Slides (1).pdf, 54 PDF pages (printed slide numbers 2–55), generated 14 November 2026. The slide deck was produced **after** the lecture. **[Lecture]** indicates material discussed in class; **[Slide-only]** is additional slide material; **[Supplementary]** indicates an independently constructed example, not the professor's demonstration. First draft; no cloud lab verified.

## 1. What is a service model? [Lecture ~8–18 min]

The professor used the analogy of electricity supply. People once managed individual lamps and fuel; a utility supplies electricity as a service. Cloud computing likewise provides computing capabilities on demand. Physical computers still exist—the difference is who runs them.

| Model | What you consume | What you manage | Example |
|---|---|---|---|
| IaaS | VM/storage/network | OS, runtime, code and data | EC2 |
| CaaS | Container execution/orchestration | Images and workload configuration, possibly nodes | EKS/AKS |
| PaaS | Managed application runtime | Application and settings/data | Azure App Service |
| SaaS | Finished software | Users, settings and data governance | Microsoft 365 |
| BaaS | Packaged backend SDKs/APIs | Client app, access rules | Firebase |
| FaaS | Event-driven function execution | Function and triggers | AWS Lambda |

**Original question [Lecture ~20–27 min]:** If you drive east on Mumbai's Western Express Highway, does it become a new highway? Likewise, if you install IIS and SQL Server on an Azure VM, have you bought PaaS?

**Answer:** No. It remains **IaaS** because you still administer the guest operating system and runtime. Azure App Service is PaaS because Azure operates its managed app runtime. Service model depends on the responsibility boundary, not the brand or programming language.

## 2. Shared responsibility [PDF p.7]

| Layer | On-premises | IaaS | PaaS | SaaS |
|---|---|---|---|---|
| Application | You | You | You | Vendor |
| Business data and governance | You | You | You | Shared |
| Middleware/runtime | You | You | Vendor | Vendor |
| Guest OS | You | You | Vendor | Vendor |
| Hypervisor, physical servers | You | Vendor | Vendor | Vendor |
| Underlying storage/network | You | Vendor | Vendor | Vendor |

**Explanation:** Vendor-managed database infrastructure does not mean the provider designs your SQL schema, fixes inefficient queries, decides retention or tests your recovery plan. Responsibility for access and data remains important in every model.

## 3. PaaS: provider runs the platform, you bring code [Lecture ~21–54 min]

A platform provides managed runtimes, deployment integration, scaling capabilities, connected databases/queues, identity/secrets and logs/metrics (PDF pp.6–9). The application team writes the code and manages its settings and data.

**Deployment sequence [PDF p.9]:**

    Commit source -> Build and test -> Release -> Managed runtime
    -> Platform serves requests -> Monitor / scale / replace instances

**Why teams use it:** shorter time to deploy, no guest-OS patching, shared pipelines, consistent platform environments. **Why teams may avoid it:** vendor-defined runtime versions and plans, limited kernel access, possible forced upgrades, cost at large constant load, complex low-level debugging and migration lock-in. The professor compared fixed-size platform plans to buying a cable in one of several predefined lengths.

**Six design habits [PDF p.15]:** keep config and secrets outside builds; keep processes stateless; connect databases as external backing services; design disposable instances; emit logs as collectable streams; maintain dev-production parity.

### Three PaaS quick checks [PDF p.16]

**Q1. On PaaS, who patches the guest OS?** The **provider** patches the hosting OS; you still maintain application code, configuration and security responsibilities.

**Q2. Your app stores login sessions in process memory. Why does it malfunction when a PaaS scales to three instances? [Lecture ~54:48: highlighted as possible five-mark exam question]**

**Full given situation:** Initially one app instance A manages login sessions. When traffic grows, the platform runs A, B and C and the load balancer can choose any instance.

1. Login lands on A; A's local memory records the session.
2. The next browser request is sent to B; B's memory has no such session.
3. The user appears logged out. A later request sent to A may unexpectedly succeed.
4. If A fails, its in-memory session is lost.
5. Root cause: the app's state depends on a specific replaceable process.

    Login -> A (session exists)
    Request -> B (session missing)
    Request -> C (session missing)

**Fix:** use a shared Redis/database session store accessible by all replicas, or correctly secured stateless tokens with expiry/revocation. Sticky sessions may temporarily hide the symptom but fail to solve recovery.

**Supplementary analogy:** If one hotel receptionist stores reservations only in a personal notebook, the other receptionists cannot check guests in. They need shared booking records.

**Q3. A PaaS provider moves the service to maintenance mode. Name two design decisions to lower migration cost, and justify. [Lecture ~54:48: possible five-mark question]**

**First:** use standard runtimes, portable containers where suitable and interfaces isolating proprietary APIs. **Why:** application logic is easier to redeploy elsewhere.

**Second:** use versioned infrastructure-as-code, environment-based configuration, separately managed secrets and tested data export. **Why:** resources and data can be recreated/moved more predictably.

**Supplementary example:** FreshCart with hard-coded provider database APIs and manual infrastructure changes is difficult to move; separating data access and making deployments reproducible reduces rework. Containers and IaC reduce, but never entirely eliminate, vendor lock-in.

## 4. Microsoft Azure architecture [Lecture ~55–72 min; PDF pp.17–29]

**Organisational structure [PDF p.19]:**

    Microsoft Entra ID tenant
        -> Subscription (billing/access boundary)
            -> Resource group (organises resources)
                -> Web app, App Service plan, Azure SQL, Key Vault

**Original class question:** Is Bicep an AWS service? **Answer:** No. Bicep is an Azure infrastructure-as-code language, compiled into Azure Resource Manager templates. Portal, Azure CLI, PowerShell and Bicep are ways to manage Azure.

**Control plane versus data plane [PDF p.21]:** Portal/CLI -> Azure Resource Manager -> app resources is a **management action**. Browser -> Azure front end -> running web app is **user/application traffic**. These are different paths.

**Reconstructed .NET example [PDF pp.11,22]:** A developer commits .NET code to Git, pipeline builds it, the application runs in Azure App Service plan. A staging deployment slot can be tested before release. Azure SQL stores application data, Key Vault stores secrets, and monitoring receives logs/metrics. The developer configures these resources; Azure operates the managed hosts/runtime.

**Managed database question [PDF p.27]:** If you use managed PostgreSQL, does the vendor own your indexing and authorisation? **No.** You still own schema, query efficiency, access rules, sizing, backup retention and restoration testing. The vendor operates the managed database platform.

**[Slide-only]** The PDF lists different PaaS families, vendor product retirement dates and service examples (Azure App Service, Elastic Beanstalk, Cloud Run, Heroku and others). Treat any lifecycle dates as slide claims, not independently verified current vendor status.


### 4.6 Four types (families) of PaaS — actually taught [Lecture 1:02–1:10; PDF p.24, slide 25]

**Original classroom question:** If all these services run application code without requiring a team to manage all of the underlying servers, why do we have different types of PaaS? Which type should a company choose?

**Lecturer's answer:** Different providers package largely the same *goal* for different customers, budgets, operational preferences and development styles. The professor named hyperscaler PaaS, developer-first PaaS, self-run enterprise PaaS and low-code PaaS. He compared the choice to buying a phone: the right choice depends on needs and budget, not an unconditional ranking.

| Family taught | Meaning | Examples in slides / lecture | Best-fit reason | Key caution |
|---|---|---|---|---|
| **1. Hyperscaler PaaS** | Application runtimes integrated into a large public-cloud ecosystem | Azure App Service, Google App Engine, AWS Elastic Beanstalk | Organisation also needs managed databases, identity, networking and monitoring in one ecosystem | Deeper dependence on cloud-specific settings/services |
| **2. Developer-first PaaS** | Streamlined developer experience focused on fast deployments from code/Git | Heroku, Render, Railway, Fly.io | A small team/startup wants a working URL quickly with few platform engineers | Platform tiers, pricing, limits and provider-specific workflow |
| **3. Self-run enterprise PaaS** | The organisation operates its own application platform on infrastructure it controls or contracts for | Red Hat OpenShift, Cloud Foundry | Governance, private deployment, existing infrastructure or specific enterprise constraints | Your platform team must still operate, upgrade and secure the platform itself |
| **4. Low-code application PaaS** | Tools for building business applications with visual models, forms, flows and integrations, sometimes supplemented by custom code | Microsoft Power Platform, Mendix, OutSystems; Salesforce platform ecosystem discussed in class | Business processes/forms can be created rapidly without a fully bespoke application framework | Customisation limits, governance and proprietary-platform lock-in |

**These are families, not four completely separate NIST service models.** All fit broadly under platform/application development services, but what the customer operates varies. A self-run PaaS is *not* an arrangement where the external provider automatically takes over all patching.

#### 1. Hyperscaler PaaS — reconstruct the retail web portal

**Professor's scenario [Lecture ~1:03]:** A retailer deploys a customer-facing website. The team connects a Git repository to Azure App Service; the web app uses Azure SQL and cloud identity, networking and monitoring.

```text
Git repository -> CI/CD -> Azure App Service (website/API)
                                |-> Azure SQL (data)
                                |-> Identity/secrets
                                |-> Azure Monitor (logs)
```

**Why hyperscaler?** The full surrounding ecosystem is available under one cloud provider. **Why not automatically best?** Proprietary service integration increases switching cost. Azure and AWS both sell several cloud models: choosing Azure does not *by itself* establish PaaS.

#### 2. Developer-first PaaS — a startup launch

**Supplementary example:** Two developers have a small Node.js API. They connect GitHub to a developer-oriented PaaS, configure environment variables, deploy, and receive a hosted application URL. They are not provisioning or patching VM guests themselves. Compared with a hyperscaler's broad cloud estate, the interface is deliberately focused on shipping applications.

**Professor's point:** Heroku, Render and Railway are alternatives serving different market needs. They are not inherently inferior; compare actual features, supported workloads, cost and operational expectations. **Do not assume** every developer-first PaaS includes a full browser-based code editor or Visual Studio: some provide build/deploy services rather than authoring tools.

#### 3. Self-run enterprise PaaS — controlled internal platform

**Supplementary example:** A bank runs OpenShift in its own approved environment. Developers push images/manifests into a platform managed by an internal SRE/platform team. Application teams get a standardized deployment experience, but the bank's platform team still manages upgrades, clusters, policy and capacity.

**Why choose it?** Existing enterprise infrastructure, internal control, special governance requirements and defined operating practices. **Why not always?** A private setup is not automatically more secure; the organisation now bears platform operating and security responsibilities.

#### 4. Low-code PaaS — build a workflow, not a whole platform

**Supplementary example:** An HR team creates a leave-approval app with employee forms, manager approval and notifications. A low-code platform provides workflow and data-connector building blocks. Developers may add extensions for complex requirements.

**Classroom follow-up [Lecture ~1:09]:** A student asked whether Salesforce can be placed here if it is already a SaaS platform. The professor explained that **Salesforce CRM is consumed as SaaS**, while its development platform (historically Force.com; associated with Apex and declarative tools) enables building/extending applications. A provider can serve **both** product types. Do not label all of Salesforce simply "low-code" or confuse Apex with the platform name.

**Decision question for exams:** If a team already has custom source code and requires specific hosting controls, compare hyperscaler/developer-first PaaS. If it must own the platform and deployment policies, compare self-run enterprise PaaS. If the requirement is predominantly forms/business workflows, consider low-code. Then evaluate budget, isolation, integrations, compliance and portability.

### 4.7 Two further classroom points [Lecture ~1:10–1:13]

**Shared-responsibility analogy — resort and school picnic:** A resort supplies its premises and operates the facilities. A school principal bringing a class remains responsible for children behaving safely. Similarly, a managed cloud provider handles the *platform*, while the application's owner must validate access, performance, data policy, secure code and costs.

**Managed does not mean provider fixes an application:** Elastic Beanstalk or App Service may create/manage instances and infrastructure, but code defects, inefficient queries and misconfigured application identity still need the customer to fix them. The lecture used Elastic Beanstalk as an illustration; it is a **PaaS-style service**, not SaaS merely because a provider owns its infrastructure.

### 4.8 A source-sensitive correction about container services

The slides distinguish **CaaS** from PaaS in PDF p.10: container images are deployed to managed orchestration, often leaving the customer with node, networking and workload responsibilities, whereas a code-first PaaS abstracts more of those decisions. Managed Kubernetes (EKS/AKS/GKE) varies considerably by worker-management mode. The precise responsibilities of a product matter more than its label.


## 5. SaaS and multi-tenancy [Lecture ~1:13–1:36; PDF pp.30–41]

**Installed versus SaaS:** Self-hosted software requires customer installs/upgrades, while SaaS provides a finished vendor-hosted application, usually with subscription billing and vendor-driven updates. Customers still manage access settings, information and contractual obligations.

**Original professor question [~31–36 min]:** Is Netflix/Amazon Prime Video SaaS? Students debated subscription versus software functionality. The professor emphasised business productivity applications such as Microsoft 365 and Salesforce rather than content streaming.

**Source-sensitive note:** This is a **classroom framing**, not a universal law that streaming can never be considered a cloud-delivered service. Also, Netflix consuming AWS infrastructure is a separate customer-provider relationship from Netflix serving viewers. Use Microsoft 365 and Salesforce as unambiguous SaaS exam examples.

**Salesforce example:** End users consume CRM as SaaS; developers extend Salesforce through Force.com/Lightning Platform and Apex, an associated platform capability.

### Why a shared SaaS application needs tenant isolation [Lecture ~1:20 onward]

**Original problem:** A vendor forks a new codebase/deployment for each customer A, B and C. Each branch needs patches, upgrades and merges; as customers multiply, maintenance cost grows.

**Better design:** One shared app version with customer/tenant-specific configuration, plus safe data segregation.

    Tenant A --\
    Tenant B ---> Shared application ---> Tenant-aware data access
    Tenant C --/                         ---> Separated A/B/C records

**Security:** Validate tenant identity and authorisation on every request. Apply tenant filtering or enforced isolation in database, caches, files and background processing. A tenant ID column without enforcement is not sufficient.

**SaaS tenancy models [PDF p.34]:**

| Type | Structure | Benefit | Risk |
|---|---|---|---|
| Silo | Dedicated app/data stack per customer | Isolation/custom tuning | High cost |
| Pool | Shared stack, tenant-aware controls | Efficiency | Isolation errors/noisy neighbours |
| Bridge | Some shared, some dedicated components | Balance | Complex operations |

**Original classroom follow-up:** What if Tenant A wants a feature but Tenant B does not? Use tenant configuration, feature flags and supported extensions, not permanent copies of the whole product. The lecturer mentioned A/B testing.

**SaaS risks:** limited customization, forced changes, vendor outage, API/exit constraints, privacy/residency obligations and growth in subscription costs.

## 6. Full cost calculation: SaaS subscription versus on-prem ownership [Slide-only, PDF p.37]

**Exact slide question:** 200 users; SaaS = **$100/user/month**; on-prem = **$350,000 upfront + $150,000/year** for maintenance/hosting/admin. Determine cumulative cost for 1–5 years and crossover point. **Hypothetical values.**

**Step 1:** SaaS monthly = 200 × $100 = $20,000. Annual = $20,000 × 12 = **$240,000**.

**Plain-text formulas, readable in GitHub (USD thousands):**

    SaaS after Y years = 240 × Y
    On-prem after Y years = 350 + 150 × Y

| End of year | SaaS ($000) | On-prem ($000) | Lower cost |
|---:|---:|---:|---|
| 1 | 240 | 500 | SaaS |
| 2 | 480 | 650 | SaaS |
| 3 | 720 | 800 | SaaS |
| 4 | 960 | 950 | On-prem |
| 5 | 1,200 | 1,100 | On-prem |

**Break-even arithmetic:**

    240Y = 350 + 150Y
    90Y = 350
    Y = 350/90 = approximately 3.89 years

**Answer:** SaaS wins at the ends of years 1–3; on-prem becomes cheaper **during year 4**. At the end of year 4 on-prem saves $10,000. Do not say SaaS wins through all of year 4.

**Supplementary what-if:** If only 100 users, annual SaaS = 100 × $100 × 12 = $120,000, less than the $150,000 on-prem annual cost before adding its upfront charge. The simplified model then has no positive break-even year.

## 7. BaaS and FaaS: introduced in lecture, detailed in later PDF [Slide-only, PDF pp.42–46]

The professor introduced serverless, BaaS and FaaS near the end and said they would be revisited. The details below come mainly from the slides and supplementary examples—not a completed live demo.

**BaaS = backend you call.** Mobile/frontend clients use hosted authentication, database, file-storage, notifications and analytics via SDKs. **Supplementary example:** School-app prototype using managed login and storage instead of building backend services. Risks: proprietary APIs/data, incorrect security rules, scaling cost.

**FaaS = code that reacts.** A function runs after HTTP calls, file uploads, queue messages or timers and writes to a DB, queue or object storage.

    Product image uploaded
        -> Event triggers image-resize function
        -> Thumbnail saved to object storage

**Supplementary FreshCart example:** resize new product pictures on upload rather than operating a permanent image-resize VM.

**Constraints from slide:** keep durable state externally, cold starts, execution/concurrency limits, vendor-specific triggers, tracing difficulty, pay-per-invocation/runtime. The slide cites Lambda's 15-minute maximum; check current product limits for actual deployments.

**Remember:** “Serverless” means no **server management by you**, not the absence of servers.

## 8. FreshCart: choose a cloud model for each exact need [Slide-only, PDF p.52]

| Full workload | Best-fit model | Why |
|---|---|---|
| Custom storefront/API, standard stack, variable traffic, small team | PaaS | Deploy code, vendor runs runtime |
| Generate thumbnail when each image is uploaded | FaaS | Short event-driven work |
| Mobile prototype needs login/wishlist, little backend code | BaaS | Ready-made auth/data capabilities |
| Customer support tickets and CRM | SaaS | Configurable finished business software |
| Legacy inventory requires a particular OS image | IaaS | Needs guest-OS control |

**Selection reasoning:** Choose what matches the **technical requirements and responsibility boundary**, not what is trendy. Real FreshCart systems can use multiple models at once. CaaS is an additional option when portable container deployment/orchestration is central.

## 9. All source quick-checks and final exit questions

### SaaS quick checks [PDF p.41]

**Q1. One app instance serves all customers. What must stop Tenant A seeing Tenant B?** Authenticate tenant, authorize each request, isolate/query-filter data, protect caches/files, and test negative cross-tenant access.

**Q2. In the slide's cost example, which two changes make on-prem cheaper earlier?** Increase SaaS number of users or price per user, and/or decrease on-prem upfront/ongoing costs. Explain the change in annual slope.

**Q3. Three vendor-exit questions before a SaaS contract?** Can we export all records/configuration in useful formats? What are data-retention/deletion rules after termination? What migration APIs/support/fees and verified test exports exist?

**Q4. True or false: AWS is SaaS?** Misleading as a blanket claim. AWS offers multiple models. Identify an exact product: EC2 = IaaS; other products differ.

### Final exit check [PDF p.54]

**Q1. Most control and least control of OS among cloud models?** IaaS most guest-OS control; SaaS least.

**Q2. Why is AWS Lambda not PaaS in the session's classification?** It is FaaS, executing event-triggered function code with function-level execution/scaling and billing model.

**Q3. Two SaaS limitations to check?** Vendor exit/data portability and SLA/availability risk (also valid: integration, upgrades, privacy and long-term costs, with reasons).

**Q4. Startup wants login, DB and files with no backend code. Model and risk?** BaaS; major risks are security rule errors and proprietary API/data-model lock-in.

**Q5. A PaaS stops accepting new customers. What should an existing user do first?** Read the **official notice**, check existing-customer service status and timelines, inventory dependencies and plan/test an exit. New-customer closure does not automatically mean current workloads stop immediately.

## 10. Classroom AWS lab issue [Lecture ~0–8 min]

The professor reported BITS AWS lab restrictions involving an organisation **Service Control Policy** and a requested-region condition for **ap-south-1**, interfering with some global/billing actions; he sought CloudShell and lab access for planned AWS CLI/IaC and container work. **Study lesson:** organisational guardrails can prevent actions despite account-level permissions. This is a specific classroom observation, not universal proof that all billing uses one region. Lab scripts/results were not provided.

## 11. Coverage audit

| Material | Class Oct 18 | Later slide deck | Status in notes |
|---|---|---|---|
| Service models, electricity metaphor | Covered | Overview | Full |
| PaaS versus IaaS, highway analogy | Covered | Included | Full |
| PaaS responsibilities/benefits/limits | Covered | Detailed | Full |
| PaaS questions 2 and 3 | **Flagged for five-mark exam** | PDF p.16 | Fully worked |
| Azure hierarchy, Bicep, .NET architecture | Covered conceptually | Detailed diagrams | Reconstructed |
| SaaS, Netflix debate and Salesforce | Covered | Included | Nuanced |
| SaaS multi-tenancy/silo/pool/bridge | Covered | Diagrams | Full |
| Subscription break-even numbers | Concept discussed | PDF p.37 | Full slide-derived arithmetic |
| BaaS/FaaS mechanics | Brief intro; revisit later | Detailed | **Slide-only enrichment** |
| FreshCart five-model example | Not explained in equal detail | PDF p.52 | **Slide-only applied example** |
| Vendor retirement and regulatory specifics | General risk | Dated facts | Not treated as verified live facts |

**Do not invent:** professor quotes, live AWS/Azure execution, actual FreshCart deployment, or verification of time-dependent vendor policies.

## 12. Exam revision checklist (questions; full answers in Section 13)

Be able to explain without slides:
- Why installed IIS on an Azure VM remains IaaS, not purchased PaaS.
- The PaaS build/release/run flow and shared responsibility.
- **Why three replicas fail with in-memory sessions**, and a robust shared-state fix.
- **Two justified design decisions** for PaaS retirement.
- Azure tenant -> subscription -> resource group -> resources; control versus data plane.
- SaaS multi-tenancy isolation and silo/pool/bridge.
- The **3.89-year** break-even with all five yearly totals.
- BaaS versus FaaS and serverless constraints.
- Five FreshCart service model choices.
- Every **3 PaaS + 4 SaaS + 5 exit questions**, with reasoning.


## 13. Fully answered exam revision guide — study without slides

This section answers **every bullet of the original revision checklist**, rather than asking the student to recall material from elsewhere. Each question includes the expected core answer and an applied explanation.

### R1. Classify every cloud service model and identify who manages what

**Question:** Explain IaaS, CaaS, PaaS, SaaS, FaaS and BaaS by the unit supplied and by responsibility, with one example each.

**Answer:**
- **IaaS:** Provider supplies a VM, storage and networking. Customer chooses/patches the guest OS, runtime and application. **EC2** is an example. Suitable if OS-level control is required.
- **CaaS:** Provider supplies some managed container infrastructure/orchestration. Customer provides container images, service configuration and potentially worker-node management. **EKS/AKS** are typical managed-container orchestration offerings. Their node-management responsibility varies.
- **PaaS:** Provider runs a supported application platform; customer deploys **code or an app container**, controls data/app settings and selects plan/scaling configuration. **Azure App Service**.
- **SaaS:** Provider operates finished application software; customer uses it and manages users, tenant settings and data policy. **Microsoft 365**.
- **FaaS:** Customer deploys a short, event-triggered **function**; the provider manages execution/runtime. **AWS Lambda**.
- **BaaS:** Customer app invokes ready backend services for authentication, storage and data, rather than building them from scratch. **Firebase**.

**Exam memory rule:** OS control -> IaaS; deploy a full app -> PaaS; use finished app -> SaaS; deploy event handler -> FaaS; consume backend primitives -> BaaS. A managed Kubernetes solution introduces the CaaS category. Provider names alone are not categories.

### R2. Why does installing IIS and SQL on Azure VM remain IaaS?

**Given:** You rent a VM, install IIS, SQL Server and application code, manage Windows updates yourself.

**Answer:** The *purchased cloud product* is a VM. Because the customer manages guest OS, installed middleware and runtimes, it is **IaaS**. The customer has assembled their own platform *using* infrastructure. By contrast, in **Azure App Service**, the cloud provider runs the hosting runtime/OS and customer deploys code. Installing more packages on a VM does not change who operates the VM.

### R3. Draw and explain PaaS delivery and its six design habits

**Delivery:** Commit -> Build/test -> Release -> Run -> Monitor/scale/heal. The team changes code, CI/CD produces an artifact, PaaS runs it, and platform health/scaling mechanisms maintain service subject to configured rules.

**Six habits with why:**
1. **External configuration/secrets:** One code artifact can be reused safely in testing/production with different endpoints and credentials.
2. **Stateless processes:** Any replica can serve a request and failed instances can be replaced without losing a user's session.
3. **Backing services:** Data persists in independent databases/queues rather than disappearing with a replaceable app container.
4. **Disposable instances:** Fast startup and graceful shutdown make rolling changes and recovery easier.
5. **Log streams:** Centralised collection works even when hosts are replaced and developers cannot inspect underlying OS files.
6. **Dev/prod parity:** Matching runtime/dependency settings avoids surprises caused by environment drift.

**Supplementary example:** FreshCart's web frontend logs to platform output, uses an external session store and reads database URLs from environment settings. Any replacement instance can start from the same artifact.

### R4. Why do login sessions break when PaaS scales from 1 to 3 replicas?

**Given:** Login is saved in instance A's process RAM; platform adds B and C and routes each request to any replica.

**Reasoning:** Login reaches A -> session exists on A -> next request reaches B -> session absent -> user appears logged out. The issue is **local mutable session state** and an assumption that routing is sticky. An A crash loses the memory entirely.

**Fix:** Externalise sessions into shared Redis/DB, or adopt properly designed tokens, with secure access, expiry and suitable revocation. Use stateless instances; load-balancer sticky sessions alone do not ensure reliability.

**Exam sentence:** External session state decouples users from specific web server instances and enables safe horizontal scaling.

### R5. Give two justified choices when a PaaS product is retired

**Choice A:** standard runtime, containers where appropriate, clean adapters around vendor-specific APIs. **Justification:** reuse a greater fraction of the app on a different platform.

**Choice B:** infrastructure as code, environment-based settings, independent secret handling, tested data exports and restore procedure. **Justification:** reproduce the infrastructure and move data/configuration without rebuilding everything manually.

**Limitation:** These reduce, but do not remove, incompatible databases, network/security policies, storage and proprietary service semantics. Always check the vendor's support deadlines and migration guidance.

### R6. Explain four PaaS types and how to choose one

**Hyperscaler PaaS:** Azure App Service and similar large-cloud app runtimes with integrated SQL, identity and monitoring. Best when other enterprise services are already in that ecosystem; risk is cloud-specific integration.

**Developer-first PaaS:** Heroku/Render/Railway emphasise a simple build/deploy developer workflow. Best for smaller teams shipping quickly; evaluate tiers, scale and portability.

**Self-run enterprise PaaS:** OpenShift/Cloud Foundry run as an organisation-operated platform. Suits internal governance/control, but your platform engineers still maintain the platform.

**Low-code application PaaS:** Power Platform/Mendix/OutSystems support forms, workflows and business integrations. Suits rapid business applications; evaluate customisation constraints and vendor dependence.

**Professor's key point [~1:07]:** these are options for different needs and budgets, not a simple best-to-worst ranking. Salesforce CRM versus its development ecosystem is a useful SaaS/PaaS distinction.

### R7. Azure hierarchy, Bicep and control/data planes

**Hierarchy:** Entra tenant -> subscription -> resource group -> deployed resource. Tenant handles organisation identity; subscription establishes billing/access; resource group groups resources; resources are actual apps, databases and plans.

**Bicep:** Azure infrastructure-as-code language compiling into ARM templates, used to declare/deploy resources. It is **not** AWS and not an application programming language.

**Control plane:** operator/CLI -> Azure Resource Manager -> change resources. **Data plane:** customer's browser -> Azure front end -> running web app. These paths address different tasks.

### R8. What remains your responsibility with a managed database?

**Provider:** manages underlying hosts, database runtime/patching mechanisms, supported backup/failover features and platform health.

**Customer:** schema design, indexes and SQL, user permissions and network access, encryption choices/configuration, recovery targets and restore tests, resource sizing and costs.

**Example:** An unindexed query scanning millions of rows remains inefficient even if PostgreSQL is managed. A cloud provider cannot infer your business query correctness.

### R9. Contrast installed software and SaaS; explain multi-tenancy and silo/pool/bridge

**Installed:** customer usually hosts/patches application and infrastructure and schedules major upgrades. **SaaS:** provider hosts the finished app, maintains releases and offers configuration/extension interfaces.

**Multi-tenancy:** a shared product serves multiple customer organisations. Tenant identity is resolved/authenticated; every data operation must enforce appropriate tenant isolation. Sharing a codebase must **not** share unrestricted customer records.

**Silo:** dedicated infrastructure per tenant -> strongest isolation/custom tailoring, higher expense and repeated upgrades.

**Pool:** shared application/data architecture with logical isolation -> efficient but noisy-neighbour and policy-error risks.

**Bridge:** mixed dedicated/shared tiers -> flexible but more complex.

**Example:** One CRM codebase uses feature flags to offer a premium export option to Tenant A but not Tenant B, while each tenant can access only its own records.

### R10. Recalculate subscription versus ownership for 200 users

**Given:** 200 seats; $100 per seat per month; on-prem $350,000 upfront plus $150,000/year. Slide assumption, not an actual quotation.

**SaaS annual:** 200 × 100 × 12 = **$240,000**.

**Plain-text formulas, USD thousands:**

```text
SaaS total after Y years = 240 × Y
On-prem total            = 350 + 150 × Y
Break-even:
240Y = 350 + 150Y
90Y  = 350
Y    = 3.89 years (approximately)
```

| Year | SaaS ($000) | On-prem ($000) | Lower |
|---:|---:|---:|---|
| 1 | 240 | 500 | SaaS |
| 2 | 480 | 650 | SaaS |
| 3 | 720 | 800 | SaaS |
| 4 | 960 | 950 | On-prem |
| 5 | 1200 | 1100 | On-prem |

**Answer:** SaaS wins at year-ends 1–3. On-prem becomes cheaper during year 4. The crossing at 3.89 years changes with user count, subscription rate, hardware/maintenance costs and time horizon.

### R11. Explain BaaS versus FaaS and the meaning of serverless

**BaaS:** ready-made backend authentication, database, storage, push notification APIs/SDKs that an app **calls**. Example: mobile login via managed identity service. Main risk: access-rule misconfiguration and proprietary data/APIs.

**FaaS:** **your custom function** executes when a timer, queue, HTTP call or file upload triggers it. Example: upload a FreshCart product photo -> trigger thumbnail-resize function -> save resized image. Main constraints: execution/runtime quotas, cold starts, concurrency, external persistent state and trigger-specific integrations.

**Serverless:** provider manages underlying servers; **not** literally zero servers. **Classroom clarification:** "Login with Google" is not automatically FaaS; consuming an authentication service/SDK is different from deploying a triggered custom function.

### R12. Classify all five FreshCart workloads

| FreshCart requirement | Answer | Justification |
|---|---|---|
| Custom storefront/API on supported runtime | **PaaS** | Upload app code, leave host runtime to provider |
| Resize image after upload | **FaaS** | Short event-triggered code |
| Prototype login/wishlist/storage | **BaaS** | Consume ready-made auth/data SDK |
| CRM and helpdesk tickets | **SaaS** | Finished standard business application |
| Legacy inventory needing specific OS | **IaaS** | Requires guest OS control |

**Lecture scope note [~1:33–1:36]:** The professor discussed all five as a conceptual FreshCart system, but said the planned practical work would focus on **storefront web/API** rather than implementing every component.

### R13. Full recall of all 12 source quick checks

**PaaS (3 questions):**

1. **Who patches guest OS?** PaaS provider, while the customer owns application security/configuration.
2. **Why does 3-instance scaling break local sessions?** Other instances lack A's private RAM; use external sessions or correctly designed tokens.
3. **What reduces exit cost when vendor enters maintenance?** Portable runtime/code and reproducible IaC + exportable data with tested migration.

**SaaS (4 questions):**

1. **What protects Tenant A from Tenant B?** Verified tenant identity, authorisation, enforced data isolation for all requests/storage/cache/jobs.
2. **Which inputs make on-prem win sooner?** Increase SaaS seats/seat price, or decrease on-prem acquisition and annual support costs.
3. **Ask three exit questions:** What can be exported and in which formats? What is retention/deletion timing? How much support/cost/API access is needed to migrate?
4. **Is AWS itself SaaS?** Not as one blanket category; specific services have different models. EC2 is IaaS.

**Exit check (5 questions):**

1. **Most and least OS control?** IaaS most, SaaS least (among cloud models).
2. **Why Lambda not normal PaaS app?** Event-triggered function execution, i.e., FaaS.
3. **Two SaaS limits?** Exit/data portability and vendor availability; also upgrades, integration and pricing.
4. **Prototype wants login/DB/files with no server code?** BaaS; main risks are insecure access rules and proprietary dependence.
5. **PaaS stops new customer sign-ups: first step?** Read official notice, check current customer support and deadlines, inventory your dependencies and make an evidence-based migration plan.

### R14. How to answer a five-mark comparison/selection question

Use this answer structure:

1. **Define** the competing service models using provider/customer responsibilities (1 mark).
2. **State the workload constraints**: custom code, OS control, bursty events, backend building blocks or finished software (1 mark).
3. **Select and justify** the recommended model (1 mark).
4. **Give a realistic workflow or failure example** demonstrating why (1 mark).
5. **Mention one limitation/security or exit consideration** to show trade-off reasoning (1 mark).

This mark split is **supplementary exam-writing guidance**, not an official BITS marking scheme.

---

## 14. Updated taught-topic cross-check (October 18 transcript)

| Lecture topic | Approximate time | Chapter location | Verification |
|---|---|---|---|
| BITS AWS portal permission/SCP difficulties | 0–8 min | §10 | Covered |
| Metered-service/electricity analogy, six service names | 8–18 min | §1 | Covered |
| Docker/Kubernetes recap | ~15–18 min | Chapter 7 + §1 | Referenced; not needlessly duplicated |
| PaaS versus IaaS and highway metaphor | 18–27 min | §1, §3 | Covered |
| NIST PaaS definition, who manages what | ~27–31 min | §2–3 | Covered |
| Netflix versus SaaS Q&A and Salesforce | ~31–36 min | §5 | Covered with source caveat |
| PaaS runtime/build/scale services, Azure diagram | ~36–42 min | §3–4 | Covered |
| Vendor lock-in, plan sizing, automation bot policy example | ~42–49 min | §3 | Covered |
| PaaS benefits, limits, six design habits and exam questions | ~49–55 min | §3, §13 R3–R5 | Covered/expanded |
| Azure service model mix, tenant/subscription/groups, Bicep | ~55–62 min | §4, §13 R7 | Covered |
| **Four PaaS types; classroom Q&A** | **~1:02–1:10** | **§4.6 and §13 R6** | **New full coverage** |
| Managed service/shared responsibility resort analogy | ~1:10–1:13 | §4.7, §13 R8 | Expanded |
| SaaS definition, installed/subscription transition | ~1:13–1:20 | §5 | Covered |
| Multi-tenancy, code forks, tenant metadata, silo/pool/bridge | ~1:20–1:28 | §5, §13 R9 | Covered |
| SaaS benefits, cost trade-offs and suitability | ~1:28–1:32 | §5–6, §13 R10 | Expanded |
| BaaS/FaaS, what serverless really means, Google-login Q&A | ~1:32–1:35 | §7, §13 R11 | Expanded |
| FreshCart five-model exercise and lab scope | ~1:34–1:36 | §8, §13 R12 | Scope clarified |
| End-of-session queries, future hands-on/slide accessibility | After ~1:36 | Source notes | Administrative; not a substantive technical chapter |

**Remaining distinction:** Slide-only details such as specific vendor deprecation dates, a numerical subscription graph, extended FaaS limits and some decision tables are useful exam references but **should not be passed off as explanations the professor gave live**. The table confirms topic coverage, not verification of a complete lab run.
