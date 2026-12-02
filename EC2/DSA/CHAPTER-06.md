# Chapter 6 — Complexity Classes (Master Guide)

**Sources:** 27 November 2026 lecture transcript (especially pp.21–26); separate 30-page **Chapter-6_To be uploaded.pdf** generated 28 November; consolidated DSA slides pp.591 onwards. **Teaching boundary:** the professor reached definitions of polynomial time, decision problems, P and NP; CNF-SAT, reductions, NP-hard and NP-complete are in the new slides but NOT yet taught in this recording.

## 6.1 What is the new question?

Earlier chapters asked how long an individual algorithm takes: O(1), O(log n), O(n), O(n log n), O(n²), O(2ⁿ), O(n!). Chapter 6 asks **which YES/NO decision problems can be solved efficiently**, and which proposed YES answers can at least be **verified efficiently**.

Read in this order: classroom complexity examples → polynomial time → decision problems → deterministic algorithms → **P** → certificates and **NP** → later slide topics (marked not yet taught).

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

## 6.7 Separate slide scope versus actually taught material

The professor stops the Nov 27 recording just after P/NP introduction. The updated 30-page **Chapter 6 PDF** contains additional topics, but they must NOT be described as having been taught in that recording.

| Topic | Dedicated slide pages | Status on Nov 27 |
|---|---:|---|
| Polynomial time, computational/decision problems, deterministic, P, NP, certificate examples | 4–19 | **Discussed in class** |
| CNF-SAT and satisfiability | 20–21 | PPT reference; **not yet taught** |
| Cook–Levin theorem | 22 | PPT reference; **not yet taught** |
| Polynomial reductions; Clique → Independent Set | 23–26 | PPT reference; **not yet taught** |
| NP-hard, NP-complete, P vs NP diagrams | 27–29 | PPT reference; **not yet taught** |
| Approximation, backtracking, branch-and-bound | Outline p.3, not developed in the 30-page PDF | Await later lecture/expanded slides |

**Source note:** The full consolidated PDF contains Chapter 5 around pp.497–590 and Chapter 6 starting p.591. Its chapter pages are generated on Nov 27 and Nov 28 respectively; it is a stronger source for the Nov 27 lecture than the earlier 95-page standalone Chapter 5 export.

## Revision questions, with answers in the chapters above

1. Give an O(1) algorithm and an O(n) algorithm; justify each.
2. Is O(n log n) a polynomial-time bound? Explain.
3. Convert “find the maximum knapsack value” into a YES/NO decision.
4. Define a deterministic algorithm.
5. Define P using both a formal and a plain-language description.
6. Define an NP YES certificate and show verification.
7. Is NP “not polynomial”? Why not?
8. Why does rejecting a single witness not prove NO?
9. Explain why P ⊆ NP without assuming P=NP.
10. Identify which slide-only topics are not yet taught in the Nov 27 transcript.

**Repository rule:** Keep future Chapter 6 lectures in this same master file. Always present full question, given values, what is being asked, source algorithm, complete solution and verification before a review quiz.
