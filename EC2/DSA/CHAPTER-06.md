# Chapter 6 — Complexity Classes (Master Guide)

**Sources:** 27 and **28 November 2026** lecture transcripts (Nov 28: 52m34s, 18 transcript pages); separate 30-page **Chapter-6_To be uploaded.pdf** generated 28 November; consolidated DSA slides pp.591 onwards. **Teaching boundary:** Nov 27 reached P/NP; **Nov 28 completes Chapter 6**, teaching CNF-SAT and a full Clique→Independent-Set reduction, while Cook–Levin and NP-hard/NP-complete receive only an overview. The slide outline includes further topics not worked in class.

## 6.1 What is the new question?

Earlier chapters asked how long an individual algorithm takes: O(1), O(log n), O(n), O(n log n), O(n²), O(2ⁿ), O(n!). Chapter 6 asks **which YES/NO decision problems can be solved efficiently**, and which proposed YES answers can at least be **verified efficiently**.

Read in this order: classroom complexity examples → polynomial time → decision problems → deterministic algorithms → **P** → certificates and **NP** → **Nov 28: CNF-SAT, Cook–Levin overview, graph reduction, NP-hard/NP-complete definitions**. The professor ends Chapter 6 after these.

## 6.2 Classroom question 1: Give algorithms taking O(1) and O(n)

**[TAUGHT, transcript pp.22–23] QUESTION:** Write an algorithm for each complexity. Explain why the algorithms, not merely their labels, satisfy the requirement.

**O(1) — array index:** GET(A,k): return A[k]. Under the RAM model a valid array index is accessed directly; the number of array elements n does not change the number of accesses. T(n)=Θ(1). The professor also accepts a fixed assignment such as a=5.

**O(n) — maximum in unsorted array:** Initialize max=A[0]. For each i=1..n−1, compare A[i] with max and replace max when larger. Return max. Example A=[4,11,2,7,5] yields **11** after **four comparisons**. Generally n−1 comparisons, T(n)=Θ(n).

**Important classroom correction:** “Find maximum” is not a constant-time operation on an ordinary unsorted array of variable size. You must inspect the entries.

## 6.3 Classroom question 2: What counts as polynomial time?

**[TAUGHT, PPT p.4; transcript pp.23–24]**

A fixed-degree polynomial has the form **aₖnᵏ + aₖ₋₁nᵏ⁻¹ + ... + a₁n + a₀**, with coefficients fixed and k independent of input size. A time bound by such a polynomial in the **length of the input** is polynomial time.

| Complexity | Polynomial bound? | Explanation |
|---|---|---|
| O(1) | Yes | Constant degree 0 |
| O(log n) | Yes | Bounded above by n |
| O(n) | Yes | Degree 1 |
| O(n log n) | Yes | Bounded by n² |
| O(n²), O(n³) | Yes | Fixed degrees |
| Θ(2ⁿ), Θ(n!) | No | Outgrow every fixed polynomial |

**Precision:** A loose O(2ⁿ) upper bound alone does not prove an algorithm cannot also have a tighter polynomial bound. Polynomial-time classification of a *problem* concerns whether **some correct polynomial-time algorithm exists**. The slide calls such algorithms efficient in the theoretical sense, but a very high degree can still be impractical.

**Connection to Chapter 5:** A knapsack DP taking O(nW) is *pseudo-polynomial*: if W is written in binary, its representation length is O(log W), so O(nW) is not automatically polynomial in input bit length.

## 6.4 Classroom question 3: Computational vs decision problems

**[TAUGHT, PPT p.5; transcript pp.23–24]**

The professor contrasts a task demanding an answer (index, path, maximum profit) with a **decision problem**, whose only answer is **YES or NO**. Formal P and NP are classes of decision problems.

