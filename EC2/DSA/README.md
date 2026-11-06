# EC2 DSA — Self-contained master reference (Chapter 4)

**Purpose:** Learn, practise and revise without replaying lecture videos. Content based on the two uploaded session transcripts and provisional shared 118-page Chapter 4 slide PDF; supplementary derivations and corrections are clearly labeled. This repository is **not an official BITS textbook**.

## Begin here

1. **[Start from fundamentals](FOUNDATIONS.md)** — no prior lecture notes needed: dictionary ADT, array/tree terminology, complexity, hashing and probability.
2. **[Session 01 full textbook — Dictionary ADT & hashing](session-01-2026-10-03/textbook.md)** — collision handling, chaining, rehashing, all open-addressing methods, universal hashing.
3. **[Session 01 full exam solutions](session-01-2026-10-03/exam-solutions.md)** — key-by-key traced table operations, tombstones, quadratic coverage, universal hashing and amortized resizing.
4. **[Session 02 full textbook — Bloom, BST and AVL](session-02-2026-10-10/textbook.md)** — definitions, search/insert/delete, rotations, worked analysis, and **complete Bloom sizing homework derivation**.
5. **[Session 02 full exam solutions](session-02-2026-10-10/exam-solutions.md)** — Bloom bit patterns and sizing, BST three deletion cases, AVL rotations and deletion.
6. **[Runnable reference code](reference_code.py)** — Python AVL dictionary with tested rotations/unique-key insert/deletion and Bloom design formulas.
7. **[45-question concept FAQ](FAQ.md)** — common beginner misconceptions, exam traps and answers.
8. **[Accuracy and corrections register](chapter-04-accuracy-log.md)** — slide-40 hashing correction, AVL diagram missing node, copied-successor-value fix, source version checks.
9. **[Living Chapter 4 progress tracker](chapter-04-progress.md)** — what the actual lectures covered versus what's still deferred.

## Session source files and compact revision

| Session | Recording date | Topics | Additional references |
|---|---|---|---|
| [01](session-01-2026-10-03/textbook.md) | Oct 3, 2026 | Dictionary, hash table, chaining, load factor, rehashing, linear/quadratic/double probing, universal hashing | [Pseudocode](session-01-2026-10-03/implementation-algorithms.md) · [Revision sheet](session-01-2026-10-03/revision-sheet.md) · [Original sources](session-01-2026-10-03/sources.md) · [Audit](session-01-2026-10-03/coverage-audit.md) |
| [02](session-02-2026-10-10/textbook.md) | Oct 10, 2026* | Bloom filters, BST, AVL introduction | [Pseudocode](session-02-2026-10-10/implementation-algorithms.md) · [Revision sheet](session-02-2026-10-10/revision-sheet.md) · [Original sources](session-02-2026-10-10/sources.md) · [Audit](session-02-2026-10-10/coverage-audit.md) |

*User described the lecture as Oct 9, but recording metadata says Oct 10. This is recorded in the provenance log.

### Recommended learning route for a first-time reader

- **Understand:** Read one textbook section at a time and explain it aloud without looking.
- **Trace:** Write out a hash table or BST/AVL tree operation on paper.
- **Implement:** Follow the session algorithm reference and run the test code.
- **Practise:** Answer exam questions *without* reading the solutions, then check your reasoning against the full answer.
- **Revise:** Use short revision sheets and return to flagged weak areas.

### Status and boundaries

| Item | State |
|---|---|
| Foundation explanations and Session 01–02 deep study guides | **Published** |
| Implementation reference and two full worked-solution sets | **Published** |
| Professor's Bloom-filter open homework (choose m and k) | **Answered with derivation; explicitly supplementary** |
| Original image-only diagrams matched line-by-line to the *final* updated lecture slide version | **Still requires updated slides / verification** |
| Session 02 AVL mastery | Introduced; professor promised next-session review |
| Rank/range and k-d trees | Present later in shared deck but **not established as taught in first two sessions** |

**Accuracy policy:** Source-supported, supplementary, and unresolved are separately labeled. Please report any discrepancies as issues for the next revision rather than losing them in old chats. The original lecture videos and university deck stay outside GitHub in access-controlled storage.
