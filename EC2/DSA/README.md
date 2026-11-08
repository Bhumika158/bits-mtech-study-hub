# DSA — EC2 Master Textbook

## Read one file, in order

**[Chapter 4 — Complete Learning Guide](CHAPTER-04.md)**

This is the **single authoritative learning document** for the first three lecture sessions. It contains all of the explanations, implementation algorithms, numerically worked examples, solved homework, examination practice and answers, and source-quality warnings.

**Chapter 4 learning sequence:**

Dictionary basics → Hash Tables → Separate Chaining → Load Factor → Rehashing → Open Addressing (Linear, Quadratic, Double) → Universal Hashing → Bloom Filters → BST → AVL → Practice and Revision.

The Bloom section teaches how to choose **the number of hash functions**, first through a 10-bit toy example, then the trade-off between too few/too many hashes, an actual k-versus-error table, mathematical derivation, and sizing examples.

### Supplementary executable material

[Python reference algorithms](reference_code.py) — AVL insertion, deletion, rotations, invariant checks, and Bloom filter capacity calculations. This script is optional; it is **not** needed to read the teaching chapter.

### Source status

- **Session 01 recording label:** October 3, 2026 — dictionaries, hashing and universal hashing.
- **Session 02 recording label:** October 10, 2026 (initially described as October 9) — Bloom filters, BST and introductory AVL.
- **Session 03 recording label:** October 24, 2026 — AVL rotation mechanisms, 10 left/right rotation exercises, recursive insert, traced inserts 28/27/26, and a deletion recap. Integrated into sections 4.6.9–4.6.18 of the same guide.
- The same 118-page provisional Chapter 4 slide deck is used across sessions. **Rank/range and k-d trees** are not yet established as taught in the supplied sessions. AVL was revisited in Session 03; the instructor closed that recording with a deletion overview rather than a complete new deletion example.
- All open questions, provisional slide issues and supplementary derivations are described **in the Chapter 4 guide itself**, not scattered across additional Markdown files.

We will append later sessions to this same chapter while preserving Git history. [Back to study hub](../../README.md).
