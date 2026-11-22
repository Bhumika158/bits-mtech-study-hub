# DSA — EC2 Master Textbook

**One canonical, self-contained learning guide per chapter.** A new reader should find the original question and complete input data before any algorithm or solution.

## Chapters

1. **[Chapter 4 — Dictionaries, Hashing, Bloom Filters, BST, AVL, Rank/Range and k-d Trees](CHAPTER-04.md)** — finished through the October 31 lecture.
2. **[Chapter 5 — Algorithm Design Techniques](CHAPTER-05.md)** — material taught through the **November 21, 2026** recording, integrated with the updated **95-page Chapter 5 PPT generated November 21**:
   - Greedy algorithms, three 0/1 and fractional knapsack heuristics
   - Minimum spanning trees, Kruskal and Prim, original weighted graph
   - Dijkstra's algorithm, full distance/parent dry runs
   - Task scheduling: **complete original input**, including T2 profit 19 and T4 profit 25
   - Divide-and-conquer, integer multiplication, merge sort, original PPT algorithms
   - **QuickSort:** original nine-element pivot-13 classroom trace, j/i pointer updates, recursive regions and complexity
   - **Dynamic programming:** Fibonacci and 0/1 knapsack with full **5 × 11 capacity** DP table and backtracking to items 3 and 4 (value 40)
   - **Bellman–Ford:** original seven-vertex graph, six relaxation passes, shortest paths and negative cycle detection
   - **PPT-only supplementary reference:** matrix-chain multiplication and Floyd–Warshall, not claimed as fully taught during the November 21 class
   - Worked solutions, error/correction ledger, and exam practice

## How to study

For each topic, follow **question → original given inputs → precise ask → PPT algorithm → each iteration → final answer → independent validation**. For concepts with slide-only coverage or source errors, labels identify the distinction. The guide is written to avoid dependence on watching videos or opening the slides.

## Source integrity

- Original Chapter 4 slides and class transcripts are covered in [Chapter 4](CHAPTER-04.md).
- Chapter 5 incorporates class transcripts from October 31, November 14 and November 21 and the latest 95-page PPT.
- Errors found in slide pseudocode/results are flagged, not silently presented as runnable algorithms.
- One complete master file is retained per chapter. New content from later lectures extends the same file.

[Optional Python reference for earlier AVL/Bloom topics](reference_code.py).

[Return to study hub](../../README.md).