| Computational / optimization question | Decision version |
|---|---|
| Where is target X in array A? | **Does A contain X?** |
| What is the shortest S→T route? | **Does an S→T route of cost at most K exist?** |
| What is maximum knapsack value? | **Is there a subset of weight at most W and value at least K?** |
| What is largest clique? | **Does a clique of size at least k exist?** |

**Complete example:** Array [5,9,12,20,27]. X=12 → computational answer index **2** (zero-based), decision answer **YES**. X=18 → decision answer **NO**.

## 6.5 Deterministic algorithm and P

**[TAUGHT, PPT pp.6,12–13; transcript pp.24–25]**

**Deterministic:** Each next step follows from the current input/state according to a fixed algorithm. With the same input, its result is the same. A deterministic algorithm may still have branching conditions such as IF.

**P = Polynomial Time:** The set of decision problems that can be **decided (YES or NO) by a deterministic polynomial-time algorithm** for all valid input instances. The slide denotes this formally as P={L | L can be decided in deterministic polynomial time}.

### P problem A: Is X in the given array?

**GIVEN (PPT p.12):** Array A=[5,10,15,20,25]. **ASK:** Is X=15 present? Is X=11 present?

**Algorithm, faithful to PPT linear-search method:** Examine successive elements; if equal to X return YES; after exhausting the array return NO.

- X=15 → 5 ≠15, 10≠15, 15=15 → **YES**.
- X=11 → no matching element after all 5 checks → **NO**.
- Worst-case **O(n)**, hence membership decision is in **P**.

### P problem B: Graph reachability

**QUESTION (PPT p.12):** Given graph G and vertices S,T, is T reachable from S?

Use BFS or DFS over adjacency lists in **O(V+E)**, returning YES when T is found or NO when every reachable vertex has been checked. This is polynomial time.

**Supplementary fully specified graph to practice:** V={S,A,B,T,X}; directed edges S→A, A→B, B→T; X has no outgoing edges. S→T? **YES**, path S→A→B→T. X→T? **NO**.

**Exam distinction:** P requires a solver that handles both YES and NO cases efficiently; showing one easy YES example is not enough.

## 6.6 NP: verify a YES answer, rather than first discover it

**[TAUGHT, transcript pp.25–26; PDF pp.14–19]**

**NP = Nondeterministic Polynomial Time.** Its decision problems have polynomial-size **certificates/witnesses** proving YES instances, which a deterministic **verifier** can check in polynomial time. Equivalently they are decidable by nondeterministic polynomial-time computation. NP does **not** mean “not polynomial.”

### Professor's example A: Three numbers summing to 20

**GIVEN (PPT p.16):** List [2,3,5,7,8,10,12]. **DECISION QUESTION:** Does there exist a choice of **three distinct list entries** whose sum is 20?

Someone proposes certificate **[3,5,12]**.

**Verify in order:** 3,5,12 are permitted distinct entries; exactly three were selected; 3+5+12=**20**. Therefore **ACCEPT** this certificate and answer **YES**.

**Important precision:** This small illustration shows the difference between finding and verifying; it does NOT prove the fixed-three-elements search is computationally hard. Enumerating all triples is O(n³), polynomial.

### Professor's slide example B: 0/1 Knapsack decision certificate

**GIVEN (PPT pp.7–11 and p.18):** Capacity **11**, value threshold **40**, items:

| ID | Weight | Value |
|---|---:|---:|
| A | 7 | 28 |
| B | 5 | 18 |
| C | 6 | 22 |
| D | 1 | 1 |
| E | 2 | 6 |

**QUESTION:** Does a subset have total weight ≤11 and total value ≥40?

**Proposed certificate {B,C}:** Weight 5+6=**11** ≤11, value 18+22=**40** ≥40. Items are distinct and permitted → **VALID CERTIFICATE, YES**.

**Invalid proposed certificate {A,B}:** Weight 7+5=**12** >11, so **reject this certificate**. That does **not** mean the original question has answer NO, since {B,C} is valid.

