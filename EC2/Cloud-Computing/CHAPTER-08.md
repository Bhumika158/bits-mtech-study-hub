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

## 12. Exam revision checklist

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
