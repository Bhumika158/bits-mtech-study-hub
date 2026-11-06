# Chapter 4 — Living coverage tracker

**Shared source:** `Chapter-4_To be uploaded.pdf`, 118 PDF pages, exported Oct 23, 2026; provisional and potentially updated later. **Do not equate slides present with lectures taught.**

**Sessions imported:** 2. **Syllabus:** not supplied. **Video-only demonstrations:** not independently reviewed.

| Slide chapter | Page range | Lecture | Content status | Learner status |
|---|---:|---|---|---|
| 4.1 Dictionary ADT & uses | 4–12 | 01 / Oct 3 | Draft study notes + implementation reference | Studied; practice checkpoint done |
| 4.2 Hash tables: collision, chaining, load, rehash, probing | 13–45 | 01 / Oct 3 | Draft study notes + implementations | Studied; practice checkpoint done |
| 4.3 Universal hashing | 46–47 | 01 / Oct 3 | Draft study notes | Studied; practice checkpoint done |
| 4.4 Bloom filters | 48–52 | 02 / Oct 10 | Draft notes, algorithms + professor's sizing homework (external solution tagged) | Not yet reviewed |
| 4.5 BST | 53–71 | 02 / Oct 10 | Draft notes, search/insert/delete + tree examples | Not yet reviewed |
| 4.6 AVL | 72–97 | 02 / Oct 10 | Introduced, draft pseudocode + four rotations; professor to revisit | Not yet reviewed |
| 4.7 Rank / range queries | 98–105 | — | Not yet lectured in supplied transcripts | Not started |
| 4.8 k-d trees | 106–117 | — | Not yet lectured in supplied transcripts | Not started |

## Known concerns

- Slide edition is provisional; compare an updated PDF rather than overwriting existing study references.
- Oct 10 transcript initially called Oct 9 by user — use file's recording date provisionally.
- AVL figure correction: professor mentions missing `10`, near a reference to slide 83.
- Bloom filter `m` and `k` sizing is explicit instructor homework; supplied formulas are **supplementary**, not in the lecture's solved examples.
- Notes are source-mapped drafts, **not verified transcripts or professor-approved content**.

## Next session import

Read next transcript from its start, identify lecture-introduced vs review content and the **last actual topic taught**. Reuse the same Chapter 4 slides. If a later lecture revisits AVL, link to these notes and update a consolidated chapter reference only when the chapter is finished.

## Revision priorities

1. Bloom false-positive vs false-negative examples, and safe deletion limitation.
2. BST search/insertion/deletion, inorder successor, effects of insertion order.
3. LL, RR, LR, RL rotations, plus AVL insertion/deletion bottom-up height maintenance.
4. Do not treat later rank/range/k-d slides as Session 02 covered.

## Deep-reference revision (2026-11-06)

- [Beginner foundations](FOUNDATIONS.md), [45-question FAQ](FAQ.md), and [accuracy log](chapter-04-accuracy-log.md) published.
- [Session 01 expanded textbook](session-01-2026-10-03/textbook.md) and [full worked exam solutions](session-01-2026-10-03/exam-solutions.md) published.
- [Session 02 expanded textbook](session-02-2026-10-10/textbook.md) and [full worked exam solutions](session-02-2026-10-10/exam-solutions.md) published.
- Professor's Bloom filter **number of hashes / bits** open homework is explicitly answered and labeled supplementary.
- [Runnable, independently reviewed Python reference](reference_code.py) includes AVL insertion, deletion, successor key+value handling, rotations, BST invariants and Bloom parameter formulas. Tested locally with representative rotations and deletions.
- **Open verification:** Image-only algorithm panels must still be matched line by line to the final corrected slide version. The material is self-contained for studied concepts, but cannot guarantee that every possible examination question is covered.
- Existing learner assessment remains **Session 01 studied**, **Session 02 not yet self-tested**. Publishing deeper notes does not imply new mastery.