**Key teaching point:** Rejecting one guess does not prove a NO instance. Verification only checks whether a supplied certificate makes a YES claim true.

**Slide typo:** Dedicated Chapter 6 slide p.18 writes “Items = 6” although the pictured table has **five** items A–E. This study guide uses the displayed five-item data.

### P vs NP — exam comparison

| Question | P | NP |
|---|---|---|
| Primary promise | Can SOLVE YES/NO in polynomial time | Can VERIFY a YES witness in polynomial time |
| Definition | Deterministic polynomial-time decision | Polynomial-time verified YES certificates |
| YES and NO | Both efficiently decidable | A YES certificate can be validated; rejecting one certificate does not prove NO |
| Example | Array membership, reachability | Clique, knapsack decision |
| Relationship | **P ⊆ NP** | Contains P; may contain more |

**Why P ⊆ NP:** An NP verifier may simply run an existing polynomial-time deterministic solver and ignore the certificate. Whether **P = NP** is an open question; the lecture does not resolve it.

**Self-test:** What makes [3,5,12] a certificate? What do you verify for {B,C}? Why does rejected {A,B} not prove NO? Why is P a subset of NP?

## 6.7 November 28 classroom continuation — the central question about NP

**[TAUGHT: Nov 28, 2026 transcript pp.1–9, 52m34s recording; slides pp.7–19.]** The professor begins by revising polynomial-time complexity, decision problems, deterministic algorithms, solving versus verifying, certificates, P and NP. Keep the original Nov 27 material (§§6.1–6.6) as the foundation; the crucial Nov 28 extension is the discussion of **why an invalid certificate does not imply a NO-instance**.

### A. Original question and data — do not mix YES/NO with accept/reject

**DECISION QUESTION:** Given the five-item knapsack from §6.6, is there any subset of weight **at most 11** with total value **at least 40**?

A candidate **{B,C}** has weight 5+6=11 and value 18+22=40, so the verifier **accepts** the certificate and the decision instance has answer **YES**.

A different candidate **{A,B}** has weight 7+5=12, violating capacity. The verifier **rejects that candidate**. **It cannot conclude that the decision instance is NO**: {B,C} has already proved YES.

| Term | Exactly what it describes |
|---|---|
| YES-instance | The original decision question has **at least one** valid witness |
| NO-instance | **No** valid witness exists for that input |
| Accepted certificate | A particular proposed witness satisfies the conditions |
| Rejected certificate | A particular proposed witness fails at least one condition |
| Rejected ≠ NO | A different witness might still succeed |

**Professor's additional analogy (transcript p.8):** Someone failing to finish a marathon within a time limit does not establish that **nobody** can finish within that limit. It explains the logical difference between **one rejected candidate** and **no candidate exists**.

### B. Why does verification take polynomial time here?

**Given the certificate** (the chosen item IDs), check IDs are valid and unique; add their weights and values; compare two totals against 11 and 40. With n input items, this check can be implemented in polynomial time, for example **O(n)** when selections are represented by an n-bit vector.

**By contrast**, a naive search over all subsets may examine **2^n** possibilities. That is the professor's intuition for why finding a YES witness can be harder than checking one.

**Important mathematical correction to a repeated verbal simplification:** The professor sometimes says "NP problems cannot be solved in polynomial time" (transcript pp.6–9). This is **not** the definition of NP and is **not a proved fact**. NP problems have polynomial-time verifiable YES witnesses; some are also in **P**. Whether **every** NP decision problem can be solved in polynomial time is the unresolved **P versus NP** question. Similarly, needing 2^n attempts by *one brute-force method* does not prove that **no** polynomial-time method exists.

### C. Verification pseudo-algorithm — a faithful explanatory implementation

