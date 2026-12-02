# Chapter 5 — Algorithm Design Techniques: Greedy and Divide & Conquer

> **Self-contained master guide covering the October 31, November 14 and November 21, 2026 lectures.** Start here even without the recording. Each worked question includes the **full givens**, exact task, selection rule, step-by-step reasoning, final answer and verification. Source labels distinguish the professor's explanation from extra teaching material.

## Sources and boundaries — read before the examples

- **[SOURCE: SLIDE]** Uploaded **Chapter 5: Algorithm Design Techniques** PDF, **95 pages**, generated **21 November 2026**. Numbers and original question data are verified from the actual slide images when they appear in this guide. Source references such as "slide 18" mean **PDF page number**.
- **[SOURCE: LECTURE 04]** **31 October 2026** recording (1h 55m 32s): greedy, 0/1 and fractional knapsack, MST, Kruskal and Prim.
- **[SOURCE: LECTURE 05]** **14 November 2026** recording (2h 1m 31s): Dijkstra, task scheduling, divide-and-conquer, recursive integer multiplication, merge sort, and an **introductory quicksort walkthrough**. The professor says the quicksort discussion continues next lecture.
- **[UPDATED SOURCE]** The newly supplied **95-page November 21 PDF** now includes the missing task scheduling, multiplication, merge sort, QuickSort, matrix-chain, Bellman–Ford and 0/1 knapsack algorithms. Earlier source gaps have been resolved where exact slides are now available. Some slide pseudocode contains inconsistencies; those are marked rather than copied as working code.
- **[ADDITIONAL EXPLANATION]** Proofs, code variants, exhaustive-optimum checks and some full worked examples are added to make this guide self-contained; these are distinguished from lecturer-provided datasets.
- **[LATEST LECTURE — November 21]** QuickSort with its full nine-element in-class partition dry run, dynamic programming via Fibonacci and 0/1 knapsack, and Bellman–Ford. The refreshed PPT also introduces matrix-chain and Floyd–Warshall as slide-supported study material, but those were **not explained in depth in the November 21 transcript**.

- **[SOURCE: LECTURE 06]** **21 November 2026** recording (1h 55m 1s): QuickSort last-pivot trace, DP Fibonacci, 0/1 knapsack table and backtracking, Bellman–Ford edge relaxation and negative-cycle checking. The PPT adds more algorithms than the transcript covers; their teaching status is individually marked.
## Chapter map — read in order

1. **5.1–5.3:** Algorithm design, greedy strategies, original 0/1 and fractional knapsack
2. **5.4–5.7:** Minimum spanning trees; exact Kruskal and Prim algorithms
3. **5.8–5.9:** Shortest paths with Dijkstra and complete task scheduling
4. **5.10–5.12:** Divide and conquer, IntegerMultiply, and merge sort
5. **5.13:** QuickSort — the original November 21 class's pivot-13 walkthrough
6. **5.14–5.16:** Dynamic programming, Fibonacci, 0/1 knapsack DP and Bellman–Ford
7. **5.17–5.19:** Matrix-chain, Floyd–Warshall, and original expanded PPT algorithms (slide-only extensions labeled)
8. **5.20:** Exam revision and source-correction ledger

---

## 5.1 Optimization and algorithm design

### Question 1 — What makes an optimization problem different?

Imagine selecting items for a bag with limited carrying weight. You could choose several valid combinations. The question isn't merely “can I fill it?”; the task is **choose a feasible combination that achieves the highest total value**.

An **optimization problem** specifies:
- **Candidates:** available items, graph edges, routes or decisions.
- **Constraints:** bag capacity, connectivity, avoiding cycles, budgets, etc.
- **Objective function:** a numerical quantity to **maximize** (profit, value) or **minimize** (distance, total cost).
- **Feasible solution:** satisfies all constraints.
- **Optimal solution:** the feasible solution with the best objective value.

**[LECTURE]** Professor's intuitive examples include maximizing profit/marks, minimizing travel distance or execution cost and choosing items for a capacity-limited bag.

**Subtlety for exams:** Being *correct/feasible* and being *optimal* are separate. A feasible route from A to D may be longer than the shortest route. A greedy algorithm can produce a feasible answer without necessarily producing the globally optimal value.

### Three design paradigms (the professor's overview)

| Paradigm | How it works | Helpful mental image |
|---|---|---|
| **Greedy** | Make the best locally available decision according to a fixed rule, usually committing to it | Choose the next promising item/edge |
| **Divide and conquer** | Split problem into smaller subproblems, solve and combine results | Merge sort |
| **Dynamic programming (DP)** | Identify overlapping subproblems and reuse saved results | Store solutions in a table/memo |

**[ADDITIONAL EXPLANATION]** These methods aren't mutually exclusive labels for every algorithm. Some problems can be solved using different methods; the trade-offs and correctness arguments vary. **Only greedy was developed in depth in this lecture.**

---

## 5.2 The greedy approach

### What does “local best” actually mean?

A **local greedy choice** means “best according to my selected criterion *at this step*,” e.g., lowest outgoing edge weight from the current frontier, highest item value, or highest value per unit weight. It need not be the best *entire solution*.

A **global optimum** considers the total objective over complete feasible solutions. The professor repeatedly contrasts choosing the immediately smaller next edge with comparing entire route costs.

### Question 2 — Does choosing the cheapest next road always give the shortest route?

