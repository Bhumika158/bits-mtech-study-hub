# Session 02 — Bloom Filters, BSTs and Introduction to AVL Trees

**Source-mapped draft.** Recording labeled **2026-10-10**, 1h 39m 7s, although initially described as Oct 9. Same provisional Chapter 4 slide deck spans multiple sessions. Distinguish **lecture-taught material** from supplementary commentary.

## 0. Recap: earlier hashing concepts
**Lecture recap, slides 13–47.** Dictionary stores key→value; hashing aims at fast lookup. Collision handling includes separate chaining and open addressing (linear, quadratic, double hashing). Rehashing redistributes a table when grown. Universal hashing chooses from a family. This was **revision of Session 01**, not new content.

## 1. Bloom filter (slides 48–52; transcript pp. 3–10)

A **Bloom filter** is a compact probabilistic *membership* structure, not a dictionary. It stores **bits**, not the actual key–value records. In the professor's example, inserting `cat` with three hash functions yields bit positions 2, 5 and 8, and sets them to 1. Inserting `dog` yields positions 1, 5, 7. A later query evaluates the **same** hash functions.

- If **any queried bit is 0**, the item is **definitely absent**.
- If **all queried bits are 1**, the item is **possibly present**, and the original data structure must still confirm it.
- **False positives** can occur when different inserted keys collectively set all the queried positions of a non-inserted key.
- **False negatives do not occur** in a correctly used conventional Bloom filter with only insertion and query, and consistent hashing. Do not apply this guarantee after unsafe bit clearing.
- You **cannot safely delete** an arbitrary inserted key merely by clearing its bit positions, since those bits may also represent other inserted keys.
- The professor explains that changing an associated **value** in the underlying dictionary does not alter the Bloom membership test for its **key**.

**Application explained in the lecture:** First ask Bloom filter about key membership. If negative, skip an expensive dictionary/database lookup. If positive, perform the real lookup to eliminate false positives. Fast prefilter + exact lookup.

**Professor's homework/open question:** how many independent hash functions (`k`) should be used, and how many bits (`m`) allocated, given the expected number of inserted items (`n`)? The transcript leaves this to students. Any external sizing equations should be labeled *supplementary*, not taught.

## 2. Binary Search Tree (BST) (slides 53–71; transcript pp. 11–19)

A BST is a binary tree satisfying the **ordering invariant**: with unique dictionary keys, every key in the left subtree is smaller, and every key in the right subtree is larger, **at every node**. Professor clarified that generic trees might define duplicate-key policies, but this dictionary implementation rejects duplicate keys.

### Search
Start at root; if equal, return value; if `target < node.key`, go left; else go right. Continue until found or NULL. Search visits only one root-to-leaf path.

### Insert
Same comparisons as search. When the required child reference is NULL, create and attach a new node. Duplicate key is rejected under the classroom dictionary policy.

### Delete — three mandatory cases
1. **Leaf:** remove directly.
2. **One child:** connect the child's subtree to the parent in place of the removed node.
3. **Two children:** find **inorder successor** (minimum in right subtree), use that key/value in the target and remove the successor from its old location. The instructor demonstrates a replacement `50 → 60` in one example.

**Inorder traversal (left, root, right) gives keys in increasing order** for unique-key BSTs. To find the successor of a node **that has a right subtree**, walk to the *leftmost* node in that right subtree. Instructor examples include successor of 30 → 35 and successor of 50 → 55 in a larger tree.

**Representations:** pointer-based `node.left/node.right` vs array representation using `2i+1` (left) and `2i+2` (right) for zero-based indices as discussed in class. An array may waste space for sparse/skewed trees (**supplementary observation**).

**Performance:** depends on height `h`. Search/insert/delete are `O(h)`: approximately `O(log n)` for balanced shapes, but `O(n)` when skewed. Inserting sorted keys 10,20,30,... produces a right-leaning BST. The professor used this to motivate AVL balancing.

## 3. AVL trees (slides 72–97; transcript pp. 19–30)

An **AVL tree is a self-balancing BST**. Same ordered-key rule, plus at each node:

`BF(node) = height(left subtree) - height(right subtree)`

Acceptable balance factors **-1, 0, +1**. Insertions/deletions may change subtree heights. Rebalance by **rotations**, preserving key ordering and keeping height logarithmic.

### Four insertion imbalance patterns (slides 78, 83–85)
| Pattern | Heavy path | Required action |
|---|---|---|
| LL | left of left | single **right** rotation |
| RR | right of right | single **left** rotation |
| LR | right of left | **left** rotate left child, then **right** rotate ancestor |
| RL | left of right | **right** rotate right child, then **left** rotate ancestor |

### Insertion and deletion workflows
- **Insert:** perform ordinary BST insertion; walk back along ancestors, update heights, compute balance factors, select appropriate rotation(s) and update references and heights.
- **Delete:** perform the three-case BST deletion; walk back up updating heights and rebalancing wherever needed. Deletion can require rebalancing **multiple ancestors**.
- **Search:** same logic as BST, but bounded by AVL's `O(log n)` height.

**Lecture's examples:** ascending insertion 10,20,30 requires left rotation; further ascending keys prompt additional rotations. Professor also walks through insertions and deletions in other trees. At one point, he explicitly identifies a **missing 10** in the presented AVL diagram (transcript near the discussion of slide 83). Treat exact trees from the provisional slide deck as **needing visual review**.

**Professor's explicit plan:** return to AVL in next lecture, after students study the rotations and attempt additional exercises. Mark AVL as **introduced and practised**, not chapter-complete.

## 4. Explicitly deferred / unverified as Session 02 material

- **Rank/range queries (slide pp. 98–105)** and **k-d trees (106–117)** appear in the same deck but are **not established as taught** in this transcript. Do not include them in Session 02 mastery or exam revision as lecture-covered topics.
- Bloom filter sizing formulas and advanced variants are not given in this lecture; do not mislabel supplementary material as professor content.

See [implementation algorithms](implementation-algorithms.md), [worked examples](worked-examples.md), [practice questions](practice-questions.md), [rapid revision](revision-sheet.md), [coverage audit](coverage-audit.md).