The lecture describes validation in words rather than providing this exact code. A concise reusable implementation for the original 0/1 knapsack decision certificate is:

    VERIFY_KNAPSACK(items, selectedIDs, W, K):
        seen = empty set
        totalWeight = 0
        totalValue = 0
        for each id in selectedIDs:
            if id not a valid item or id already in seen:
                return REJECT
            add id to seen
            totalWeight += weight[id]
            totalValue += value[id]
        if totalWeight <= W and totalValue >= K:
            return ACCEPT
        return REJECT

**Inputs:** entire item list, the proposed selection, W=11 and K=40. **Output:** ACCEPT or REJECT **for the proposed witness**, not an exhaustive YES/NO solver for every possible selection.

---

## 6.8 CNF-SAT — Boolean truth assignments and why 2^n appears

**[TAUGHT: Nov 28 transcript pp.9–11; Chapter 6 dedicated slides pp.20–21.]**

### A. Professor's original ASK

**QUESTION:** Given a Boolean expression **F** in conjunctive normal form, is there **at least one** assignment of TRUE/FALSE to its variables making the **entire formula TRUE**?

The professor asks students to recall **AND, OR and NOT** and counts possible assignments:
- 2 Boolean variables → **2²=4** combinations: TT, TF, FT, FF.
- 3 Boolean variables → **2³=8** combinations.
- n Boolean variables → **2^n** combinations.

**Definitions before solving:**
- **Literal:** x or its negation ¬x.
- **Clause:** literals joined by **OR** (∨); e.g., (x₁ ∨ ¬x₂).
- **CNF:** clauses joined by **AND** (∧); e.g., (clause1) ∧ (clause2).
- **Satisfying assignment:** a choice of truth values making **every clause TRUE**.
- **SAT** means some assignment makes F TRUE; **UNSAT** means no assignment does.

### B. Fully specified worked question for a new reader