**Given graph [ADDITIONAL EXPLANATION: complete independent illustration of professor's A/B/C/D idea]:**

| Directed edge | Distance |
|---|---:|
| A→B | 2 |
| A→C | 4 |
| B→D | 10 |
| C→D | 1 |

**Ask:** Starting at A, choose the cheapest immediate outgoing road. What path results, and is it globally shortest?

**Solution:**
1. At A, greedy chooses **A→B (2)** over A→C (4).
2. From B the only route is B→D (10).
3. Total greedy distance = **2+10=12**.
4. Consider the alternative A→C→D: **4+1=5**.
5. **Answer:** Locally cheap choice gives **12**, while global shortest among shown paths is **5**.

**Lesson:** A locally best edge is not proof of a globally shortest path. The professor uses this principle to introduce the greedy method; **this particular full edge table is an independent teaching example**, not copied from a Chapter 5 slide.

### Is greedy “always faster”?

**[LECTURE]** The professor describes greedy as attractive for relatively quick solutions. **[ADDITIONAL PRECISION]** It is **not a theorem** that every greedy implementation is faster than every alternative. Sorting candidates may cost O(n log n), and a greedy heuristic can be fast yet suboptimal. Conversely, some greedy algorithms are **provably optimal**, including fractional knapsack (with value/weight ordering), Kruskal and Prim on their stated assumptions. The proof of optimality depends on the **problem structure and selection rule**.

### Generic greedy template

~~~text
GREEDY(candidates):
    solution = empty
    while solution is not complete and candidates remain:
        c = CHOOSE_BEST(candidates)       # problem-specific greedy rule
        remove c from candidates
        if FEASIBLE(solution,c):
            add c to solution
    return solution
~~~

**Which pieces change?** CHOOSE_BEST chooses value, ratio, low weight or edge; FEASIBLE tests capacity or whether a graph edge causes a cycle; COMPLETE checks whether enough items/vertices have been selected.

**Two ideas needed for a proof of optimality [ADDITIONAL EXPLANATION]:**
1. **Greedy-choice property:** some optimal solution can be made to include the greedy first choice without worsening its objective.
2. **Optimal substructure:** after that choice, a remaining optimal subproblem remains.

A small example where greedy fails is sufficient to disprove “greedy always works” for a given strategy.

---

## 5.3 Knapsack: two different problems

### The exact ask

You receive **n items**, item i has weight w[i] and value v[i], and the knapsack has weight capacity **W**. You seek the largest total value without exceeding W.

**0/1 knapsack:** each item is either taken completely (x[i]=1) or skipped (x[i]=0). You cannot break a laptop or phone in half.

**Fractional knapsack:** you can select any fraction 0<=x[i]<=1. Think of divisible grain or bulk material with value proportional to amount.

Mathematically both maximize **sum(v[i]×x[i])**, subject to **sum(w[i]×x[i])<=W**, but their allowed choices differ. That difference changes which algorithm is optimal.

### Three local selection rules [LECTURE]

1. **Highest absolute value first:** sort items descending by v.
2. **Highest value-to-weight ratio first:** sort descending by v/w (value per kg).
3. **Lowest weight first:** sort ascending by w.

Once a rule is chosen, apply it consistently to the remaining candidates; don't combine outcomes from three different rules and pretend that was one greedy algorithm.

### PPT algorithm reference — use these for exams (PDF pp. 15–17, 21–23)

The slides provide *three selection criteria* for each knapsack type. To avoid learning a different algorithm for every table, keep the same PPT loop and change **only the sorting order**. This is a faithful consolidation of its repeated steps, not a new competing algorithm.

**0/1 Knapsack — PPT operation order:**

~~~text
Greedy_01_Knapsack(w, v, n, W)
1. Sort items in the order specified by the question:
       decreasing VALUE (slide 15), OR
       decreasing VALUE/WEIGHT ratio (slide 16), OR
       increasing WEIGHT (slide 17 title/example).
2. remainingCapacity = W
   totalWeight = 0; totalValue = 0; selectedItems = {}
3. For each item i in the sorted order:
       If w[i] <= remainingCapacity:
           Select item i completely.
           Add i to selectedItems.
           remainingCapacity -= w[i]
           totalWeight += w[i]
           totalValue += v[i]
       Else: reject/skip this whole item and try next.
4. Return selectedItems, totalWeight, totalValue.
~~~

**IMPORTANT slide 17 discrepancy:** Its heading says *increasing* weight (lightest first), but its step 1 mistakenly says *decreasing*. Its worked example on slide 20 uses **increasing**, so this guide flags the wording rather than silently copying an inconsistent procedure.

**Fractional Knapsack — PPT operation order:**

~~~text
Greedy_Fractional_Knapsack(w, v, n, W)
1. Sort items in the order specified by the question:
       decreasing VALUE (slide 21), OR
       decreasing VALUE/WEIGHT ratio (slide 22), OR
       increasing WEIGHT (slide 23).
2. remainingCapacity = W
   totalWeight = 0; totalValue = 0; selectedItems = {}
3. For each item i in the sorted order:
       If w[i] <= remainingCapacity:
           Select the COMPLETE item i.
           remainingCapacity -= w[i]
           totalWeight += w[i]
           totalValue += v[i]
       Else:
           fraction = remainingCapacity / w[i]
           Select that FRACTION of item i.
           totalWeight += remainingCapacity
           totalValue += fraction * v[i]
           Break
4. Return selectedItems, totalWeight, totalValue.
~~~

**Why does fractional mode BREAK while 0/1 does not?** Fractional mode can fill **all remaining capacity** by taking part of the first oversized item (assuming positive weights). In 0/1 mode it must *skip* the oversized item and continue because a smaller later item might still fit.

**Which sorting rule is guaranteed optimal?** Only decreasing **value/weight** for the classical fractional problem. For 0/1, none of these three greedy rules is guaranteed optimal on every input. A slide phrase “maximum value obtained” describes the greedy output, not a proof it is the global optimum.

---

### Source question A — All three greedy 0/1 knapsack strategies from slides 18–20

**[SOURCE: SLIDES 18–20; LECTURE 04]** This is now the professor's **exact original data**, not an independent replacement.

**QUESTION / GIVEN:** A knapsack has capacity **W=10 kg**. Each item must be taken **whole** or **not at all**. Compare three greedy strategies: highest value, highest value/weight ratio, and lowest weight. State the selected items, weight, value and unused capacity for *each* strategy.

| Item | Weight (kg) | Value (₹) | Value per kg |
|---|---:|---:|---:|
| A | 5 | 30 | 6.00 |
| B | 4 | 20 | 5.00 |
| C | 6 | 24 | 4.00 |
| D | 3 | 17 | 5.67 |

**Strategy 1 — decreasing absolute value (A,C,B,D)**

| Candidate | Fits? | Action | Weight used | Total value |
|---|---|---|---:|---:|
| A (5,30) | Yes | Select A | 5 | 30 |
| C (6,24) | No — only 5 capacity left | Skip | 5 | 30 |
| B (4,20) | Yes — 4≤5 | Select B | 9 | 50 |
| D (3,17) | No — only 1 left | Skip | 9 | 50 |

**Answer:** {A,B}, **9 kg**, value **₹50**, unused capacity **1 kg**.

**Strategy 2 — decreasing value/weight (A,D,B,C)**

- Select A: weight 5, value 30, remaining 5.
- Select D: weight 3, value +17, remaining 2.
- B weighs 4 and C weighs 6, so neither fits; skip both.
- **Answer:** {A,D}, **8 kg**, value **₹47**, unused **2 kg**.

**Strategy 3 — increasing weight (D,B,A,C)**

- Select D: weight 3, value 17, remaining 7.
- Select B: weight 4, value +20, remaining 3.
- A weighs 5 and C weighs 6, so both are rejected.
- **Answer:** {D,B}, **7 kg**, value **₹37**, unused **3 kg**.

**Verification:** All results respect W=10. Exhaustive feasible comparisons include A+B=₹50, A+D=₹47, B+C=₹44, C+D=₹41, B+D=₹37. No triple fits, and each single item has value <₹50. **For this particular table the true 0/1 optimum is ₹50 (A+B).** That doesn't establish that the highest-value greedy rule always succeeds on other inputs.

**Slide correction:** PDF p.17's *headline* says sort by **increasing** weight but its pseudocode step 1 mistakenly says **decreasing**. The illustrated answer on p.20 and the professor's explanation clearly follow **increasing weight**; use that for strategy 3.

### Source question B — All three fractional knapsack strategies from slides 24–26

**[SOURCE: SLIDES 24–26; LECTURE 04]** Use the **same item table** and capacity W=10 kg, but now taking fractions of an item is allowed and value is proportional to weight.

**ASK:** Run each ordering strategy. At the first item too large for remaining capacity, take exactly the needed fraction and stop.

**Strategy 1 — decreasing absolute value (A,C,B,D):**
1. Take all A (5 kg, ₹30), remaining capacity 5 kg.
2. C weighs 6 kg. Take **5/6 of C** = 5 kg, worth (5/6)×₹24=**₹20**.
3. Final: A 100%, C **83⅓%**; weight **10 kg**, value **₹50**.

**Strategy 2 — decreasing value/weight ratio (A,D,B,C):**
1. A: 5 kg, ₹30, remaining 5 kg.
2. D: 3 kg, ₹17, remaining 2 kg.
3. B weighs 4 kg; take **2/4 = ½** of B, worth ₹10.
4. Final: A 100%, D 100%, B **50%**; weight **10 kg**, value **₹57**.

**Strategy 3 — increasing weight (D,B,A,C):**
1. D: 3 kg, ₹17, remaining 7 kg.
2. B: 4 kg, ₹20, remaining 3 kg.
3. A weighs 5 kg; take **3/5 = 60%** of A, worth 0.6×₹30=₹18.
4. Final: D 100%, B 100%, A **60%**; weight **10 kg**, value **₹55**.

**Compare and verify:** ₹50 versus **₹57** versus ₹55. Only **descending value/weight ratio** is guaranteed optimal for classical fractional knapsack, under the linear-value/divisibility assumptions. Its ₹57 is the true optimum for this table, not merely the best of these three guesses.

### Source question C — Important error in slide 13's four-item 0/1 illustration

**[SOURCE: SLIDE 13; INDEPENDENT MATHEMATICAL CHECK]** This is a **different dataset** from the professor's 10 kg table, so never mix the answers.

**Given:** Capacity **W=50** and items:

| Item | Weight | Value |
|---|---:|---:|
| 1 | 10 | 60 |
| 2 | 20 | 100 |
| 3 | 30 | 120 |
| 4 | 40 | 180 |

The slide explicitly labels **items 1+2** (weight 30, value **160**) as an "optimal solution." **That label is incorrect**. Check the alternative **items 1+4**: weight 10+40=**50**, value 60+180=**240**, feasible and strictly better than 160. Items 2+3 give 220, also better than 160.

Check all feasible two-item combinations: 1+2=160 (weight30), 1+3=180 (40), 1+4=**240** (50), 2+3=220 (50); pairs 2+4 or 3+4 exceed 50. No combination of three or more items fits within 50. Therefore **the true 0/1 optimum is 240, taking items 1 and 4**.

The **fractional** slide example takes item 1 (60), item 2 (100), and half of item 4 (90), for **250**. That fractional result *is* correct and is greater than the 0/1 optimum of 240. This provides a useful exam check: permitting fractions cannot make the optimum smaller.

**Source-integrity rule:** We preserve the professor's original numbers and identify the inconsistency; we never silently repeat “160 is optimum.”

### Additional question 3 — Independent 0/1 counterexample for transfer of understanding

**Given [ADDITIONAL EXPLANATION, independent complete dataset]:**

| Item | Weight | Value | Value / weight |
|---|---:|---:|---:|
| A | 10 | 60 | 6 |
| B | 20 | 100 | 5 |
| C | 30 | 120 | 4 |

Capacity **W=50**. In **0/1** mode each item is whole or skipped.

**What to find:** For each rule, in that rule's sorted order, pick each whole item only if it fits. Compare resulting value with the true optimum.

| Rule | Order | Feasible chosen set | Weight | Value |
|---|---|---|---:|---:|
| Highest value | C (120), B (100), A (60) | C + B | 30+20=50 | **220** |
| Highest ratio | A (6), B (5), C (4) | A + B; C doesn't fit | 10+20=30 | **160** |
| Lowest weight | A (10), B (20), C (30) | A + B; C doesn't fit | 30 | **160** |

**Verify true 0/1 optimum:** The possible combinations are:
- Empty 0; A=60; B=100; C=120;
- A+B has weight 30, value 160;
- A+C has weight 40, value 180;
- B+C has weight 50, value **220**;
- A+B+C has weight 60, **infeasible**.

Thus **optimal value =220** using B+C. Here, highest-value-first happens to reach it, **but that doesn't prove it is always optimal**. The ratio and lowest-weight rules both fail on this dataset.

**Another counterexample [ADDITIONAL EXPLANATION]:** W=10; items X(weight 9,value 90), Y(weight 5,value 60), Z(weight 5,value 60). Highest-value-first takes X for 90, but Y+Z fits and gives **120**. Hence **highest absolute value** is not a generally correct 0/1 algorithm.

~~~text
GREEDY_01_KNAPSACK(items,W,criterion):
    sort items by criterion
    totalValue = 0; remaining = W; chosen = []
    for item in items:
        if item.weight <= remaining:
            chosen.append(item)
            remaining -= item.weight
            totalValue += item.value
    return chosen,totalValue
~~~

This runs in **O(n log n)** for comparison sorting plus O(n) selection. It gives a *feasible greedy candidate*, **not a guaranteed optimal solution** for general 0/1 knapsack. A dynamic-programming optimum is a later, distinct topic; don't label that DP algorithm as taught in this lecture.

### Additional question 4 — Independent fractional dataset

**Given:** Same A(10,60), B(20,100), C(30,120), capacity W=50, but **fractions are allowed**.

**Ask:** Which greedy rule is provably optimal, and how many units of each item should be taken?

**Optimal rule: highest value/weight ratio first.**

1. Choose A completely: weight 10, value 60; remaining capacity 40.
2. Choose B completely: additional weight 20, value 100; remaining capacity 20.
3. C weighs 30, so take **20/30 = 2/3** of C. Value contribution = 120×(2/3)=**80**.
4. Total weight=10+20+20=**50**; total value=60+100+80=**240**.

**Answer:** **A 100%, B 100%, C 66⅔%**, value **240**.

**Why this rule is optimal [ADDITIONAL EXPLANATION — exchange argument]:** If a fractional solution gives positive weight to a lower-ratio item while leaving some higher-ratio item unselected, move a small amount of weight from the lower-ratio item to the higher-ratio item. Total weight stays the same and value increases (or stays equal on a tie). Repeating this yields an optimal solution ordered by descending ratio.

~~~text
FRACTIONAL_KNAPSACK(items,W):
    sort items by (value/weight) descending
    remaining = W; value = 0; fractions = {}
    for item in items:
        if remaining == 0: break
        takeWeight = min(item.weight,remaining)
        fraction = takeWeight / item.weight
        fractions[item] = fraction
        value += fraction * item.value
        remaining -= takeWeight
    return fractions,value
~~~

**Assumptions:** Positive weights; values proportional to fractions; no fixed setup costs or minimum indivisible unit. Sorting is O(n log n), selection O(n). Greedy by largest *absolute* value or smallest *weight* need not yield optimum, even when fractions are allowed.

**Source alignment:** The professor demonstrates three rules for both 0/1 and fractional knapsack. His original **W=10** item table and all six results are now reproduced and checked above in Source Questions A and B using **PDF pp. 18–26**. This three-item 50-unit example remains a separate, explicitly independent illustration.

---

## 5.4 Minimum Spanning Tree (MST): connect everything cheaply

### Prerequisite: what is a tree in graph theory?

An **undirected graph** has vertices and edges; edges may have weights (costs, lengths). A **tree** is a **connected, acyclic** undirected graph. “Acyclic” means it contains **no cycle**. An undirected tree with V vertices always has exactly **V−1 edges**.

**[Source correction]** The auto-transcript briefly renders the definition as “cyclic connected graph,” but the professor *explicitly corrects himself* and repeatedly explains there must be **no cycles**. We use the mathematically correct **connected, acyclic** definition.

### Exact MST question

**Given:** A connected, undirected, weighted graph G=(V,E).

**Find:** A subset of **V−1** edges that connects **all vertices**, contains **no cycle**, and has the **smallest possible sum of edge weights**.

Real applications from lecture: connecting buildings with cable, road segments, water pipelines or electrical infrastructure. **Caution:** Real networks impose engineering constraints not captured by a simple MST, so these are mathematical cost-model analogies.

**Why isn't MST a shortest path?** MST minimizes the **total cost of the tree** that spans all vertices, not the distance between a particular A and D. **Dijkstra, taught on November 14 and explained in §5.8**, addresses a different shortest-path objective.

---

## 5.5 Kruskal's algorithm — choose globally cheapest safe edges

### Algorithm in plain language

1. Begin with **every vertex in its own component**; no selected edges.
2. Sort all edges **in increasing weight order**.
3. Take next cheapest edge (u,v).
4. If u and v lie in **different components**, add the edge and merge the components; this cannot create a cycle.
5. If already in the same component, skip the edge because adding it would create a cycle.
6. Stop after selecting **V−1 edges**.

~~~text
KRUSKAL(vertices,weightedEdges):
    mst = []; total = 0
    for vertex in vertices: MAKE_SET(vertex)
    sort weightedEdges by nondecreasing weight
    for (u,v,w) in weightedEdges:
        if FIND(u) != FIND(v):
            mst.append((u,v,w))
            total += w
            UNION(u,v)
            if len(mst) == len(vertices)-1: break
    return mst,total
~~~

**Union–Find / disjoint-set operations [ADDITIONAL EXPLANATION]:**
- MAKE_SET(x): starts a component containing only x.
- FIND(x): returns its component representative.
- UNION(x,y): merges two distinct components.

Using path compression and union-by-rank/size makes these checks very efficient (amortized nearly constant per operation). Sorting normally dominates: **O(E log E)** time, plus union–find overhead.

### Original PPT Kruskal algorithm — PDF page 29

Use the professor's numbered algorithm in this order. This is **the source algorithm**, not a substitute method.

~~~text
Kruskal(G)
1. MST = {}
   totalWeight = 0
2. Sort all edges in increasing order of weight.
3. Make each vertex a separate set.
4. For each edge (u, v, w) in sorted order:
       If u and v belong to different sets:
           Add edge (u, v) to MST
           totalWeight = totalWeight + w
           Merge the sets containing u and v.
5. Stop when MST contains (V - 1) edges.
6. Return MST and totalWeight.
~~~

**How to read step 4:** Two vertices in the same set are **already connected** by chosen edges, so adding an edge between them would create a cycle. This is why the PPT's “different sets” condition is critical. The accepted edges are exactly the steps shown in the worked example below.

### Question 5 — Full Kruskal dry run

**[SOURCE: PDF page 31, Graph 1; Lecture 04]** The uploaded slide verifies all NINE edges and weights below, and the professor's total MST weight 13. **Slide typo:** its label says '8 edges', but the diagram and table contain **9**.

**Given — original Graph 1, verified against slide 31:**

Vertices = **{A,B,C,D,E,F}**.

| Edge | Weight |
|---|---:|
| BE | 1 |
| BC | 2 |
| AD | 3 |
| EF | 3 |
| AB | 4 |
| CF | 4 |
| BF | 5 |
| AE | 7 |
| DE | 8 |

**Ask:** Run Kruskal's algorithm, list all accepted and rejected edges in order, show the final MST and weight. Ties of weight 3 and 4 can be broken in the displayed order.

| Step | Edge | Decision and reason | Selected edges | Components after step |
|---|---|---|---|---|
| 1 | BE=1 | **Accept:** separate B,E | BE | {BE},{A},{C},{D},{F} |
| 2 | BC=2 | **Accept:** C outside BE | BE,BC | {BCE},{A},{D},{F} |
| 3 | AD=3 | **Accept:** A,D separate | BE,BC,AD | {BCE},{AD},{F} |
| 4 | EF=3 | **Accept:** F outside BCE | BE,BC,AD,EF | {BCEF},{AD} |
| 5 | AB=4 | **Accept:** joins AD and BCEF | BE,BC,AD,EF,AB | {ABCDEF} |

**Stop:** 6 vertices require **5 edges**. Sum=1+2+3+3+4=**13**. Any remaining edge between vertices already connected by these five would create a cycle and is excluded.

**Why this is a valid MST:** Each accepted edge was the cheapest remaining edge that linked different components; by the MST cut property, an appropriate cheapest crossing edge is safe (ties can yield different but equally optimal spanning trees). The result is connected, cycle-free, with five edges.

**Verified slide alignment:** These are the actual nine edges of Graph 1 on PDF page 31. The MST weight 13 matches the October 31 recording.

---

## 5.6 Prim's algorithm — grow one tree from a starting vertex

### Algorithm and distinction from Kruskal

Prim begins with one visited vertex and grows **one connected tree**. Every next edge must connect **one visited vertex to one unvisited vertex**; choose the minimum-weight such *crossing edge*.

~~~text
PRIM(G,start):
    visited = {start}
    mst = []; total = 0
    while len(visited) < numberOfVertices(G):
        choose minimum-weight edge (u,v,w)
            with u in visited and v not in visited
        mst.append((u,v,w))
        visited.add(v)
        total += w
    return mst,total
~~~

The pseudocode assumes a **connected, undirected, weighted graph** so a crossing edge always exists until all vertices are visited. With an adjacency list and priority queue, a common bound is **O(E log V)**, depending on the heap implementation.

**Difference from Kruskal:**
- Kruskal examines edges in global weight order and maintains **multiple merging components**.
- Prim maintains **one growing visited component** and picks the cheapest edge crossing out of it.
- Both optimize **total spanning-tree weight**, but tie choices may yield different valid minimum trees.

### Original PPT Prim algorithm — PDF page 30

~~~text
Prim(G, start)
1. MST = {}
   totalWeight = 0
   visited = {start}
2. While MST contains fewer than (V - 1) edges:
       Find the minimum-weight edge (u, v)
       such that:
           u belongs to visited
           v does not belong to visited
       Add edge (u, v) to MST
       Add vertex v to visited
       totalWeight = totalWeight + weight(u, v)
3. Return MST and totalWeight
~~~

**How to read step 2:** The new edge must cross from the **existing visited tree** to an **unvisited** vertex. Prim cannot arbitrarily pick the cheapest edge elsewhere in the graph; that would be Kruskal-like behavior, not Prim's rule. The source code assumes connected undirected weighted G.

### Question 6 — Prim on the same *fully declared* graph

**Given:** Use the exact six-vertex graph in Question 5. Start at **A**. Find the MST using Prim.

**Step-by-step trace:**

| Step | Visited before selection | Crossing-edge candidates (weight) | Select | Visited after |
|---|---|---|---|---|
| Start | {A} | AB4, AD3, AE7 | **AD3** | {A,D} |
| 2 | {A,D} | AB4, AE7, DE8 | **AB4** | {A,B,D} |
| 3 | {A,B,D} | BE1, BC2, BF5, AE7, DE8 | **BE1** | {A,B,D,E} |
| 4 | {A,B,D,E} | BC2, EF3, BF5 | **BC2** | {A,B,C,D,E} |
| 5 | {A,B,C,D,E} | EF3, CF4, BF5 | **EF3** | {A,B,C,D,E,F} |

**Final answer:** MST edges **{AD3, AB4, BE1, BC2, EF3}**, total **3+4+1+2+3=13**, all six vertices connected by five edges and no cycles.

**Critical distinction:** At step 2, you don't choose BE1 yet even though it is cheaper, because neither B nor E is visited. The next edge must **cross the visited/unvisited boundary**. At step 3, BE1 becomes eligible because B has now been visited.

**Verified slide alignment:** This is the professor's original Graph 1 from PDF page 31; the algorithm is on PDF page 30. It matches the narrated visit sequence and reported total of 13.

### Why Kruskal and Prim can yield different trees but the same optimum

If several edges tie for minimum weight, different safe choices can produce different sets of edges. **The minimum total weight is the same** for a fixed input graph, because both are correct MST algorithms. In this independent dataset they select the **same five edges**, only in a different order.

**Lecture boundary:** On October 31 the professor deferred Dijkstra until the next class; it **was subsequently taught on November 14** and is now fully explained in §5.8. Shortest-path and MST questions must still not be confused.

---

## 5.7 Choosing between the greedy graph algorithms

**Before studying Dijkstra, distinguish what the question asks.**

| Given graph, question asks | Correct target | Algorithm | Result |
|---|---|---|---|
| Connect all cities with minimum **total cable cost** | Minimum spanning tree | **Kruskal or Prim** | V−1 edges connecting all vertices, minimal sum |
| From one city, find **shortest routes to every other city** | Single-source shortest paths | **Dijkstra** for nonnegative weights | Distances plus parent paths |

**A quick counterexample:** A tree built by MST may route A→F along several edges even if the original graph has a direct, cheaper A→F edge. An MST's global total-edge minimum does not imply all source-to-destination paths in that tree are shortest. Likewise, a shortest-path tree need not minimize the total sum of its selected edges.

**Question to answer before every graph exercise:** Are you minimizing the *network installation cost* or the *travel distance from a source*? Choose the algorithm only after answering that.

---

## 5.8 Dijkstra — fully self-contained lesson (November 14)

**Sources:** November 14 transcript and Chapter 5 PDF pp. 32–35. The PDF **p.34 algorithm** is reproduced below with its **step order and identifiers unchanged**; the whitespace is normalized. The professor's classroom example and the slide-35 graph are **different datasets**.

### 5.8.1 The question before the calculation

**GIVEN:** A weighted graph G=(V,E) and a source vertex **s** (the starting city). **FIND:** the *minimum total distance* from s to every reachable vertex, **and the route to each one**.

| Name | Meaning | Example |
|---|---|---|
| weight(C,B) | Cost of **one edge** from C to B | 1 |
| distance[C] | Current **total** source A → C cost | 2 |
| candidate distance[B] via C | Total A → C → B cost | 2+1=**3** |

A Dijkstra iteration compares **the current total distance to a destination** against **distance[u] + weight(u,v)**. It never compares merely one edge weight to another. A prerequisite not explicitly written on p.34 is **nonnegative edge weights**. For unreachable vertices, distance remains infinity.

### 5.8.2 Professor's PPT algorithm: preserve exactly the procedure

**[PPT p.34 — same numbered steps, variables and operation sequence]**

~~~text
Dijkstra(G, s)
1. For each vertex v in V:
       distance[v] = INFINITY
       visited[v] = FALSE
       parent[v] = NULL
2. distance[s] = 0
3. Repeat until all reachable vertices are visited:
       Select an unvisited vertex u
       having the minimum distance[u].
       visited[u] = TRUE
       For each unvisited adjacent vertex v of u:
           If distance[u] + weight(u, v) < distance[v]:
               distance[v] = distance[u] + weight(u, v)
               parent[v] = u
4. Return distance[], parent[]
~~~

**Line-by-line teaching:**

1. We have no paths yet, so each tentative distance is infinity and no node has a parent; nothing has been finalized.
2. Distance from source to itself is 0 (the zero-edge path).
3. Choose the **minimum-distance unvisited** u. Mark it visited, then test a route from s through u to each unvisited neighbor v. If cheaper, replace the recorded distance **and parent** (called **relaxation**). For nonnegative edges a visited u is already finalized.
4. Return distances (costs) and parents (routes). To recover a route, start at a destination and follow its parents back to s, then reverse the order.

**Stopping detail:** If all remaining unvisited distances are infinity, those vertices are unreachable; stop. **Tie detail:** The PPT uses strictly less-than, so an equal-cost candidate keeps the previous parent.

### 5.8.3 Full problem A — Professor's LIVE classroom walkthrough

The transcript supplies the following used links, weights, and updates, but **the complete image of the classroom graph is not in the uploaded PDF**. This is therefore a **fully specified reconstruction from the explicitly spoken links**, not a claimed exact copy of the missing classroom drawing.

**GIVEN:** Undirected, nonnegatively weighted graph with vertices {A,B,C,D,E,F}, source A, and these edges:

| Edge | Weight | Edge | Weight |
|---|---:|---|---:|
| A–B | 4 | A–C | 2 |
| A–D | 5 | B–C | 1 |
| B–E | 3 | C–D | 2 |
| C–E | 4 | C–F | 6 |
| D–F | 5 | E–F | 2 |

**ASK:** Compute the **complete distance array after every visited vertex**, record parent changes, and state the paths from A to all vertices.

**Initialization (PPT steps 1–2):**

| Vertex | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| distance | 0 | ∞ | ∞ | ∞ | ∞ | ∞ |
| visited | F | F | F | F | F | F |
| parent | — | — | — | — | — | — |

**Iteration 1 — choose A (0).** It is the smallest tentative distance. Mark A visited. Check:
- A→B: 0+4=4 is less than infinity → set B=4 and parent B=A.
- A→C: 0+2=2 is less than infinity → set C=2 and parent C=A.
- A→D: 0+5=5 is less than infinity → set D=5 and parent D=A.
- E and F are not directly reachable from A; keep infinity.

**Iteration 2 — choose C (2), the smallest unvisited.**
- C→B: **2+1=3 < 4**, so B improves 4→3; **parent B changes A→C**.
- C→D: **2+2=4 < 5**, so D improves 5→4; parent D=C.
- C→E: **2+4=6 < infinity**, so E=6; parent E=C.
- C→F: **2+6=8 < infinity**, so F=8; parent F=C.
- Skip A, already visited.

**Iteration 3 — choose B (3).** Its only unvisited neighbor is E. Proposed E=3+3=6, but old E=6, so the PPT test **6 < 6** is false. Do **not** change parent E=C.

**Iteration 4 — choose D (4).** Proposed F=4+5=9, worse than 8. Do nothing.

**Iteration 5 — choose E (6).** Proposed F=6+2=8, tied with old 8. Strict less-than is false; parent F remains C.

**Iteration 6 — choose F (8).** No unvisited neighbor remains; done.

**Mandatory dry-run table:** Entries after each completed selection, in vertex order [A,B,C,D,E,F].

| Selected u | Visited after processing | A | B | C | D | E | F |
|---|---|---:|---:|---:|---:|---:|---:|
| Initialize | {} | 0 | ∞ | ∞ | ∞ | ∞ | ∞ |
| A | {A} | 0 | 4 | 2 | 5 | ∞ | ∞ |
| C | {A,C} | 0 | 3 | 2 | 4 | 6 | 8 |
| B | {A,C,B} | 0 | 3 | 2 | 4 | 6 | 8 |
| D | {A,C,B,D} | 0 | 3 | 2 | 4 | 6 | 8 |
| E | {A,C,B,D,E} | 0 | 3 | 2 | 4 | 6 | 8 |
| F | {A,C,B,D,E,F} | 0 | 3 | 2 | 4 | 6 | 8 |

**FINAL ANSWER:**

| Destination | Final distance | Parent-chain backwards | Complete route |
|---|---:|---|---|
| A | 0 | — | A |
| B | 3 | B←C←A | A→C→B (2+1) |
| C | 2 | C←A | A→C |
| D | 4 | D←C←A | A→C→D (2+2) |
| E | 6 | E←C←A | A→C→E (2+4) |
| F | 8 | F←C←A | A→C→F (2+6) |

**Verification:** Every route weight equals its recorded final distance. A→C→B→E is an **equal-cost** way to reach E (2+1+3=6), and A→C→E→F ties at 8. Since the PPT test uses strict less-than, the earlier parent choice is retained.

**Main lesson:** When relaxing C→B, compare **distance[B]=4** with **distance[C]=2 + edgeweight(C,B)=1**. The new path distance is **3**, not edgeweight 1. The professor revisits this confusion several times in the recording.

### 5.8.4 Original slide exercise — PPT pp.35–36

**Correction after inspecting the expanded PPT:** The **shortest-path graph on PDF p.35 is NOT the MST Graph 1 from PDF p.31**. A previous draft accidentally mixed their edge tables. The exact PPT p.35 drawing uses the same six-node classroom graph described in §5.8.3, with weighted **undirected** edges:

| Edge | Weight | Edge | Weight |
|---|---:|---|---:|
| A–B | 4 | A–C | 2 |
| A–D | 5 | B–C | 1 |
| B–E | 3 | C–D | 2 |
| C–E | 4 | C–F | 6 |
| D–F | 5 | E–F | 2 |

**QUESTION (PPT p.35):** Run the professor's p.34 Dijkstra(G,A) algorithm, showing distances, visited flags and parents. **Answer:** See the complete six-iteration table in §5.8.3 immediately above: final distances **[A0,B3,C2,D4,E6,F8]**. One shortest path from A to F is **A→C→F**, cost 2+6=8. Another equal-cost path is A→C→E→F, cost 2+4+2=8.

**PPT p.36 inconsistency:** Its snapshots show the distance to D improved to 4 but still display **parent[D]=A**. A direct A→D edge costs 5, so after improving via A→C→D (2+2=4), **parent[D] must be C**. This guide's §5.8.3 uses the consistent parent result. It also shows tie handling where an unchanged existing parent is valid.

**PPT p.32 introductory figure:** The slide actually highlights **A→C→E→F**, cost **2+4+2=8**. An older draft incorrectly described it as a 16-cost path; that claim is withdrawn. The pictured 8-cost path is consistent with the edges provided.

### 5.8.5 Check your understanding

- **What does infinity mean?** No finite path discovered yet, not an infinite road.
- **Why parents?** To recover actual route instead of only total weight.
- **Why can't a visited node improve later?** Nonnegative edges allow safe finalization; that guarantee fails with negative weights.
- **What if the graph is disconnected?** Unreachable distances stay infinity.
- **What if there are equal-cost routes?** Parent assignments can differ; both routes may be valid.
- **Complexity:** The PPT's scan-based selection costs O(V²+E) (usually O(V²) for a simple graph), plus the input graph and O(V) arrays. Priority-queue implementation is supplementary, not a replacement for PPT pseudocode.

---

## 5.9 Task scheduling — exact PPT problem, all profits now available

**[LECTURE 05 and UPDATED PPT pp.38–41.]** Earlier slides did not show the two rejected tasks' profits; the **November 21 PDF resolves both**. The complete original problem is now reproduced below.

### Question, given data, and what to find

**QUESTION:** Five independent tasks take **exactly one time unit each**. Every task has a *deadline* (latest legal completion slot) and a *profit* earned only if completed on time. Only one task can run per slot. **Find a feasible schedule with the maximum total profit.**

**GIVEN (PPT p.38 and p.41):**

| Task | Deadline | Profit |
|---|---:|---:|
| T1 | 2 | 100 |
| T2 | 1 | 19 |
| T3 | 2 | 27 |
| T4 | 1 | 25 |
| T5 | 3 | 15 |

The maximum deadline is **3**, so create time slots 1,2,3. **Deadline 2 allows either slot 1 or slot 2**; do not confuse deadline with a fixed execution slot.

### Exact PPT algorithm, preserving its steps and identifiers (p.40)

~~~text
TaskScheduling(T, n)
1. Sort all tasks in decreasing order of profit.
2. Find the maximum deadline (maxDeadline).
3. Create an array Schedule[1...maxDeadline].
   Initialize all slots as EMPTY.
4. Initialize totalProfit = 0.
5. For each task T[i] in sorted order:
       For j = min(T[i].deadline, maxDeadline) down to 1:
           If Schedule[j] is EMPTY:
               Schedule[j] = T[i]
               totalProfit = totalProfit + T[i].profit
               Break
6. Display Schedule.
7. Display totalProfit.
End Algorithm
~~~

**Line-by-line:** Step 1 ranks profitable jobs. Steps 2–3 allocate the timeline. Step 5 tries the **latest still-empty slot at or before each deadline**, so it preserves earlier slots for urgent jobs. If none exists, the task is skipped; its profit is not counted.

### Complete classroom dry run

**Sorted profit order:** **T1(100), T3(27), T4(25), T2(19), T5(15)**.

| Step | Task | Slot attempts | Decision | Schedule [slot1,slot2,slot3] | Profit |
|---|---|---|---|---|---:|
| Initial | — | — | All empty | [—,—,—] | 0 |
| 1 | T1 (deadline 2) | Slot 2 empty | Put T1 in slot 2 | [—,T1,—] | 100 |
| 2 | T3 (deadline 2) | Slot 2 occupied → slot 1 empty | Put T3 in slot 1 | [T3,T1,—] | 127 |
| 3 | T4 (deadline 1) | Slot 1 occupied | Skip T4 | [T3,T1,—] | 127 |
| 4 | T2 (deadline 1) | Slot 1 occupied | Skip T2 | [T3,T1,—] | 127 |
| 5 | T5 (deadline 3) | Slot 3 empty | Put T5 in slot 3 | **[T3,T1,T5]** | **142** |

**FINAL ANSWER:** Execute **T3 → T1 → T5** in slots **1 → 2 → 3**. Total profit **27+100+15=142**. The professor's exact input/output appears on pp.38 and 41.

**Verification:** T3 finishes in slot 1≤2, T1 finishes in slot 2≤2, T5 finishes in slot 3≤3. At most one job runs per slot. T2/T4 cannot use slot1, and displacing higher-profit T3 would reduce the objective. Profits **19 and 25** are now verified; they must no longer be described as missing.

### One complete additional question for independent revision

**[SUPPLEMENTARY, not the professor's dataset.]** J1=(d2,p80), J2=(d1,p35), J3=(d2,p60), J4=(d3,p30). **Ask:** Schedule three unit slots by descending profit, latest-free-slot first.

**Answer:** Profit order J1,J3,J2,J4. Put J1 at 2, J3 at 1, reject J2 because 1 is occupied, put J4 at 3. Final **[J3,J1,J4]**, total **60+80+30=170**. All three selected jobs finish by their deadlines.

**Complexity:** Sort O(n log n); naive backward slot search O(nD) for maximum deadline D; extra O(D) slot array.

---

## 5.10 Divide and conquer — the three phases (November 14)

**[LECTURE 05, pp. 19–21; PDF outline pp. 37–39]**

### What problem does this paradigm address?

**QUESTION:** A problem is too large to solve conveniently in one step. Can it be broken into smaller problems, solved recursively, then combined into an answer for the original problem?

1. **Divide:** Partition an input of size n into a number a of smaller subproblems, often of size n/b each.
2. **Conquer:** Solve each subproblem, recursively, until a **base case** can be answered directly.
3. **Combine:** Put the sub-results together with additional work f(n) to produce the final result.

A standard recurrence for a *suitable* equal-sized divide-and-conquer algorithm is:

$$
T(n)=aT(n/b)+f(n)
$$

**What each symbol means:** a=number of recursive subproblems; b=factor by which subproblem size decreases; f(n)=cost of dividing/composing beyond the recursive calls. The recurrence is **not a universal formula that applies without checking an algorithm's actual calls**.

The professor mentions the **Master Theorem**. For merge sort, a=2, b=2, f(n)=Θ(n), so T(n)=2T(n/2)+Θ(n)=Θ(n log n).

### The base case and the return path

Take an array of eight keys and split it into halves of four, then halves of two, then singletons. **Why stop at size 1?** A single-element array is already sorted; recursion returns to the caller. “Conquer” does not mean repeating division forever—without a base case the algorithm would not terminate.

**Exam distinction:** In merge sort, **sorting actually happens during the combine phase**: the halves are recursively sorted, then merged into one sorted sequence.

---

## 5.11 Recursive integer multiplication — correct the terminology

**[LECTURE 05; UPDATED PPT pp.48–51 gives the exact problem, IntegerMultiply pseudocode, a C implementation, and a Karatsuba improvement note.]**

The lecturer sometimes calls the example "integer factorization," but his described task is to **multiply two integers**, *not* find the prime factors of an integer. We label it **recursive integer multiplication**, preserving the actual mathematical task.

### Full problem: multiply 1234 × 5678

**GIVEN:** Both numbers have 4 decimal digits. Divide each into two equal 2-digit halves.

1234 = 12×100 + 34; 5678 = 56×100 + 78.

Call the halves a=12,b=34,c=56,d=78. The mathematical identity is

$$
(100a+b)(100c+d)=10^4(ac)+10^2(ad+bc)+bd.
$$

**ASK:** Compute the product recursively using **four half-size products**, then recombine.

| Subproduct | Calculation | Result |
|---|---|---:|
| ac | 12×56 | 672 |
| ad | 12×78 | 936 |
| bc | 34×56 | 1904 |
| bd | 34×78 | 2652 |

**Combine:** 672×10000 + (936+1904)×100 + 2652 = 6,720,000 + 284,000 + 2,652 = **7,006,652**.

**Verification:** Direct arithmetic 1234×5678 = **7,006,652**.

**How smaller products become single-digit multiplications:** Example ac=12×56 decomposes a=1,b=2,c=5,d=6, so 12×56=(1×5)×100+(1×6+2×5)×10+(2×6)=500+160+12=672. Continue until single-digit products (base case).

~~~text
MULTIPLY_CLASSICAL(x,y,n):
    if n == 1: return x * y
    pad shorter input with leading zeros to n digits
    half = n/2
    split x into a,b; split y into c,d
    p = MULTIPLY_CLASSICAL(a,c,half)
    q = MULTIPLY_CLASSICAL(a,d,half)
    r = MULTIPLY_CLASSICAL(b,c,half)
    t = MULTIPLY_CLASSICAL(b,d,half)
    return p*10^n + (q+r)*10^half + t
~~~

Here n is assumed even (pad to an appropriate power of two for straightforward recursive splitting). Digits and carries are handled by arithmetic; leading zero padding does not change numerical values. This is **independently completed pseudocode** consistent with the lecturer's four-subproduct explanation. The **exact PPT p.49 algorithm**, using IntegerMultiply(X,Y,n), P1–P4, and powers of ten, is reproduced in the PPT reference immediately below.

### Detailed recursion walkthrough — what MULTIPLY actually calls

The professor repeatedly asks students to follow the calls rather than jumping from the split to the total. Here is the missing link between his example and the returned answer.

**GIVEN:** MULTIPLY(1234,5678), with four-digit inputs. **ASK:** Show how the call is divided into smaller multiplications and where each result returns.

~~~text
MULTIPLY(1234,5678)       # 4 digits, split into two 2-digit halves
├── MULTIPLY(12,56)       # ac -> 672
│   ├── 1 * 5 = 5
│   ├── 1 * 6 = 6
│   ├── 2 * 5 = 10
│   └── 2 * 6 = 12
│       combine -> 5*100 + (6+10)*10 + 12 = 672
├── MULTIPLY(12,78)       # ad -> 936
├── MULTIPLY(34,56)       # bc -> 1904
└── MULTIPLY(34,78)       # bd -> 2652
    RETURN to original call:
      672*10000 + (936+1904)*100 + 2652 = 7,006,652
~~~

**What to understand:** The original call waits for ALL FOUR smaller results. A recursive call cannot finish combining the original answer until the smaller calls return values. The four single-digit products under 12×56 terminate immediately, because the base case can multiply single digits without further recursion.

**Verify all other two-digit products without assuming them:**
- 12×78 = (1×7)×100 + (1×8+2×7)×10 + (2×8) = 700+220+16=**936**.
- 34×56 = (3×5)×100 + (3×6+4×5)×10 + (4×6) = 1500+380+24=**1904**.
- 34×78 = (3×7)×100 + (3×8+4×7)×10 + (4×8) = 2100+520+32=**2652**.

**Exam pitfall:** This lecture sometimes calls the topic *integer factorization*, but the actual example is **integer multiplication**. Do not confuse multiplying two numbers with prime factorization of a single integer.

---

**Complexity (digit-operation model):** T(n)=4T(n/2)+O(n)=Θ(n²) with standard digit arithmetic; the high-level lecture does not teach faster multiplication such as Karatsuba yet. Do **not** call this faster asymptotically than ordinary grade-school multiplication merely because it uses divide-and-conquer.

---

## 5.12 Merge sort — complete algorithm and trace (November 14)

**[LECTURE 05; UPDATED PPT pp.52–56 now includes the original diagram, both algorithms, recurrence, and comparison table.]**

### 5.12.1 The precise question

**GIVEN:** An array of unsorted integers, e.g. **[5,4,3,2,1]**—a five-element sequence the professor explicitly walks through during the lecture.

**ASK:** Sort ascending using **MERGE_SORT**. Show the recursive splitting, the base cases, the merger of adjacent sorted subarrays, the movements of pointers i and j, and the time/space costs.

### 5.12.2 Split by index: no hidden slide required

Use zero-based inclusive indices. For array A[0..4]=[5,4,3,2,1]:

1. mid = floor((0+4)/2)=2 → left A[0..2]=[5,4,3] and right A[3..4]=[2,1].
2. Left A[0..2] → A[0..1]=[5,4] and A[2..2]=[3].
3. A[0..1] → A[0..0]=[5] and A[1..1]=[4]. Each singleton is already sorted.
4. Merge the adjacent [5] and [4] → [4,5].
5. Merge [4,5] with [3] → **[3,4,5]**.
6. On the right, merge [2] and [1] → **[1,2]**.
7. Finally merge [3,4,5] and [1,2] → **[1,2,3,4,5]**.

**Return/call structure:**

~~~text
MERGE_SORT(0,4)
  MERGE_SORT(0,2)
    MERGE_SORT(0,1)
      MERGE_SORT(0,0)  # return
      MERGE_SORT(1,1)  # return
      MERGE(0,0,1) -> [4,5]
    MERGE_SORT(2,2)    # return
    MERGE(0,1,2) -> [3,4,5]
  MERGE_SORT(3,4)
    MERGE_SORT(3,3)    # return
    MERGE_SORT(4,4)    # return
    MERGE(3,3,4) -> [1,2]
  MERGE(0,2,4) -> [1,2,3,4,5]
~~~

### 5.12.3 What are i, j and k during MERGE?

**GIVEN:** At the last step, left sorted subarray L=[3,4,5], right sorted subarray R=[1,2]. Indices **i=0** for L, **j=0** for R, **k** is the output/write position in the original array.

**ASK:** Compare L[i] and R[j], write the smaller key, advance **only the pointer from which it was taken**, and advance output k.

| Comparison | Output item | New i | New j | Output prefix |
|---|---:|---:|---:|---|
| L[0]=3 vs R[0]=1 | 1 (right) | 0 | 1 | [1] |
| L[0]=3 vs R[1]=2 | 2 (right) | 0 | 2 | [1,2] |
| Right exhausted | Copy 3,4,5 from left | 3 | 2 | **[1,2,3,4,5]** |

**Important:** The professor specifically asks what happens after either temporary array is exhausted. **Copy the leftover elements from the other half**; otherwise the algorithm loses keys. The i/j pointers must not read past their arrays' lengths.

### Detailed second merge-sort exam question — eight complete input values

**[SUPPLEMENTARY PRACTICE, not a verbatim transcription of the missing slide 52.]** The transcript refers to an eight-element question, but speech recognition does not unambiguously preserve every input value. The following **complete, independently specified question** provides the missing learning exercise without inventing an exact original slide.

**QUESTION:** Sort A=[38,12,27,43,93,11,8,25] with indices **0..7**, using the SAME MERGE_SORT and MERGE algorithms above. Show how **begin, middle and end** split the indices; show the two sorted arrays fed to every MERGE; show the final 8-value result.

**GIVEN:** Array length 8, begin=0, end=7, middle=(0+7)//2=3. The first two recursive calls are MERGE_SORT(A,0,3) and MERGE_SORT(A,4,7).

**Complete combine sequence (left recursive calls are completed before right recursive calls):**

| Merge call | Left sorted values | Right sorted values | Combined sorted section |
|---|---|---|---|
| MERGE(A,0,0,1) | [38] | [12] | A[0..1]=[12,38] |
| MERGE(A,2,2,3) | [27] | [43] | A[2..3]=[27,43] |
| MERGE(A,0,1,3) | [12,38] | [27,43] | A[0..3]=[12,27,38,43] |
| MERGE(A,4,4,5) | [93] | [11] | A[4..5]=[11,93] |
| MERGE(A,6,6,7) | [8] | [25] | A[6..7]=[8,25] |
| MERGE(A,4,5,7) | [11,93] | [8,25] | A[4..7]=[8,11,25,93] |
| MERGE(A,0,3,7) | [12,27,38,43] | [8,11,25,93] | A[0..7]=[8,11,12,25,27,38,43,93] |

**Trace the last merge: what do the i and j pointers do?** Start i=0 on left=[12,27,38,43], j=0 on right=[8,11,25,93], k=0 in the original array.

1. Compare 12 to 8; write 8, increase j.
2. Compare 12 to 11; write 11, increase j.
3. Compare 12 to 25; write 12, increase i.
4. Compare 27 to 25; write 25, increase j.
5. Compare 27 to 93; write 27, increase i.
6. Compare 38 to 93; write 38, increase i.
7. Compare 43 to 93; write 43, increase i.
8. Left exhausted: copy the remaining value 93 from right.

**FINAL ANSWER:** **[8,11,12,25,27,38,43,93]**. Verification: all eight original values appear once, in ascending order. This is why copying the leftover subarray in the professor's algorithm matters.

**Questions to answer before moving on:** Why does the first split use middle=3 rather than 4? Which function creates the temporary left/right arrays? Why are the halves already sorted when MERGE runs? Why does only one of i or j advance after each comparison?

---

### 5.12.4 Complete implementation algorithms

~~~text
MERGE_SORT(A,begin,end):
    if begin >= end: return             # one or zero items
    mid = begin + floor((end-begin)/2)
    MERGE_SORT(A,begin,mid)
    MERGE_SORT(A,mid+1,end)
    MERGE(A,begin,mid,end)

MERGE(A,begin,mid,end):
    L = copy of A[begin..mid]
    R = copy of A[mid+1..end]
    i=0; j=0; k=begin
    while i < len(L) and j < len(R):
        if L[i] <= R[j]:                 # <= preserves stability
            A[k] = L[i]; i += 1
        else:
            A[k] = R[j]; j += 1
        k += 1
    while i < len(L):
        A[k] = L[i]; i += 1; k += 1
    while j < len(R):
        A[k] = R[j]; j += 1; k += 1
~~~

**Why two adjacent subarrays?** The recursive index ranges are [begin..mid] and [mid+1..end], so their elements are consecutive within the original array. The code only merges **sorted** halves; trying to merge two arbitrary unsorted halves with one comparison pointer each won't sort properly.

### 5.12.5 Exact complexity, stability and limitations

- Split depth ≈log₂ n, each level performs **Θ(n)** merging → **Θ(n log n)** time in best, average and worst case for conventional merge sort.
- Temporary left/right arrays together can hold O(n) elements → **O(n)** extra array space; recursion stack O(log n) in a balanced split.
- **Stable** if ties take the element from the left half first (L[i]<=R[j]), preserving the relative order of equal keys.
- Useful for large/external sorting and parallel processing, with implementation-specific trade-offs; requires extra memory.
- **Updated source correction:** The new PDF extends to 95 pages; PPT p.53 contains a full seven-number merge tree and p.54 the original MERGE_SORT and Merge procedures. A separately created eight-number exercise below remains explicitly supplementary.

**Exam questions:** What is the base case? Why is merge O(n)? What if L finishes before R? Why does L[i]<=R[j] matter for stability? Derive T(n)=2T(n/2)+Θ(n) and explain n log n in words.

---

## 5.13 QuickSort — Learning unit 1: solve one full question before the next concept

**[LECTURE 06: November 21 transcript pp.1–10; PPT pp.57–64.]** This is the professor's original nine-value exercise. The teaching sequence is **question → given array → goal → PPT algorithm → full trace → answer → verification**.

### A. QUESTION — exactly what are we asked?

**Given an unsorted array, use QuickSort with the LAST element as pivot.** Execute the first partition: state each i/j update, each swap, the pivot's final position pi and the two recursive ranges. Then identify the sorted output.

**GIVEN (PPT p.58):**

| Index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| arr | 19 | 7 | 15 | 12 | 16 | 18 | 4 | 11 | **13** |

So **low=0, high=8, pivot=13**. Indexing is zero-based.

**What are we looking for?** (1) An array with all values <=13 on the left and >13 on the right. (2) Index where 13 itself belongs. (3) Remaining left/right subproblems.

### B. CONCEPT — what does the algorithm accomplish?

The pivot is put into its correct sorted index. At the end of the first partition the *left and right groups need not be sorted individually*. Two pointers help:

- **j** scans candidates from low to high−1.
- **i** marks the end of the processed <=pivot region. Initially i=low−1=−1 because that region is empty.
- If arr[j]<=pivot, increment i and swap arr[i] with arr[j]; if arr[j]>pivot, leave i alone.
- After scanning, swap pivot arr[high] with arr[i+1]. Return pi=i+1.

### C. PPT ALGORITHM — p.59, identical operation order and variable names

~~~text
partition(arr, low, high) {
    pivot <- arr[high]
    i <- (low - 1)
    for j = low to high - 1 do
        if arr[j] <= pivot then
            i <- i + 1
            swap(arr[i], arr[j])
    swap(arr[i + 1], arr[high])
    return (i + 1)
}

QuickSort(arr, low, high) {
    if low < high then
        pi <- partition(arr, low, high)
        QuickSort(arr, low, pi - 1)
        QuickSort(arr, pi + 1, high)
}
~~~

**Interpretation:** The pivot is not scanned as a regular element (j stops at 7), and the recursive calls exclude index pi because the pivot is already correctly placed.

### D. SOLVE — trace every comparison and swap

At start i=−1. The current array changes **only** at qualifying comparisons and the final pivot swap.

| j | Test arr[j] <= 13? | Action | i afterward | Entire array |
|---|---|---|---:|---|
| Start | — | Initialize | −1 | [19,7,15,12,16,18,4,11,13] |
| 0 | 19: No | Nothing | −1 | [19,7,15,12,16,18,4,11,13] |
| 1 | 7: Yes | i=0; swap indices 0,1 | 0 | **[7,19,15,12,16,18,4,11,13]** |
| 2 | 15: No | Nothing | 0 | [7,19,15,12,16,18,4,11,13] |
| 3 | 12: Yes | i=1; swap indices 1,3 | 1 | **[7,12,15,19,16,18,4,11,13]** |
| 4 | 16: No | Nothing | 1 | [7,12,15,19,16,18,4,11,13] |
| 5 | 18: No | Nothing | 1 | [7,12,15,19,16,18,4,11,13] |
| 6 | 4: Yes | i=2; swap indices 2,6 | 2 | **[7,12,4,19,16,18,15,11,13]** |
| 7 | 11: Yes | i=3; swap indices 3,7 | 3 | **[7,12,4,11,16,18,15,19,13]** |
| End | Pivot=13 | swap indices i+1=4 and high=8 | 3 | **[7,12,4,11,13,18,15,19,16]** |

The scan has placed **four** values <=13 at indices 0..3. Put 13 at index 4 by exchanging the 16 at index 4 with the pivot at index 8.

~~~text
After partition:
Index:    0   1   2   3  | 4 |  5   6   7   8
Value:    7  12   4  11  |13 | 18  15  19  16
         <=13 group      pivot     >13 group
~~~

**ANSWER to first partition:** Return **pi=4**. The entire array is **NOT yet sorted**.

### E. WHAT NEXT? — recursive calls and complete output

The professor's PPT says:
- QuickSort(arr,0,3) acts on **[7,12,4,11]**;
- QuickSort(arr,5,8) acts on **[18,15,19,16]**.

Do not send 13 into another recursive call: its position is finalized. Each side repeats partition → left call → right call until low>=high.

**FINAL ANSWER:** **[4,7,11,12,13,15,16,18,19]**.

**VERIFY:** All nine original values occur once. The initial partition puts every <=13 element before pivot and >13 after. The sorted result satisfies ascending order.

### F. WHY does complexity vary?

**Question:** Why is QuickSort fast on some inputs and slow on others? Each partition scans O(n) values, but the chosen pivot determines the recursive split.

| Pivot behavior | Recurrence | Total |
|---|---|---|
| Roughly equal halves | T(n)=2T(n/2)+Θ(n) | **Θ(n log n)** |
| Pivot repeatedly smallest/largest | T(n)=T(n−1)+Θ(n) | **Θ(n²)** |

For an already ascending array using *last pivot*, each pivot is largest. Work approaches (n−1)+(n−2)+...+1. In-place partitioning uses O(1) extra array cells, but recursion adds O(log n) stack on balanced inputs, up to O(n) worst-case. Ordinary QuickSort is not stable.

**Other PPT pivot slides:** p.60 first-pivot pseudocode has an inconsistent increment/swap order and should not be treated as a validated executable implementation; p.61 chooses a random pivot, moves it to high, then uses the same last-pivot partition. The professor's demonstrated exercise uses **p.59 last pivot**.

### G. SELF-CHECK

1. Why i=−1 initially? **No elements yet in the <=13 region.**
2. Why j stops at 7? **Index 8 contains pivot, swapped only at the end.**
3. After j=3, what changed? **i=1; arr[1] and arr[3] swapped.**
4. What is pi? **4**, not the midpoint by definition but the correct pivot position on this dataset.
5. Are left/right sides sorted after the first partition? **No**; they must be recursively processed.

---

## 5.14 Dynamic programming — Learning unit 2: why store earlier answers?

**[November 21 lecture transcript and PPT pp.65–72.]** QuickSort divided the array into separate regions. Now the professor asks: **What if two branches ask us to solve the SAME smaller problem over and over?**

### A. QUESTION — the professor's exact PPT example

**GIVEN (PPT p.68):** Fib(0)=0; Fib(1)=1; and for n>=2, Fib(n)=Fib(n-2)+Fib(n-1).

**ASK:** Compute **Fib(5)** using ordinary recursion. Draw the complete call tree, identify repeated work, then show how storing answers avoids recomputation.

**PPT p.68's original recursive implementation:**

~~~c
int fib(int n) {
    if (n <= 1) return n;
    else return fib(n-2) + fib(n-1);
}
~~~

### B. CONCEPT — why dynamic programming is useful

**Overlapping subproblems** means a larger problem requests the **same smaller problem more than once**. For example Fib(5) needs Fib(3) directly and also inside Fib(4). Naive recursion solves it twice; it also solves Fib(2) repeatedly.

**DP principle:** The result for a given state does not change. Calculate it **once**, save it and reuse it whenever the same state appears. There are two familiar approaches: **memoization** (save during top-down recursion) and **tabulation** (compute needed smaller values bottom-up).

### C. TRACE — complete naive recursive call tree in PPT's evaluation order

~~~text
Fib(5)
├── Fib(3)
│   ├── Fib(1) = 1
│   └── Fib(2)
│       ├── Fib(0) = 0
│       └── Fib(1) = 1
└── Fib(4)
    ├── Fib(2)            <-- repeated
    │   ├── Fib(0)
    │   └── Fib(1)
    └── Fib(3)            <-- repeated
        ├── Fib(1)
        └── Fib(2)        <-- repeated again
~~~

This branch order matches the PPT's fib(n-2), then fib(n-1). The final arithmetic is Fib(2)=1, Fib(3)=2, Fib(4)=3 and **Fib(5)=5**.

### D. PPT p.69 bottom-up idea and complete table

The PPT suggests storing answers in array F: initialize F[0]=0 and F[1]=1, then use F[i]=F[i-2]+F[i-1]. Its printed C snippet lacks a clear array declaration/control block. This is an **explicitly corrected implementation of the same PPT idea**, not a claim that the slide's code is executable without repair:

~~~c
int fib_tabulation(int n) {
    if (n <= 1) return n;
    int F[n + 1];
    F[0] = 0;
    F[1] = 1;
    for (int i = 2; i <= n; i++)
        F[i] = F[i-2] + F[i-1];
    return F[n];
}
~~~

| Step i | Formula / reason | Saved F[i] |
|---|---|---:|
| 0 | Base case | 0 |
| 1 | Base case | 1 |
| 2 | F[0]+F[1] = 0+1 | 1 |
| 3 | F[1]+F[2] = 1+1 | 2 |
| 4 | F[2]+F[3] = 1+2 | 3 |
| 5 | F[3]+F[4] = 2+3 | **5** |

**ANSWER:** Fib(5)=**5**. This DP version computes each index only once, taking **O(n)** time and **O(n)** memory. Naive Fibonacci recursion recomputes subproblems exponentially often.

### E. Compare methods and make the transition to knapsack

| Method | How it works | What makes it different? |
|---|---|---|
| Divide and conquer | Divide into smaller problems, solve and combine | Does not necessarily reuse overlapping states |
| DP memoization | Recursively solve an unseen state, then save its answer | Top-down cache |
| DP tabulation | Compute base cases first, then fill states in dependency order | Bottom-up table |
| Greedy | Commit to a locally preferred feasible choice | May or may not be globally optimal depending on the problem |

**Connection to next problem:** Fibonacci's state needs only one input index (F[i]). Knapsack's state needs **two inputs**: item prefix **i** and bag capacity **j**, written P[i,j]. The professor's core insight is exactly the same: save solutions of smaller states so larger states can reuse them.

### F. SELF-CHECK

1. What is the exact original ask? **Compute Fib(5), find repeated recursive work and remove it by storing results.**
2. Which state repeats? **Fib(3), Fib(2) and others.**
3. What is the base case? **Fib(0)=0, Fib(1)=1.**
4. What do we store? **The result for each Fibonacci index.**
5. Is tabulation the only DP form? **No; memoization is also DP.**

---

## 5.15 0/1 Knapsack DP — Learning unit 3: one complete original question

**[LECTURE 06 transcript pp.14–23; PPT pp.92–94.]** The professor spends significant class time constructing the table and recovering which items were chosen. **Do not confuse this 0/1 DP example with the earlier GREEDY knapsack examples in §5.3.**

### 5.15.1 A. QUESTION AND GIVEN DATA — exactly what must be solved

**GIVEN (PPT p.93):** Five indivisible items with **value** v=[1,6,18,22,28], **weight** w=[1,2,5,6,7], knapsack maximum capacity **W=11**.

| Item number i | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Weight w[i] | 1 | 2 | 5 | 6 | 7 |
| Value v[i] | 1 | 6 | 18 | 22 | 28 |

**ASK:** Select zero or one of each item to maximize **total value**, subject to **total weight<=11**. Construct the **entire DP table**, compute P[5,11], and **backtrack** to recover the chosen item numbers. The bag **need not be exactly full**: remaining unused weight is legal if total value is highest.

**State meaning:** P[i,j] = *highest achievable value using only the first i items, with capacity at most j*. Rows represent allowed item prefixes 0..5; columns represent all capacities 0..11, not a requirement to fill every capacity.

### 5.15.2 B. CONCEPT AND PPT ALGORITHM — why SKIP/TAKE use previous-row answers

**[SOURCE: UPDATED PPT page 93, exact P[i,j] recurrence; November 21 lecture, knapsack explanation. All detailed mini-calculations below are teaching expansions of that same original problem.]**

**What is the question?** You have five items. Each can be chosen **once** or not at all. Choose a combination whose total weight is **no more than 11**, while obtaining the **maximum total value**. There is no requirement to fill all 11 units of capacity.

| Item number | Weight w[i] | Value v[i] |
|---|---:|---:|
| 1 | 1 | 1 |
| 2 | 2 | 6 |
| 3 | 5 | 18 |
| 4 | 6 | 22 |
| 5 | 7 | 28 |

**First make sense of P[i,j] BEFORE reading the formula:**

> **P[i,j] means: “What is the maximum total value I can obtain using ONLY the FIRST i items, with a bag that can hold AT MOST j units of weight?”**

- **i is a count of items you are allowed to use**, not the item's weight or its value. Row i=3 considers only items {1,2,3}. Item 4 and item 5 do not yet exist in that smaller problem.
- **j is capacity**, not the number of items. Column j=5 asks about a 5-unit bag; j=11 asks about an 11-unit bag.
- **P[i,j] is a VALUE (profit), not a weight**. For example P[3,5]=18, because item 3 fits the 5-unit bag and is worth 18.
- The table solves many small problems first. When a larger problem needs one, we **look up its already-computed answer** rather than test all combinations again.

**Concrete cell meanings:**

| Cell | Actual question | Answer |
|---|---|---:|
| P[0,11] | With zero items, how much value could I carry in a capacity-11 bag? | **0** |
| P[1,5] | With item 1 only, what is my best value with capacity 5? | **1** |
| P[2,3] | With items 1 and 2, what is my best value with capacity 3? | **7** |
| P[3,5] | With items 1,2,3, what is my best value with capacity 5? | **18** |
| P[4,11] | With items 1–4 and capacity 11, what is the best value? | **40** |
| P[5,11] | With all five items and capacity 11, what is the best value? | **40** |

#### Step 1 — What are the base cases and why are they zero?

~~~text
P[0,j] = 0 for j = 0..W
P[i,0] = 0 for i = 0..n
~~~

- In **row 0**, you have **no items**. Even if capacity j=11, no item can be selected, so maximum value is **0**.
- In **column 0**, the bag has **zero capacity**. All original item weights are positive, so no item fits, giving maximum value **0**.
- These zero values give the first calculations somewhere to start. **The PPT p.93 states the recurrence; these explicit base cases are a necessary explanatory completion for implementing its table.**

#### Step 2 — For each new item, ask exactly ONE yes/no question

Imagine you are at cell **P[i,j]**—allowed items 1..i, capacity j. The current item is item i with weight **w[i]** and value **v[i]**.

**Question: “Am I putting THIS item i in the bag?”**

- **SKIP / NO**: Do not use current item i. We still have **j** total capacity and are allowed to use only the **previous i−1 items**. The best existing value is **P[i−1,j]**.
- **TAKE / YES**: Put one copy of item i in the bag. We gain **v[i]** value, but use **w[i]** capacity. The bag now has **j−w[i]** capacity to fill from **only earlier items 1..i−1**. The total candidate value is **P[i−1,j−w[i]] + v[i]**.

There are two *conceptual* choices. **If item i is too heavy (w[i]>j), TAKE is impossible**, so in that particular cell only SKIP is feasible. Do **not** evaluate the take expression with a negative capacity.

#### Step 3 — PPT page 93 formula, now with meaning attached to every term

~~~text
P[0,j] = 0 for j = 0..W
P[i,0] = 0 for i = 0..n

if w[i] > j:
    P[i,j] = P[i-1,j]                     # item too heavy -> SKIP
else:
    P[i,j] = max(
        P[i-1,j],                         # SKIP: old best, same capacity
        P[i-1,j-w[i]] + v[i]             # TAKE: prior items, smaller capacity, plus item value
    )
~~~

| Part of the formula | What it tells you |
|---|---|
| **i** | Which current item number is being processed (1 to n) |
| **j** | Capacity available in the smaller problem being solved |
| **w[i]** | Weight of the current item |
| **v[i]** | Value/profit of the current item |
| **i−1** | Only earlier items are available (item i cannot be picked again) |
| **j−w[i]** | Capacity remaining AFTER taking item i |
| **P[i−1,j]** | Best possible answer if you SKIP item i |
| **P[i−1,j−w[i]]+v[i]** | Best possible answer if you TAKE item i once |
| **max(...)** | Compare the two feasible answers and save whichever has higher VALUE |

#### Step 4 — Calculate an easy cell P[2,3] before a difficult one

**Question:** Among item 1=(weight1,value1) and item 2=(weight2,value6), what is the highest value with capacity j=3?

We are processing item **i=2**, so **w[2]=2**, **v[2]=6**. The item fits because **2<=3**.

1. **SKIP item 2**: we are left with item 1 only and capacity 3. The table already says **P[1,3]=1**.
2. **TAKE item 2**: its weight uses 2 of the 3 capacity; **remaining capacity 3−2=1**. Ask the already solved smaller question **P[1,1]=1** (item 1 fits there). Add the value of item 2: **P[1,1]+v[2]=1+6=7**.
3. Compare **max(1,7)=7**. So write **P[2,3]=7**.

**Verify with actual items:** Take item 1 (weight1,value1) and item 2 (weight2,value6). Total weight **1+2=3**, total value **1+6=7**. This is why **TAKE uses the previous row at a reduced capacity**, then adds the current item's value.

#### Step 5 — Understand when TAKE is not allowed: P[3,4]

**Question:** With items 1,2,3 available and bag capacity 4, what is the best value?

Current item 3 weighs **5**, which is **more than j=4**. Taking it would exceed capacity, so there is **no feasible TAKE option**.

~~~text
w[3] = 5 > j = 4
P[3,4] = P[2,4] = 7
~~~

The earlier items 1 and 2 give value 1+6=7 and weight 1+2=3. Leaving 1 capacity unused is allowed. **Never compute P[2,4−5], because negative capacity −1 is not a valid DP column.**

#### Step 6 — The professor's major example: P[4,11]

**Question:** Using **items 1–4**, capacity **11**, should we include item **4** (weight6,value22)?

**Choice A — SKIP item 4.**
- Do not take item 4, so earlier items {1,2,3} may use the whole 11 capacity.
- Look up **P[3,11]=25**. This comes from items 1+2+3 (weight1+2+5=8, value1+6+18=25).
- **SKIP candidate = 25**.

**Choice B — TAKE item 4.**
- Reserve **6** of the 11 capacity for item 4. Now **11−6=5** capacity remains.
- Which earlier items can give the best value within 5 capacity? Look up **P[3,5]=18**. That is **item 3** (weight5,value18).
- Add the current item's value **v[4]=22**. **TAKE candidate = 18+22=40**.

**Comparison:**

~~~text
P[4,11] = max(P[3,11], P[3,11-6]+22)
        = max(P[3,11], P[3,5]+22)
        = max(25, 18+22)
        = max(25, 40)
        = 40
~~~

**Final P[4,11]=40.** The combination is items **3 and 4**: weight **5+6=11**, value **18+22=40**.

**Think about the precise role of the lookup:** P[3,5] already contains the best possible answer from the first 3 items for a 5-capacity bag. We do not need to recompute all combinations of items 1,2,3 at this step.

#### Step 7 — A subtle but vital example: why P[5,11] is still 40

**Question:** Now allow all five items. Current item 5 has weight7,value28. Is including it better than the best answer already found?

- **SKIP item 5** → P[4,11] = **40**.
- **TAKE item 5** → remaining capacity **11−7=4**; from items 1–4, P[4,4]=**7** (items 1+2). Add item 5's value 28 → **7+28=35**.
- Therefore **P[5,11]=max(40,35)=40**.

**Meaning:** The new item is individually worth more than item 4, but choosing it **does not improve the global combination**. The DP table keeps the earlier best value **40**. This is why “take the highest-value individual item” is not generally a correct 0/1 knapsack strategy.

#### Step 8 — WHY does i−1 appear in BOTH options?

This is the most important 0/1 restriction:

**If you SKIP item i**, you leave only items 1..i−1 available: **P[i−1,j]**.

**If you TAKE item i**, you must not take it again. The residual capacity is **j−w[i]**, but you must fill that remaining capacity from **items 1..i−1**, not from items 1..i. That is **P[i−1,j−w[i]]+v[i]**.

**What would go wrong if the formula used P[i,j−w[i]] instead?** The same row i would still allow item i in the residual problem. After taking item i, the algorithm could take it *again*, violating the rule that only one copy exists. That is a form of **unbounded knapsack**, a distinct optimization problem.

**Mini-example:** Only one available item, weight2,value6; capacity4.
- Correct **0/1** solution: item can be taken **once**, total value **6**; 2 capacity remains unused.
- A **repeatable/unbounded** version may take two copies (2+2=4), total value **12**.
- Using previous-row **i−1** is what forbids that second copy.

#### Step 9 — How the table is filled in practice

**PPT operation order, implemented explicitly:** Initialize row 0 and column 0 to zero. Visit items i=1,2,3,4,5 in sequence. Within each row, visit capacities j=1 to 11. In each cell, use the appropriate formula above, referring only to values in **the previous row**, which is already complete.

~~~text
for i = 1 to 5:                      # items 1..5
    for j = 1 to 11:                 # capacities 1..11
        if w[i] > j:
            P[i,j] = P[i-1,j]
        else:
            skip = P[i-1,j]
            take = P[i-1,j-w[i]] + v[i]
            P[i,j] = max(skip,take)
~~~

This loop is an **implementation expansion** of the professor's recurrence; PPT p.93 prints the recurrence, not this particular loop.

**After calculating all cells**, the bottom-right **P[5,11]** contains the final maximum value **40**. To identify WHICH items produce 40, use the backtracking procedure in §5.15.5: compare each cell with the one directly above, skip on equality, or select the item and subtract its weight before moving up.

#### Test yourself before proceeding to the full table in §5.15.3

1. What does P[3,7] mean? **Answer:** Best value using items 1,2,3 with capacity at most 7.
2. What is P[3,7]? **Answer:** 24, taking items 2 and 3 (weight 2+5=7; value 6+18=24).
3. Why is P[3,4] not allowed to take item 3? **Answer:** Item 3 weighs 5; capacity 4 is too small.
4. What does P[3,5]=18 signify in the P[4,11] TAKE branch? **Answer:** Best value available from **earlier items** within the **5 capacity left after reserving item 4**.
5. Is P[5,11]=40 a weight or a value? **Answer:** It is a **maximum value**; the selected combination weighs 11.
6. Why can't we use P[4,11−6] when taking item 4? **Answer:** Row 4 could allow item 4 to appear again in the residual problem; use **P[3,5]** to enforce at most one of each item.

**Exam memory aid:** **SKIP = go UP one row, keep same column**. **TAKE = go UP one row, move LEFT by current item's weight, then ADD its value**. **IF TOO HEAVY = SKIP ONLY**.

---

### 5.15.3 C. SOLUTION — complete capacity table using the original five items

**WHAT TO DO WITH THE TABLE:** Start at row i=0 (no items) and capacity j=0; those cells are zero. Complete row i=1 for j=1..11, then row i=2, and so on. Every cell depends on **the already completed preceding row**. When current item is too heavy, copy directly above. When it fits, compare the value directly above (SKIP) with the previous-row cell at a smaller capacity plus the current item's value (TAKE).

**Why we calculate the full table:** The final requested answer is P[5,11], but it needs answers to smaller problems such as P[4,4], P[4,11], P[3,5]. We cannot safely jump straight to the last cell without establishing those dependencies.

| Items available \ Capacity j | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P[0,j] — none | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P[1,j] — item 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| P[2,j] — items 1–2 | 0 | 1 | 6 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| P[3,j] — items 1–3 | 0 | 1 | 6 | 7 | 7 | 18 | 19 | 24 | 25 | 25 | 25 | 25 |
| P[4,j] — items 1–4 | 0 | 1 | 6 | 7 | 7 | 18 | 22 | 24 | 28 | 29 | 29 | **40** |
| P[5,j] — items 1–5 | 0 | 1 | 6 | 7 | 7 | 18 | 22 | 28 | 29 | 34 | 35 | **40** |

**Why the extra row P[0,j]?** This is the explicit base case. The slide's classroom table commonly starts with the first item, but adding a zero row makes the recurrence directly evaluable and shows where calculations begin.

### 5.15.4 D. VERIFY THE TABLE — follow questions to cells, not isolated calculations

The recurrence was already explained fully in §5.15.2. Here, each check explicitly names the smaller question required by a bigger one, so a first-time reader can follow a *dependency chain*.

**Question 1: Why P[2,3]=7?** Allow items 1–2, capacity 3. Item 2 weighs 2 and is worth 6. SKIP gives P[1,3]=1. TAKE gives P[1,1]+6=1+6=7. **Answer 7** using items 1 and 2 (weight3,value7).

**Question 2: Why P[3,5]=18?** Allow items 1–3, capacity 5. Current item 3 weighs 5, value18. SKIP gives P[2,5]=7; TAKE gives P[2,0]+18=18. **Answer 18**, take item 3 alone.

**Question 3: Why P[3,8]=25?** Capacity8, first three items. SKIP gives P[2,8]=7; TAKE gives P[2,3]+18=7+18=25. **Answer25**, items 1+2+3.

**Question 4: How do those earlier answers determine P[4,11]?** Item4 weighs6,value22. SKIP gives P[3,11]=25. TAKE uses **P[3,5]=18** (not P[4,5]) then adds22 =40. **Answer40**, items3+4.

**Question 5: Does adding item5 improve P[5,11]?** Item5 weighs7,value28. SKIP gives P[4,11]=40. TAKE uses P[4,4]+28=7+28=35. **Answer40**; item5 is excluded.

**Conclusion to the question:** P[5,11] gives the **best possible VALUE** of **40**, but doesn't by itself identify which items formed that value. To answer the professor's second question—*which items were selected?*—continue to backtracking in §5.15.5.

### 5.15.5 E. RECOVER THE ACTUAL ITEMS — PPT p.94 backtracking, step by step

Start at bottom-right **(i=5,j=11)**. Compare current cell with previous row at the *same capacity*:
- If P[i,j]==P[i−1,j], skip item i: move **up**, i←i−1.
- Otherwise take item i, add it to the solution, then move to **i←i−1, j←j−w[i]**.
- Repeat until i=0 or j=0.

~~~text
i = n
j = W
chosen = {}
while i != 0 and j != 0:
    if P[i,j] == P[i-1,j]:
        i = i - 1
    else:
        chosen = chosen UNION {i}
        j = j - w[i]
        i = i - 1
return chosen
~~~

**This follows the slide's backtracking order, with the array indexing made explicit.** If ties occur, the test above intentionally chooses “skip”; another tie policy might return a different equally optimal subset.

| Position | Current vs row above | Decision | Next position |
|---|---|---|---|
| P[5,11]=40 | P[4,11]=40, equal | **Skip item 5** | (4,11) |
| P[4,11]=40 | P[3,11]=25, different | **Take item 4** (w6,v22) | (3,5) |
| P[3,5]=18 | P[2,5]=7, different | **Take item 3** (w5,v18) | (2,0), stop |

**FINAL ANSWER:** Choose items **{3,4}**, total **weight 5+6=11**, total **value 18+22=40**. The table and backtracking were independently calculated from the actual PPT inputs.

**Exam traps:** Do not confuse row i with weight j. P[4,11] means *first four items*, capacity eleven. Do not use the same item twice. A higher-value individual item does not necessarily appear in the best set. Remember to check **maximum value**, not “fill the bag exactly.”

### 5.15.6 F. IMPLEMENTATION AND COMPLEXITY — faithful expansion of the PPT recurrence

The PPT supplies the recurrence and backtracking rather than a full table-fill loop. This complete pseudocode is a **faithful implementation of that recurrence**, separately labeled instead of falsely presented as copied PPT code.

~~~text
DP_01_KNAPSACK(w,v,n,W):
    P = array[0..n][0..W] filled with 0
    for i = 1 to n:
        for j = 0 to W:
            if w[i] > j:
                P[i,j] = P[i-1,j]
            else:
                P[i,j] = max(P[i-1,j],P[i-1,j-w[i]]+v[i])
    return P[n,W], P
~~~

**Time = O(nW), memory = O(nW)** for this complete table. This is *pseudo-polynomial* time in numeric capacity W, not polynomial solely in the number of bits needed to write W.

---

## 5.16 Bellman–Ford — Learning unit 4: solve a graph with negative edges

**[Original November 21 lecture; updated PPT pp.77–81.]** This is a separate algorithm from Dijkstra, not a continuation of the knapsack calculation. Read the original graph and question before the recurrence-style relaxations.

### A. ORIGINAL QUESTION — what is the professor asking us to find?

**GIVEN (PPT pp.78–79):** Seven vertices numbered 1 to 7. The graph is **DIRECTED** (1→2 does not imply 2→1), with **source vertex 1**. The ten edges and their weights, **in the processing order shown in the PPT**, are:

| Edge order j | Directed edge | Weight | Edge order j | Directed edge | Weight |
|---|---|---:|---|---|---:|
| 1 | 1→2 | +6 | 6 | 3→5 | +1 |
| 2 | 1→3 | +5 | 7 | 4→3 | −2 |
| 3 | 1→4 | +5 | 8 | 4→6 | −1 |
| 4 | 2→5 | −1 | 9 | 5→7 | +3 |
| 5 | 3→2 | −2 | 10 | 6→7 | +3 |

**ASK:** Starting from vertex **1**, determine the **minimum total path cost** to **each vertex 1..7**, even though some edges have negative weight. Show every relaxation pass, final distances and paths, and determine whether a **reachable negative-weight cycle** exists.

**Three distinct outputs the student should produce:**
1. The final distance array in order d1..d7.
2. Actual shortest paths, including sums of individual edge weights.
3. The negative-cycle check result.

**Why a negative edge makes sense here:** Think of a weighted path cost with possible rebates (which can reduce net cost). It does not mean a geographic road has a negative physical length.

### B. CONCEPT BEFORE ALGORITHM — what does relaxation mean?

Suppose we know a route from source 1 to vertex 3 currently costs **5**, and there is an edge from 3 to 2 with weight **−2**. Then going *through vertex 3* gives a new route to 2 costing **5−2=3**. If our current best distance to 2 is **6**, improve it to **3**.

That single comparison is called **RELAXING edge (3→2)**:

~~~text
candidate = dist[u] + weight(u,v)
if candidate < dist[v]:
    dist[v] = candidate
~~~

**What the terms mean:**
- **dist[u]** is already known *source 1→u* cost. It is not the edge weight.
- **weight(u,v)** is just the cost of moving from u to v.
- **dist[v]** is the best *source 1→v* cost known before this test.
- **candidate** is the possible new full source-to-v route by extending a known route to u.

**Why not Dijkstra?** Dijkstra ordinarily *finalizes* a smallest-distance vertex and assumes its value cannot improve later under nonnegative weights. Bellman–Ford allows **negative edges**, so a distance that appeared good can improve in later scans.

**What is a PASS?** One pass checks **every one of the 10 edges, in order**, updating distances whenever a cheaper route is discovered. A pass is **not** one edge and **not** one vertex. The PPT repeats a complete scan **|V|−1=6 times**, because a shortest simple path through seven vertices needs no more than six edges.

### C. PPT p.81 ALGORITHM — source order and variable names preserved

~~~text
BellmanFord(G)
for i = 1 to |V| do
    dist[i] = Integer.MAX_VALUE
dist[src] = 0

for i = 1 to |V|-1 do
    for j = 1 to |E| do
        u = E[j].src
        v = E[j].dest
        weight = E[j].weight
        if dist[u] != INFINITY and dist[u] + weight < dist[v] then
            dist[v] = dist[u] + weight

for j = 1 to |E| do
    u = E[j].src
    v = E[j].dest
    weight = E[j].weight
    if dist[u] != INFINITY and dist[u] + weight < dist[v] then
        print "Graph contains reachable negative weight cycle"
        Exit
Return dist
~~~

**Source fidelity:** This follows the original slide's initialization → six full edge passes → one extra edge scan → return sequence. The slide does **not** include the finite-distance guard. That guard is explicitly added to prevent comparing/adding an “infinity” sentinel, particularly when using a finite integer maximum in code. It is a **correctness annotation**, not a claim about verbatim PPT text.

### D. SOLVE — initialize and compute the FIRST entire pass, edge by edge

**Initialization:** dist=[0,∞,∞,∞,∞,∞,∞] for vertices [1,2,3,4,5,6,7].

Run through the full edge table. **Within one pass, an update is immediately available to later edges**, matching the slide's in-place algorithm.

| Edge j | Edge and weight | Candidate from current dist[u] | Decision | Changed value |
|---|---|---|---|---|
| 1 | 1→2, +6 | 0+6=6 | 6<∞, update | d2=6 |
| 2 | 1→3, +5 | 0+5=5 | 5<∞, update | d3=5 |
| 3 | 1→4, +5 | 0+5=5 | 5<∞, update | d4=5 |
| 4 | 2→5, −1 | 6−1=5 | 5<∞, update | d5=5 |
| 5 | 3→2, −2 | 5−2=3 | 3<6, improve | d2=3 |
| 6 | 3→5, +1 | 5+1=6 | 6<5 false | No change |
| 7 | 4→3, −2 | 5−2=3 | 3<5, improve | d3=3 |
| 8 | 4→6, −1 | 5−1=4 | 4<∞, update | d6=4 |
| 9 | 5→7, +3 | 5+3=8 | 8<∞, update | d7=8 |
| 10 | 6→7, +3 | 4+3=7 | 7<8, improve | d7=7 |

**ANSWER AFTER PASS 1:** **[0,3,3,5,5,4,7]**.

**Why is d2=3 when 1→2 has weight 6?** Because 1→3→2 costs **5−2=3**. The goal is the cheapest *full path*, not the cheapest one-edge cost.

**Why didn't d5 immediately become 2 in pass 1?** Edge **2→5** was checked at step 4, while d2 was still 6. d2 improved to 3 **later**, at step 5. We do not secretly go backward and re-run an earlier edge within the same pass. It gets checked again during **PASS 2**.

### E. SOLVE — the NEXT passes and the effect of edge order

**PASS 2 starts with pass-1 distances** [0,3,3,5,5,4,7].

- At edge 2→5, candidate **d2−1=3−1=2**, improve d5 from 5 to **2**.
- At edge 3→2, candidate **d3−2=3−2=1**, improve d2 from 3 to **1**.
- Later at edge 5→7, candidate **d5+3=2+3=5**, improve d7 from 7 to **5**.
- **End PASS 2:** [0,1,3,5,2,4,5]. Note d5 is not yet 0 because edge 2→5 occurred **before** d2 dropped to 1 during that pass.

**PASS 3 starts with** [0,1,3,5,2,4,5]:
- Edge 2→5 now gives **1−1=0**, improving d5 2→0.
- Edge 5→7 now gives **0+3=3**, improving d7 5→3.
- **End PASS 3:** [0,1,3,5,0,4,3].

**PASS 4, PASS 5 and PASS 6:** Every candidate fails to improve any existing shortest distance; values stay unchanged.

**Complete six-pass answer table:**

| After pass | d1 | d2 | d3 | d4 | d5 | d6 | d7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initialize | 0 | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ |
| **1** | 0 | 3 | 3 | 5 | 5 | 4 | 7 |
| **2** | 0 | 1 | 3 | 5 | 2 | 4 | 5 |
| **3** | 0 | 1 | 3 | 5 | 0 | 4 | **3** |
| **4** | 0 | 1 | 3 | 5 | 0 | 4 | 3 |
| **5** | 0 | 1 | 3 | 5 | 0 | 4 | 3 |
| **6** | 0 | 1 | 3 | 5 | 0 | 4 | 3 |

These values were independently verified by running the **ten PPT edges in their stated order**, updating distances in place. The end-of-pass vectors also match the original PPT p.79.

### F. FINAL ANSWER — not just the array, but complete routes

| Vertex | Shortest distance from 1 | One shortest route | Add the edge costs |
|---|---:|---|---|
| 1 | 0 | 1 | Source has zero path length |
| 2 | **1** | 1→4→3→2 | 5−2−2=1 |
| 3 | **3** | 1→4→3 | 5−2=3 |
| 4 | **5** | 1→4 | 5 |
| 5 | **0** | 1→4→3→2→5 | 5−2−2−1=0 |
| 6 | **4** | 1→4→6 | 5−1=4 |
| 7 | **3** | 1→4→3→2→5→7 | 5−2−2−1+3=3 |

**Verification:** Every edge in each reported route exists in the given directed edge list. Every calculated sum equals the recorded distance. The source graph contains negative edges but not a reachable negative cycle.

### G. NEGATIVE-CYCLE QUESTION — why the extra scan?

**The professor's final ask:** After six passes, can we still improve any distance on a seventh scan of all edges?

- For this **original PPT graph**, no candidate is smaller than its existing target distance. **Answer: no reachable negative-weight cycle detected**.
- If a reachable directed cycle had a **negative total weight**, traversing it repeatedly could drive path cost lower and lower without a finite minimum. A persistent relaxation after |V|−1 full passes signals that kind of problem.

**Independent counterexample (not in the original graph):** source 1 with edges 1→2 (+1), 2→3 (−3), 3→2 (+1). Cycle **2→3→2** totals **−2**; repeated trips reduce cost each time, so the extra scan detects an improvement.

**A negative EDGE is not a negative CYCLE.** Bellman–Ford handles negative edges; it flags reachable negative cycles. Unreachable negative cycles are outside the source's reachable relaxation region.

### H. EXAM QUESTIONS AND COMPLEXITY

1. Why six passes? **Seven vertices mean at most six edges in a shortest simple path, without reachable negative cycles.**
2. What is an edge relaxation? **Test whether dist[u]+weight(u,v) improves dist[v].**
3. Why is d5=5 after pass 1 rather than 2? **Because edge 2→5 was visited before d2 improved in that pass.**
4. Why are passes 4–6 unchanged? **No new cheaper paths remain in this graph.**
5. Why doesn't the algorithm finalize visited vertices like Dijkstra? **Negative edges can produce later improvements.**
6. Why include a seventh cycle-check scan? **To detect a reachable negative cycle if a distance can still decrease.**
7. What is runtime? **O(VE)** because the algorithm checks E edges on each of V−1 passes plus one final scan. Storage for dist is **O(V)** beyond the input graph.

**Next topics:** Matrix-chain multiplication (§5.17) and Floyd–Warshall (§5.18) are **PPT-based references**, not complete November 21 classroom worked exercises. They should be read separately, rather than as steps of this Bellman–Ford problem.

---

## 5.17 Matrix-chain multiplication — November 27 classroom problem, cost AND execution order

**[TAUGHT: November 27 transcript pp.17–21; authoritative consolidated deck pp.568–571, generated November 27.]** The professor returns to the matrix-chain problem and teaches the missing part: after filling the minimum-cost C table, **recover the parenthesization from the K table**. Do not stop at merely reporting 2,856.

### A. ORIGINAL ASK and all four input dimensions

**QUESTION:** Given matrices **A (13×5), B (5×89), C (89×3), D (3×34)**, find (1) the minimum number of scalar multiplications required to compute **ABCD** and (2) the **exact multiplication order** achieving that cost. Do not compute the numeric contents of the product matrices.

**Prerequisite explained by the teacher:** An (a×b) matrix multiplied by a (b×c) matrix produces an (a×c) matrix and requires **a×b×c scalar multiplications** using ordinary matrix multiplication. Example: (2×3)×(3×2) gives (2×2) at cost 2×3×2=**12**. The middle dimensions must match.

For the original input, define **p=[13,5,89,3,34]**, because A has dimensions p0×p1, B p1×p2, C p2×p3, D p3×p4.

### B. WHY parenthesization matters (PPT p.569)

The numerical matrix product is associative, but intermediate matrix sizes change the operation count:

| Order | Cost calculation | Cost |
|---|---|---:|
| ((AB)C)D | 13×5×89 + 13×89×3 + 13×3×34 | 10,582 |
| (AB)(CD) | 13×5×89 + 89×3×34 + 13×89×34 | 54,201 |
| **(A(BC))D** | 5×89×3 + 13×5×3 + 13×3×34 | **2,856** |
| A((BC)D) | 5×89×3 + 5×3×34 + 13×5×34 | 4,055 |
| A(B(CD)) | 89×3×34 + 5×89×34 + 13×5×34 | 26,418 |

You could enumerate these five arrangements for four matrices, but the professor asks how to solve **larger chains without manually enumerating every parenthesization**.

### C. PPT recurrence and meaning of the subproblem

Define **C[i,j]** as minimum scalar multiplications for consecutive matrices **A_i ... A_j**; define **K[i,j]** as the best **split position k** for that interval. Individual matrices require zero multiplications, so **C[i,i]=0**.

~~~text
C[i,i] = 0
For i < j:
    C[i,j] = min over k=i..j-1 of
             C[i,k] + C[k+1,j] + p[i-1]*p[k]*p[j]
    K[i,j] = a k that attains the minimum
~~~

The three added costs are **(a)** the cost to build the left subchain, **(b)** the cost to build the right subchain, **(c)** the cost to multiply their resulting matrices. **k** does not mean a numerical matrix value: it means **where to place the split**.

### D. SOLVE — evaluate chain lengths 2, then 3, then 4

**Length 1:** C[1,1]=C[2,2]=C[3,3]=C[4,4]=0.

**Length 2:**
- C[1,2] = cost AB = 13×5×89 = **5785**; K[1,2]=1.
- C[2,3] = cost BC = 5×89×3 = **1335**; K[2,3]=2.
- C[3,4] = cost CD = 89×3×34 = **9078**; K[3,4]=3.

**Length 3:**
- C[1,3], split k=1: 0+1335+13×5×3 = **1530**; k=2: 5785+0+13×89×3 = **9256**. Choose **1530**, K[1,3]=1.
- C[2,4], split k=2: 0+9078+5×89×34 = **24208**; k=3: 1335+0+5×3×34 = **1845**. Choose **1845**, K[2,4]=3.

**Length 4:**
- C[1,4], k=1: 0+1845+13×5×34 = **4055**.
- C[1,4], k=2: 5785+9078+13×89×34 = **54201**.
- C[1,4], k=3: 1530+0+13×3×34 = **2856**.
- Therefore **C[1,4]=2856**, **K[1,4]=3**.

**Cost matrix C (only upper triangular entries are meaningful):**

| i \ j | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| 1 | 0 | 5785 | 1530 | **2856** |
| 2 | — | 0 | 1335 | 1845 |
| 3 | — | — | 0 | 9078 |
| 4 | — | — | — | 0 |

**Split-position matrix K:**

| i \ j | 1 | 2 | 3 | 4 |
|---|---|---:|---:|---:|
| 1 | — | 1 | **1** | **3** |
| 2 | — | — | **2** | **3** |
| 3 | — | — | — | **3** |
| 4 | — | — | — | — |

### E. SECOND QUESTION — recover the actual order from K (November 27 lecture pp.20–21)

The professor repeatedly asks which **k** to use, then makes a “break” in the A-B-C-D sequence:

1. Start at **K[1,4]=3**. Break **ABC | D**. Therefore the final operation multiplies the result of **ABC** by **D**.
2. Determine the **ABC** grouping from **K[1,3]=1**. Break **A | BC**.
3. Determine the **BC** grouping from **K[2,3]=2**. Break **B | C**; multiply **B×C first**.
4. Reassemble the breaks: **(A(BC))D**.

~~~text
ABCD
  K[1,4]=3   ->  (ABC) | D
  K[1,3]=1   ->  A | (BC)
  K[2,3]=2   ->  B | C

Actual multiplication order:
  1. B × C       cost 1335, dimensions 5×3
  2. A × (BC)    cost 195,  dimensions 13×3
  3. (A(BC)) × D cost 1326, dimensions 13×34
  TOTAL = 1335 + 195 + 1326 = 2856
~~~

**FINAL ANSWERS:** Minimum **2,856 scalar multiplications**, optimal parenthesization **(A(BC))D**.

**Source inconsistency:** In the big calculation on consolidated slide **p.570** (previous Chapter 5 slide p.75), one candidate for **C[2,4], k=2** contains incorrect printed dimension indices, even though the listed result 24,208 matches the correct expression **5×89×34+9078**. The correct general recurrence above is stated on the slide and independently verified; do not copy the wrong candidate's indices as an algorithm.

### F. Implementing the PPT idea

**[Explanatory implementation using original slide symbols, not a verbatim added PPT algorithm.]**

~~~text
MATRIX_CHAIN(p, n):
    for i = 1 to n: C[i,i] = 0
    for L = 2 to n:                     # length of matrix interval
        for i = 1 to n-L+1:
            j = i+L-1
            C[i,j] = INFINITY
            for k = i to j-1:
                q = C[i,k] + C[k+1,j] + p[i-1]*p[k]*p[j]
                if q < C[i,j]:
                    C[i,j] = q
                    K[i,j] = k
    return C, K
~~~

**Complexity:** O(n³) time over matrix count n; O(n²) storage for C and K. **Exam check:** Explain what C[1,4] means versus K[1,4], and show why K[1,4]=3 does NOT mean “multiply C×D first”.

---

## 5.18 Floyd–Warshall — November 27 classroom five-vertex, all-pairs example

**[TAUGHT: November 27 lecture pp.13–17; consolidated deck pp.577–586, same original slide example.]** The earlier guide marked this as “PPT-only.” That status is now resolved: the professor actually explains initialization, the **via-A** calculations, all intermediate vertices, the final matrix and O(V³) complexity.

### A. ORIGINAL QUESTION with every graph edge

**GIVEN:** A weighted **directed** graph on **A,B,C,D,E**, using exactly these direct edges from the lecturer's slide graph (consolidated p.579–580):

| Directed edge | Weight | Directed edge | Weight |
|---|---:|---|---:|
| A→B | 4 | A→D | 5 |
| B→C | 1 | B→E | 6 |
| C→A | 2 | C→D | 3 |
| D→C | 1 | D→E | 2 |
| E→A | 1 | E→D | 4 |

**ASK:** Find the shortest cost from **every vertex to every other vertex**, not just paths from one chosen source. Build initial 5×5 distance matrix and update it using intermediates **A, B, C, D, E in that order**. Output all five updated matrices and the final answer.

Unlike Bellman–Ford, this task asks for **all 25 ordered source/destination pairs**. It is not necessarily symmetric: E→A may have a different cost than A→E.

### B. THE CONCEPT — what exactly means “via intermediate k”?

For every source **i** and destination **j**, the currently known best route has value **dist[i][j]**. If we are allowed to travel **via k**, the candidate route's cost is **dist[i][k]+dist[k][j]**. Replace dist[i][j] only if this candidate is smaller.

~~~text
dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
~~~

**Example from the professor's via-A table:** Initially **C→B = ∞** because there is no direct C→B edge. But **C→A=2** and **A→B=4**, so via A costs **2+4=6**. Update **dist[C][B]=6**. This is why the route is not simply a lookup of direct edges.

### C. PPT p.586 algorithm — original loop order k then i then j

~~~text
Algorithm(G)
for k = 1 to |V| do
    for i = 1 to |V| do
        for j = 1 to |V| do
            if (dist[i][k] + dist[k][j] < dist[i][j]) then
                dist[i][j] = min(dist[i][j],
                                 dist[i][k] + dist[k][j])
~~~

**Before the loop:** Initialize dist[i][i]=0, direct edges to their actual weights, other entries to ∞. The PPT describes that initialization on consolidated p.578, rather than writing it inside Algorithm(G). In a real implementation, guard ∞ arithmetic against overflow.

### D. INITIAL DISTANCE MATRIX — what the first slide table means

**D⁽⁰⁾ (no intermediate vertex allowed):**

| From \ To | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 0 | 4 | ∞ | 5 | ∞ |
| B | ∞ | 0 | 1 | ∞ | 6 |
| C | 2 | ∞ | 0 | 3 | ∞ |
| D | ∞ | ∞ | 1 | 0 | 2 |
| E | 1 | ∞ | ∞ | 4 | 0 |

**How to read:** Row A/column D is 5 because direct A→D costs5. Row D/column A is ∞ because there is **no direct D→A**. Diagonal entries A→A, B→B etc. start at 0, since staying put costs zero.

### E. FIRST FULL UPDATE — allow paths via A only

**Question:** Which formerly unreachable pairs become reachable by allowing A as an intermediate?

- **C→B via A:** min(∞, C→A 2 + A→B 4)=**6**.
- **E→B via A:** min(∞, E→A 1 + A→B 4)=**5**.
- Other entries remain unchanged, because their via-A route is unavailable or not cheaper.

**D⁽ᴬ⁾ after considering A:**

| From \ To | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 0 | 4 | ∞ | 5 | ∞ |
| B | ∞ | 0 | 1 | ∞ | 6 |
| C | 2 | **6** | 0 | 3 | ∞ |
| D | ∞ | ∞ | 1 | 0 | 2 |
| E | 1 | **5** | ∞ | 4 | 0 |

The professor asks students to fill the first matrix using the formula and then repeat for all five candidate vertices. **A matrix per k** makes intermediate calculations auditable.

### F. REMAINING FOUR MATRICES, checked from the original slide edges

**D⁽ᴮ⁾ (after allowing A and B):**

| From \ To | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 0 | 4 | **5** | 5 | **10** |
| B | ∞ | 0 | 1 | ∞ | 6 |
| C | 2 | 6 | 0 | 3 | **12** |
| D | ∞ | ∞ | 1 | 0 | 2 |
| E | 1 | 5 | **6** | 4 | 0 |

**Explanation of two changes:** A→C becomes **A→B→C** cost4+1=5. C→E can go C→A→B→E for 2+4+6=12 using allowed intermediates A and B.

**D⁽ᶜ⁾ (after allowing A,B,C):**

| From \ To | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 0 | 4 | 5 | 5 | 10 |
| B | **3** | 0 | 1 | **4** | 6 |
| C | 2 | 6 | 0 | 3 | 12 |
| D | **3** | **7** | 1 | 0 | 2 |
| E | 1 | 5 | 6 | 4 | 0 |

**Why B→A becomes 3:** Via C: B→C=1 and C→A=2, so 1+2=3. **Why B→D=4:** via C, 1+3=4. **Why D→B=7:** via C, D→C=1 and C→B=6, total7.

**D⁽ᴰ⁾ (after allowing A,B,C,D):**

| From \ To | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 0 | 4 | 5 | 5 | **7** |
| B | 3 | 0 | 1 | 4 | 6 |
| C | 2 | 6 | 0 | 3 | **5** |
| D | 3 | 7 | 1 | 0 | 2 |
| E | 1 | 5 | **5** | 4 | 0 |

**Important class answer:** A→E was 10 via A→B→E. Routing via D gives **A→D→E =5+2=7**, so change 10→7. Also C→E improves from12 to **C→D→E=3+2=5**.

**D⁽ᴱ⁾ (after allowing all A,B,C,D,E):**

| From \ To | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 0 | 4 | 5 | 5 | **7** |
| B | 3 | 0 | 1 | 4 | 6 |
| C | 2 | 6 | 0 | 3 | 5 |
| D | 3 | 7 | 1 | 0 | 2 |
| E | 1 | 5 | 5 | 4 | 0 |

**E adds no further improvements**, so this is the **FINAL ANSWER**. The five intermediate matrices above were computed from the supplied graph and agree with the slide sequence.

### G. TWO FINAL-PATH CHECKS and directed-graph warning

- **A→E = 7** via **A→D→E = 5+2=7**.
- **E→A = 1** via the direct edge E→A.
- They are **not equal**: the graph is directed. Do not reflect entries across the diagonal as if the graph were undirected.
- **B→D = 4** via B→C→D =1+3=4.

**Compare to Bellman–Ford:** Bellman–Ford (§5.16) gives shortest paths **from one source** and runs in O(VE); Floyd–Warshall gives the entire V×V matrix and runs in **O(V³)** time, with **O(V²)** space for the matrix. It permits negative edge weights but assumes no negative cycle causes undefined shortest routes.

**Exam check:** Explain precisely why A→E becomes 7 during the **D** pass, why C→B becomes 6 during **A** pass, and why E→A can differ from A→E.

---

## 5.19 Updated PPT algorithm cross-reference — exact source slides restored

### IntegerMultiply — PPT p.49

**Input:** X=1234, Y=5678, n=4. **ASK:** Find the product by four half-size subproducts, as solved in §5.11. Below is the **slide's exact variable naming and numbered step sequence** in readable text.

~~~text
Algorithm IntegerMultiply(X, Y, n)
1. If n == 1:
       Return X * Y
2. Divide X and Y into two halves:
       X = A * 10^(n/2) + B
       Y = C * 10^(n/2) + D
3. Recursively calculate:
       P1 = IntegerMultiply(A, C, n/2)
       P2 = IntegerMultiply(A, D, n/2)
       P3 = IntegerMultiply(B, C, n/2)
       P4 = IntegerMultiply(B, D, n/2)
4. Calculate final product:
       Result = (P1 * 10^n) + ((P2+P3) * 10^(n/2)) + P4
5. Return Result.
End Algorithm
~~~

**Result check:** P1=672, P2=936, P3=1904, P4=2652; result **7,006,652**. The PPT p.50 also includes a C implementation and p.51 discusses **Karatsuba's three-multiplication improvement**: T(n)=3T(n/2)+O(n), or approximately O(n^1.585). This **is different from** the four-multiplication algorithm above, which takes O(n²) digit operations.

**Source-vs-code detail:** The professor's C sample determines each recursive digit length via countDigits, whereas the high-level p.49 recurrence simply passes n/2. Keep these as two related implementations, not one line-for-line C translation.

### Merge sort — exact PPT p.54 algorithm with its original variables

~~~text
MERGE_SORT(arr, beg, end)
if beg < end then
    mid = floor((beg + end) / 2)
    MERGE_SORT(arr, beg, mid)
    MERGE_SORT(arr, mid + 1, end)
    MERGE(arr, beg, mid, end)
END MERGE_SORT

Merge(arr, beg, mid, end)
    n1 = mid - beg + 1
    n2 = end - mid
    LeftArray  = copy arr[beg..mid]
    RightArray = copy arr[mid+1..end]
    i = 0; j = 0; k = beg
    while i < n1 and j < n2:
        if LeftArray[i] <= RightArray[j]:
            arr[k] = LeftArray[i]; i++
        else:
            arr[k] = RightArray[j]; j++
        k++
    while i < n1:
        arr[k] = LeftArray[i]; i++; k++
    while j < n2:
        arr[k] = RightArray[j]; j++; k++
~~~

**Faithfulness note:** The slide's copy loops are printed with endpoints such as “for i=0 to n1”, which could copy **one element too many** if interpreted inclusively. The implementation above uses the same **beg, mid, end, n1, n2, LeftArray, RightArray, i, j, k** variables, but expresses copies as correct half-open/inclusive array slices for executable safety. The recursion, compare and leftover-copy order matches the PPT.

### Slide p.53's full graphical example — a new exact question

**QUESTION [PPT p.53]:** Merge-sort **[38,27,43,3,9,82,10]**, splitting to singletons, then merging in sorted order.

**Given the original PPT diagram**, the left group is [38,27,43,3], the right group [9,82,10]. Its combining levels are:

- [38] and [27] → **[27,38]**.
- [43] and [3] → **[3,43]**.
- Merge those two left results → **[3,27,38,43]**.
- [9] and [82] → **[9,82]**; [10] stays a singleton.
- Merge right results → **[9,10,82]**.
- Final merge [3,27,38,43] and [9,10,82] → **[3,9,10,27,38,43,82]**.

**Final answer:** **[3,9,10,27,38,43,82]**. This seven-item question is directly grounded in the updated PPT; the separate eight-item exercise in §5.12 remains an explicitly supplementary practice problem.

---

## 5.20 Exam practice and source accuracy

### November 21 self-test — Q26–Q40, with complete answers

**Q26. In the original QuickSort exercise on PPT p.58, what are low, high, pivot and initial i?**

The nine elements have indices **0 through 8**. Hence **low=0**, **high=8**, **pivot=arr[8]=13**, and **i=low−1=−1**. The loop j runs from 0 to **7**.

**Q27. What is the array immediately after the first qualifying value in that exercise?**

At j=0, arr[0]=19>13, so no swap. At j=1, arr[1]=7≤13, set i=0 and swap indices 0 and 1. Array becomes **[7,19,15,12,16,18,4,11,13]**.

**Q28. After scanning all j, where is pivot 13 and which two regions must be recursively sorted?**

After moving 7,12,4,11 into the left region, i=3. Swap arr[4] with pivot arr[8]. Result **[7,12,4,11,13,18,15,19,16]**, pivot index **pi=4**. Recurse on **[0..3]** and **[5..8]**. Final sorted output is **[4,7,11,12,13,15,16,18,19]**.

**Q29. Why is a pivot's final position not necessarily the middle of the array?**

Partition places pivot according to its **rank among current subarray values**, not their index midpoint. With extremely high/low pivot, one side can contain n−1 keys and the other none.

**Q30. Compare QuickSort's best/balanced recurrence to its worst-case recurrence.**

Balanced: **T(n)=2T(n/2)+Θ(n)=Θ(n log n)**. One-sided splits: **T(n)=T(n−1)+Θ(n)=Θ(n²)**. Partition scanning is linear in both cases, but recursion shape differs.

**Q31. What repeated work does dynamic programming eliminate in Fib(5)?**

Naive recursion calls Fib(3), Fib(2) and smaller subproblems more than once. Tabulation stores F0=0,F1=1,F2=1,F3=2,F4=3,F5=**5**, calculating each index once.

**Q32. Difference between top-down memoization and bottom-up tabulation?**

Memoization is recursive: solve a subproblem the first time encountered and **cache** its result. Tabulation fills a table from base cases in dependency order, often iteratively. Both avoid recomputing identical subproblems.

**Q33. In the original 0/1 DP knapsack, what are items 3 and 4 and their total?**

Item 3 is weight **5**, value **18**; item 4 is weight **6**, value **22**. Combined weight **11** matches capacity; value **40** is the optimum.

**Q34. Calculate P[4,11] directly with the professor's recurrence.**

Skip item 4 → P[3,11]=25. Take item 4 → P[3,11−6]+22=P[3,5]+22=18+22=**40**. So P[4,11]=max(25,40)=**40**.

**Q35. Why is P[5,11] also 40 rather than 35?**

With item 5 (w7,v28), taking it gives P[4,4]+28=7+28=35. Skipping it preserves P[4,11]=40. Choose the higher **40** and do not select item 5.

**Q36. During DP backtracking, what means “current cell equals previous row”?**

For the slide's skip-on-tie policy, if P[i,j]=P[i−1,j], the optimal table value is achievable **without item i**. Move one row up (i←i−1). Otherwise select the item, subtract its weight from j, and move up.

**Q37. Why does the exact Bellman–Ford exercise need six passes?**

The graph has **V=7** vertices; shortest simple paths require at most **V−1=6** edges. Standard Bellman–Ford scans every edge at most six rounds, plus one extra cycle-check scan.

**Q38. What is the final shortest path from 1 to 7 in the original Bellman–Ford slide graph?**

Path **1→4→3→2→5→7**, weight **5−2−2−1+3=3**. The final distance array for vertices 1..7 is **[0,1,3,5,0,4,3]**.

**Q39. What is the difference between a negative edge and a negative-weight cycle?**

A negative edge is allowed in Bellman–Ford; it may represent an incentive/rebate. A source-reachable **negative cycle** can be traversed repeatedly to lower path cost without bound; the final extra edge scan detects improvements that indicate one.

**Q40. Which newly supplied topics were PPT-only rather than worked through in November 21's recording?**

**Matrix-chain multiplication (pp.73–76)** and **Floyd–Warshall all-pairs shortest paths (pp.82–91)** are present in the expanded PPT, but not fully developed in the supplied November 21 transcript. Their examples in §§5.17–5.18 are marked **PPT references**, not as completed classroom dry runs.

---



**Q1. What distinguishes a feasible solution from an optimal solution?**

A feasible solution satisfies all constraints. An optimal solution is feasible **and** gives the best objective value among feasible alternatives. A greedy strategy may be feasible yet suboptimal.

**Q2. Why can A→B (2) be a poor greedy road choice if A→C (4) is available?**

Because the rest of the route matters. In §5.2, A→B→D costs **12** while A→C→D costs **5**. Picking a locally cheap edge isn't a proof that the full path will be shortest.

**Q3. State one property needed to prove greedy optimality.**

The **greedy-choice property**: there exists an optimal solution containing the greedy first choice. Exchange arguments often establish this. Optimal substructure must also be compatible with subsequent choices.

**Q4. Are greedy, DP and divide-and-conquer the same algorithm?**

No. Greedy commits to local choices, divide-and-conquer splits and combines independent subproblems, and DP reuses results of overlapping subproblems. The lecture introduces the last two only as paradigms.

**Q5. What is the 0/1 knapsack optimum for A(10,60), B(20,100), C(30,120), W=50?**

Choose **B+C**, weight **50**, value **220**. Ratio-greedy picks A+B for 160, so ratio greedy is not guaranteed optimal in general 0/1 knapsack.

**Q6. What is fractional-knapsack optimum for the same inputs?**

Take **all of A and B**, plus **2/3 of C**, giving value **60+100+80=240** at weight 50. Greedy by descending value/weight is optimal under linear divisible-value assumptions.

**Q7. If capacity is 50 and an indivisible item weighs 30 but only capacity 20 remains, what can you do?**

In **0/1**, skip that item. In **fractional**, take **20/30** of it and earn the proportional fraction of its value.

**Q8. Why is “connected and cyclic” not the definition of a tree?**

A tree is connected and **acyclic**. Cycles invalidate the tree property. A tree spanning V vertices has V−1 edges.

**Q9. How does Kruskal reject an edge without tracing every path in the selected tree?**

Use a **disjoint-set/union–find** data structure. If FIND(u)==FIND(v), the vertices are already connected; the edge would create a cycle, so skip it.

**Q10. Why isn't the globally cheapest edge always eligible in Prim's next step?**

Prim can choose only edges connecting the current **visited** tree to an **unvisited** vertex. At initial vertex A in the example, BE1 isn't eligible because B and E are both outside visited.

**Q11. How many edges are needed in an MST on six vertices, and how much did our full worked graph cost?**

Exactly **5** edges; weight **13** in the **source-verified PDF p.31 Graph 1**.

**Q12. Can different MST trees have different total optimal weights for the same graph?**

No. They may contain different edge sets if ties allow multiple optimum trees, but all MSTs for a given weighted graph have the **same minimal total weight**.

### Additional questions Q13–Q25 (try before reading the answers)

**Q13. For professor's W=10 knapsack items A(5,30), B(4,20), C(6,24), D(3,17), which 0/1 greedy rule gives the highest value of the three?**

Highest absolute value first selects A+B, weight 9, value **50**. Ratio first selects A+D for **47** and smallest-weight first D+B for **37**. On this particular item table A+B is also truly optimal.

**Q14. In the same table, what is the value of taking 5/6 of C?**

C has full value 24; fractional value=(5/6)×24=**20**. Combined with A worth 30 gives **50** at capacity 10.

**Q15. Why is value/weight optimal for fractional knapsack but not generally for 0/1?**

A divisible lower-ratio item can be swapped out for an equal weight of higher-ratio material without breaking feasibility. An indivisible 0/1 item cannot be swapped in arbitrary weights; local ratio ordering may block a better combination.

**Q16. What is the actual 0/1 optimum of slide 13's 50-unit example with four items?**

**240** by items 1 and 4 (weights 10+40; values 60+180). The slide mistakenly calls 160 optimal. Fractional optimum is **250** under the slide's ratio strategy.

**Q17. For MST slide 31 Graph 1, list the selected Kruskal edges and total weight.**

BE1, BC2, AD3, EF3 and AB4 (or equal-weight tie-safe alternatives if valid), cost **13**, connecting all six vertices with five edges. The diagram has nine edges even though its caption says eight.

**Q18. In Prim starting at A on the same graph, why does BE1 not come first?**

Neither B nor E is yet **visited**; Prim's next edge must cross from the already visited tree to an unvisited vertex. Initial eligible cheapest is **AD3**, then AB4, then BE1.

**Q19. What is the difference between distance[v] and weight(u,v) in Dijkstra?**

distance[v] is the **cumulative shortest-known source-to-v cost**, while weight(u,v) is the cost of one edge. Relaxation uses **distance[u]+weight(u,v)**.

**Q20. In slide 35 Graph 1, what is the shortest path A→F?**

**A→B→C→F**, cost **4+1+2=7**. E.g. A→D→E→F is 2+3+6=11 and is not as short.

**Q21. The professor scheduled T1 at slot 2. Why does T3, also with deadline 2, go into slot 1?**

Because slot 2 is taken and **finishing earlier than a deadline is legal**. Final slots [T3,T1,T5] and total profit **142**.

**Q22. Explain recurrence for classical recursive multiplication.**

Four half-size multiplications plus O(n) shift/add work: **T(n)=4T(n/2)+O(n)=Θ(n²)** in a simple digit-operation model. It is a multiplication algorithm, not prime factorization.

**Q23. Explain why merge sort takes Θ(n log n) for input size n.**

Each recursion level processes a total of n elements during merging, and splitting in halves gives approximately log₂ n levels. Base case is one element; temporary arrays cost O(n) extra space.

**Q24. In merge sort, if the left temporary array is finished while right still contains two values, what happens?**

Copy the remaining **two right values in their original order** into the output. Do not access past the left array's end or lose the remaining values.

**Q25. In quicksort with last pivot 5, what happens after first partition of [10,7,8,9,1,5]?**

With the Lomuto scheme, array becomes **[1,5,8,9,10,7]**, pivot 5 is fixed at index 1. Recursively sort the right partition. This is a supplementary full trace; the professor only briefly introduced quicksort in this lecture.

### Updated coverage and corrections (November 21 source refresh)

| Topic | PPT/source | Status |
|---|---|---|
| Greedy, knapsack, Kruskal/Prim and Dijkstra | PPT pp.7–37, earlier lectures | Covered; original problem values and algorithm order |
| Deadline task scheduling | PPT pp.38–41; Nov 14 | **Full original data now available**, including T2=19, T4=25 |
| Divide and conquer + integer multiplication | PPT pp.43–51; Nov 14 | Covered; original PPT code and Karatsuba note |
| Merge sort | PPT pp.52–56; Nov 14 | Covered; full seven-item slide example, exact algorithm and separate supplementary practice |
| QuickSort | PPT pp.57–64; Nov 21 | **Completed nine-item classroom partition**, three pivot-selection variants, performance |
| Dynamic programming & Fibonacci | PPT pp.65–72; Nov 21 | Covered with recurrence and stored table |
| 0/1 knapsack DP | PPT pp.92–94; Nov 21 | **Covered**, five-item complete DP table and backtracking, optimum 40 |
| Bellman–Ford | PPT pp.77–81; Nov 21 | **Covered**, all six edge-relaxation passes and negative-cycle check |
| Matrix-chain product | Consolidated slides pp.568–571; Nov 27 transcript | **Taught November 27**: full C/K table, optimal cost and split reconstruction |
| Floyd–Warshall | Consolidated slides pp.577–586; Nov 27 transcript | **Taught November 27**: original five-vertex graph and five update matrices |

**Source issues to recognize rather than memorize:** PPT p.13 calls a 160-value 0/1 selection optimal although value 240 is achievable; p.17 contradicts itself on increasing/decreasing weight; p.31 calls a nine-edge graph eight edges; p.60's first-pivot QuickSort code is not a correct general implementation; p.69 Fibonacci tabulation has inconsistent control flow; p.75 contains an inconsistent matrix dimension term.

**What to study next:** First revise §5.13 and §§5.14–5.16 (the November 21 lecture). Then revise §§5.17–5.18 as the November 27 continuation, including original PPT problems and complete answers. Every original question has supplied inputs, algorithms, step-by-step answers and verification. Next lecture material should append to this same master chapter file.
