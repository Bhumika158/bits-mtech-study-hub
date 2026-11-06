# Chapter 4 — Accuracy, unresolved issues, and source provenance

This file prevents the master repo from silently turning a transcript error, typo or later assistant inference into "lecture fact."

## Source versions

| Item | Evidence | Use |
|---|---|---|
| Chapter 4 slide deck | 118-page provisional PDF, generated 2026-10-23 | Shared source for *multiple* lectures, not proof all topics covered by Session 01 or 02 |
| Session 01 transcript | Recording label 2026-10-03, duration 1h42m53s | Covers dictionary, hash tables, collision strategies, universal hashing |
| Session 02 transcript | Recording label 2026-10-10, duration 1h39m7s | Covers Bloom filters, BST and introduction to AVL; professor plans AVL revisit |
| Actual class date | User described Session 02 as Oct 9 | **Unresolved** against recording label Oct 10; directory uses recording date |

## Issues that must remain visible

| ID | Location | Problem | Handling |
|---|---|---|---|
| ERR-01 | Around slide p. 40, double-hashing example | Professor explicitly indicated the example needs a correction; original figure needs comparing with corrected deck | Do **not** reproduce slide result as verified. Independently checked examples in Session 01 are clearly distinguished |
| ERR-02 | AVL example around reference to slide 83 | Professor noticed a missing node 10 in slide/tree explanation | Mark exact lecture diagram **NEEDS CHECK**. Construct separate valid examples with invariant tests |
| ERR-03 | Slide p. 96, AVL_DELETE two-child case | Pseudocode shows copying successor.key but not successor.value | In a dictionary storing key–value pairs, replacement must copy **both**; reference code fixes this |
| ERR-04 | Slide p. 61, SortedArrayToBST midpoint formula | Extracted expression appears as "mid=start+end/2", ambiguous or incorrect without grouping | Standard correct calculation is start+(end-start)//2; flagged as corrected supplementary form |
| ERR-05 | Bloom bit-array sizing | Professor left optimum k, m relative to n as **student questions** | Completed with explicit derivation, assumptions and calculations in Session 02 textbook and exam solutions; tagged SUPPLEMENT |
| ERR-06 | Transcript recognition | Auto-transcription sometimes mishears technical terms and numbers | Mathematical/algorithm definitions cross-checked against slide; ambiguous original narrations not quoted as certain |
| ERR-07 | Chapter continuing | Slides pp. 98–117 show rank/range and k-d trees | **Not included as taught by the first two sessions**; await next transcript |

## Corrections to earlier short notes

- Rehashing is resizing/redistribution, **not** a separate open-addressing probe technique.
- Separate chaining may store multiple records in a bucket; open-addressing inserts in other table slots.
- A search must compare the actual key: identical hash index ≠ identical key.
- **Expected O(1)** hashing performance is not an unconditional worst-case guarantee.
- An AVL balance factor uses **height** difference, not difference in number of descendants.
- When professor verbally states all BST deletions with two children use the successor, that describes his method; an in-order *predecessor* also can produce a correct BST if the algorithm is consistent (supplementary alternative).
- When a Bloom filter reports "possible", it should be checked against exact storage, not accepted as conclusive.

## Verification requirements

1. **Source scope:** Check each session's start/end in transcript; identify recap versus new work.
2. **Slide text:** Extract definitions and numerical tables directly; inspect image-only algorithm/figure pages visually.
3. **Math:** Recalculate all example indices, balance factors, Bloom size formulas.
4. **Implementation:** Run algorithm reference tests against insertion, deletion, duplicate keys, rotations, and invariants.
5. **Provenance:** Tag lecture-derived statements, supplementary additions and unresolved discrepancies.
6. **Completeness:** Every professor-assigned open question gets a linked, clearly sourced answer; if no reliable answer is available, mark unresolved rather than pretend.
7. **Maintenance:** New slide versions get a new source version and a diff. Never silently overwrite evidence.

## Remaining work to call the chapter fully verified

- Compare the professor's corrected/revised slide deck when available.
- Verify all image-only original flowcharts line-by-line against the final slides, not just equivalent reconstructed pseudocode.
- Acquire any video-only demonstration needed to settle unclear AVL diagrams.
- Distinguish **content completeness** from **the student's ability to solve problems**; only the student can confirm mastery through practice.

These unresolved visual-version checks do **not** invalidate independently tested standard algorithms, but mean the course-specific image transcription is not fully verified.