**[EXPLANATORY SUPPLEMENT: the transcript's spoken formula is not recoverable reliably from the transcription. This clearly labeled exercise teaches the slide's CNF-SAT procedure without claiming to reproduce the professor's exact printed formula.]**

**GIVEN:** F = (x₁ ∨ ¬x₂) ∧ (x₂ ∨ x₃) ∧ (¬x₁ ∨ x₃).

**ASK:** Does any assignment satisfy F? Complete all eight rows so there is no hidden truth-table step.

| x₁ | x₂ | x₃ | x₁ ∨ ¬x₂ | x₂ ∨ x₃ | ¬x₁ ∨ x₃ | F (AND of all 3) |
|---|---|---|---|---|---|---|
| F | F | F | T | F | T | **F** |
| F | F | T | T | T | T | **T** |
| F | T | F | F | T | T | **F** |
| F | T | T | F | T | T | **F** |
| T | F | F | T | F | F | **F** |
| T | F | T | T | T | T | **T** |
| T | T | F | T | T | F | **F** |
| T | T | T | T | T | T | **T** |

**ANSWER: SAT (YES)**. Example certificate: (x₁,x₂,x₃)=(F,F,T). **Verifier:** Substitute those values; all three OR-clauses evaluate TRUE, so their AND is TRUE. You can stop once you have a verified satisfying assignment if the only ask is YES/NO.

### C. Why this is in NP, without overclaiming

A truth assignment has **n bits**, a polynomial-size witness. Given it, evaluating a formula of size m takes time polynomial in **m**. Thus CNF-SAT **belongs to NP**.

Brute force checks at most **2^n** assignments; **this only establishes exponential time for that brute-force strategy**, not that every possible SAT algorithm must be exponential. Cook–Levin establishes SAT's NP-completeness, not the still-unproved P≠NP claim.

**Self-test:** Why is a single FALSE clause enough to make an AND of clauses FALSE? Why does rejecting one assignment not establish UNSAT? What is the difference between an assignment and a formula?

---

## 6.9 Cook–Levin theorem — what was actually taught versus slide detail

**[TAUGHT at OVERVIEW level only: transcript p.11; dedicated PPT p.22.]**

The professor names the **Cook–Levin theorem** and says it supplies the theoretical foundation for NP-completeness. He explicitly does **not** derive a full proof or reduction construction in class.

**Precise theorem statement, consistent with the dedicated slide:** Boolean satisfiability **SAT** is **NP-complete**. Equivalently: (1) SAT is in NP (a satisfying assignment is easy to verify), and (2) every decision problem in NP can be reduced to SAT in polynomial time.

**Important distinction:** This theorem is about **SAT**. One often uses polynomial-time reductions to obtain NP-completeness of restricted variants such as 3-SAT, but those are separate results requiring their own reduction arguments.

**What the slide sketches, not a derivation given in the recording:** Encode a nondeterministic polynomial-time machine computation into a Boolean formula by specifying state, time, tape/content, transition consistency and acceptance. Formula is satisfiable **iff** the machine has an accepting computation. The instructor asks interested students to pursue proofs independently.

**Revision question:** Why do we need both "SAT is in NP" and "every NP problem reduces to SAT" to call SAT NP-complete? **Because NP-complete means both NP membership and NP-hardness.**

---

## 6.10 Polynomial-time reductions — one COMPLETE original graph exercise

**[TAUGHT: Nov 28 transcript pp.11–16; dedicated PPT pp.23–26.]** The professor first gives a loose **multiplication by addition** analogy. This motivates a transformation but is **not** the formal proof of the graph reduction; use the complete graph example below for the actual exam question.

### A. Understand the question and the reduction direction

**PROBLEM A — CLIQUE (decision):** Given an **undirected** graph G and integer k, does there exist a set of at least k vertices in which **every pair is directly connected**?

**PROBLEM B — INDEPENDENT SET (decision):** Given an undirected graph H and integer k, does there exist a set of at least k vertices in which **no two vertices are directly connected**?

**TASK:** Convert an instance **(G,k)** of CLIQUE into **(G',k)** of INDEPENDENT SET, in polynomial time, such that the two answers are **the same**.

**Mathematical definition:** A polynomial-time many-one reduction A ≤ₚ B is a polynomial-time computable transformation f with **x is YES for A iff f(x) is YES for B**.

The direction **A ≤ₚ B** means "if B is easy to solve, A is easy to solve too." To prove **B is NP-hard**, begin with a known NP-hard A and show **A ≤ₚ B**, not the reverse.

### B. Original slide GIVEN graph (PPT p.24)

Vertices **V={A,B,C,D}** and undirected edges:

- **E={AB,AC,BC,BD}** (unordered edge endpoints).
- **k=3**.
- **ASK:** Does G contain a clique of size at least 3?

**SOLUTION:** The set **{A,B,C}** is a clique: AB, AC and BC **all** exist. Hence original CLIQUE instance is **YES**.

**Check what is NOT a clique:** {A,B,D} does not work because A–D is missing.

### C. Transformation — build the complement graph G'

The **complement graph** has **exactly the same vertices**, and contains an edge between two *different* vertices **iff that edge is missing from G**.

There are **4×3/2=6** possible undirected pairs: AB, AC, AD, BC, BD, CD.

| Pair | Edge in original G? | Edge in complement G'? |
|---|---|---|
| AB | Yes | **No** |
| AC | Yes | **No** |
| AD | No | **Yes** |
| BC | Yes | **No** |
| BD | Yes | **No** |
| CD | No | **Yes** |

**Therefore: V'={A,B,C,D}, E'={AD,CD}.** Keep k=3.

### D. NEW decision question and full verification

**QUESTION in G':** Is there an independent set containing at least **3** vertices?

**CANDIDATE {A,B,C}:** A–B missing in G', A–C missing in G', B–C missing in G'. Since **no pair within the set has an edge**, it is an **independent set of size 3**. Hence transformed INDEPENDENT-SET instance is **YES**.

**This is the expected pair of answers:** G CLIQUE answer **YES** ↔ G' INDEPENDENT SET answer **YES**.

### E. Explain why the transformation always works, not just in this one diagram

Take any candidate set S of vertices:
- S is a clique in G **iff** every two distinct vertices of S have an edge in G.
- By definition of complement, that is true **iff** no two distinct vertices of S have an edge in G'.
- Therefore **S is a clique in G iff S is independent in G'**.

This equivalence proves the reduction preserves **both YES and NO** cases for *every input graph*, not just this four-vertex example.

The complement can be constructed by considering all **O(V²)** distinct vertex pairs, so the transformation is **polynomial time**. That is the professor's stated time bound.

**Slide/transcript correction:** The professor explicitly corrects a spoken/printed reference to "vertex cover" at transcript p.15. **This example reduces CLIQUE to INDEPENDENT SET, NOT to vertex cover.** Vertex cover is a separate graph problem and reduction.

### F. What to show in an exam

1. State the two YES/NO decision problems **and k**.
2. Write original V and E completely.
3. Verify original clique {A,B,C}.
4. Enumerate missing edges to construct G' (AD, CD).
5. Verify {A,B,C} independent in G'.
6. State **iff equivalence for all graphs**, not just an observed shared YES.
7. Prove complement creation is O(V²).
8. State the direction **CLIQUE ≤ₚ INDEPENDENT SET**.

---

## 6.11 NP-hard, NP-complete and P versus NP — definition-level class coverage

**[TAUGHT AT OVERVIEW LEVEL: Nov 28 transcript pp.16–17; dedicated PPT pp.27–29.]** The professor says explicitly that he is only giving definitions and hints, **not** complete NP-hardness proofs, and closes Chapter 6.

### A. Definitions and the logical distinction

**NP-hard:** A decision/search/optimization problem H is NP-hard if **every problem L in NP** has a polynomial-time reduction to H (under the appropriate reduction notion). An NP-hard problem **need not itself be in NP** and **need not even be a decision problem**.

**NP-complete:** A **decision problem** C is NP-complete if **both** of the following hold:
- **C ∈ NP** (its YES certificates are polynomial-time verifiable).
- **C is NP-hard** (every NP problem reduces to C in polynomial time).

**P:** Polynomial-time solvable YES/NO decision problems.

**NP:** Polynomial-time verifiable YES/NO decision problems; **P ⊆ NP**.

**Still unknown:** Is **P = NP**? The lecture raises the question; it does **not** supply a resolution.

### B. What the lecturer means when mentioning a single NP-complete solver

**Correct precise statement:** If **any NP-complete problem** has a deterministic polynomial-time algorithm, then **P = NP**, because every NP problem reduces to that NP-complete problem in polynomial time.

**Do NOT replace "NP-complete" with "any NP problem".** Some problems in NP, such as array membership, are already in P. Solving *one arbitrary NP problem* quickly does **not** prove P=NP. The end-of-lecture wording could otherwise be misunderstood.

**Reduction direction warning:** To prove a new problem **B** is NP-hard using a known NP-hard problem **A**, show **A ≤ₚ B**. Merely reducing B **to** a known hard A does not show B is hard.

### C. Tiny classification questions

| Statement | Correct? | Why? |
|---|---|---|
| Every problem in P is in NP | **Yes** | Solver can serve as verifier |
| Every NP problem is NP-hard | **No** | NP includes tractable P problems |
| Every NP-complete problem is in NP | **Yes** | Part of definition |
| NP-hard always implies NP-complete | **No** | NP membership is additionally required |
| An NP-complete algorithm in P implies P=NP | **Yes** | By reductions of all NP problems to it |
| One rejected certificate proves the instance is NO | **No** | Other witnesses may exist |
| A 2^n brute-force solver proves P≠NP | **No** | Only shows one algorithm's cost |
| The professor proved the Cook–Levin theorem in class | **No** | Overview only |

---

## 6.12 November 28 session completion and exam coverage

**[TRANSCRIPT pp.16–18.]** Professor Jay Dave explicitly states that **Chapter 6 is finished**, that this was an **overview/future-direction chapter**, and that deeper work on NP-hardness/NP-completeness is optional for interested students. He invites doubts rather than performing the full proofs.

**Exam coverage:** When students ask for focus chapters or question weightage, the professor says **Chapters 1 through 6** must be prepared. He does not disclose an allocation or number of questions for individual chapters, referring students to the official course handout for assessment weightage. The transcript also mentions "**40%, 80 marks**" in passing; **do not infer a specific exam paper structure from that line without checking the course handout**.

### Updated topic ledger — explicit classroom status

| Chapter 6 topic | PPT location | Transcript coverage |
|---|---|---|
| Polynomial-time functions; decision vs computational problems | pp.4–5 | Nov 27, revised Nov 28 |
| Deterministic algorithm; solving, verifying and certificates | pp.6–11 | Nov 27 and Nov 28 |
| P and NP; examples and differences | pp.12–19 | Nov 27 and Nov 28 |
| CNF-SAT truth assignments; 2^n possibilities | pp.20–21 | **Nov 28 taught**; Boolean evaluation and verification |
| Cook–Levin theorem | p.22 | **Nov 28 overview only**, no proof |
| Polynomial-time reductions: CLIQUE to INDEPENDENT SET | pp.23–26 | **Nov 28 worked completely** |
| NP-hard / NP-complete / P versus NP | pp.27–29 | **Nov 28 definitions and hints only** |
| Vertex cover, subset sum, approximation, backtracking and branch-and-bound | Listed on p.3 outline | **Not developed in this recording**; do not present as worked lecture topics |

### Full exam questions with short checked answers

**Q1.** Why is P ⊆ NP? — Any polynomial-time solver can be run by a verifier.

**Q2.** Difference between a NO-instance and a rejected certificate? — NO means no witness exists; rejected means only one proposed witness failed.

**Q3.** How many Boolean assignments for three variables? — **8 = 2³**.

**Q4.** Define a CNF formula. — An AND of OR-clauses, each consisting of literals.

**Q5.** Why is SAT in NP? — A proposed variable assignment can be checked against the formula in polynomial time.

**Q6.** State Cook–Levin. — Boolean SAT is NP-complete.

**Q7.** Graph G has V={A,B,C,D}, E={AB,AC,BC,BD}. What is complement G'? — Same V, edges **{AD,CD}**.

**Q8.** Why is {A,B,C} a clique in G? — AB, AC, BC all occur.

**Q9.** Why is {A,B,C} independent in G'? — No pair among them is adjacent.

**Q10.** What is reduction running time and direction? — CLIQUE ≤ₚ INDEPENDENT SET, construct complement in **O(V²)**.

**Q11.** What additional fact makes an NP-hard problem NP-complete? — **Membership in NP**.

**Q12.** If a deterministic polynomial-time solver is found for one NP-complete decision problem, what follows? — **P=NP**.

**Q13.** Does class NP mean no polynomial-time solution can exist? — **No**; P is a subset of NP.

**Q14.** Are all slide outline topics guaranteed to be tested? — The professor says the syllabus covers **Chapters 1–6**, but does not specify chapter-level questions or importance.

**Study order for the final examination:** Re-read §§6.5–6.7 (P/NP/certificates) → §6.8 (CNF truth table) → §6.9 (theorem's meaning) → §6.10 (graph reduction) → §6.11 (definitions). Attempt Q1–Q14 from memory; confirm original source terminology and any grading rules against the handout.

**Source-integrity rule:** Source statements, explanatory supplements, and mathematical corrections are separated on purpose. The exact Boolean formula spoken in the transcript is not reconstructed from transcription noise. No additional Chapter 6 worked examples were claimed to have been performed by the professor.

