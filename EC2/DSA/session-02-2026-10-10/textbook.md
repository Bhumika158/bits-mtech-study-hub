# Session 02 — Detailed teaching guide: Bloom filters, BST, AVL

**Source status:** Lecture recorded **October 10, 2026**, according to uploaded transcript, despite initially being described as October 9. Uses the shared provisional Chapter 4 PDF (Oct 23 export). [LECTURE] indicates material from transcript/slides, [SUPPLEMENT] indicates independent expansion, and [NEEDS CHECK] flags uncertain visuals.

**Navigate:** [Foundations](../FOUNDATIONS.md) · [Implementation algorithms](implementation-algorithms.md) · [Worked examples](worked-examples.md) · [Exam solutions](exam-solutions.md) · [Revision](revision-sheet.md).

## 1. Bloom filters — a fast test of possible membership

**[LECTURE: PDF pages 48–52, transcript pages 3–10]**

### Problem and motivation

Suppose a dictionary stores millions of keys, and searching a missing key requires expensive disk or network work. A Bloom filter is a compact bit-array that can tell you with certainty when a key is **not** among those recorded, while sometimes returning **possibly present** for an absent key. It is therefore a *prefilter*, not a replacement for the dictionary. It stores no actual values and does not recover the original keys.

### Construction and search

Start with m bits, all zero, and k index-producing hash functions. Insert a key by computing its k indices and setting each addressed bit to 1. Query by calculating the same k indices:
- If **one or more required bits are 0**, the key is **definitely absent**, assuming the filter is maintained correctly.
- If **all required bits are 1**, the key is **possibly present**; perform an exact lookup to confirm.

The professor gives these positions:
- cat → 2,5,8
- dog → 1,5,7

After inserting both, set bits are {1,2,5,7,8}. [SUPPLEMENT] An uninserted word with indices 1,5,8 would be reported possibly present, a **false positive**. An uninserted word with an index 0 would be definitely absent.

A **false positive** is a positive answer for an absent key; a **false negative** is a negative answer for a present key. The classical insertion-only Bloom filter has false positives but **no false negatives**, provided hashing is consistent, no bits are incorrectly cleared, and state remains intact.

### Why not just delete a key?

Both cat and dog set bit 5. Clearing cat's bit 5 would make dog look absent. This demonstrates why simple deletion is unsafe. [SUPPLEMENT] Counting Bloom filters replace single bits with counters and support deletion under different assumptions and memory cost.

Updating only a dictionary **value** does not change the Bloom membership of the key; replacing/deleting the key needs a compatible filter update or rebuild.

### Combining exact and approximate lookup

A correct pipeline: test Bloom first; if it says definitely absent, return NOT_FOUND without querying expensive storage; if it says possibly present, look up in the authoritative dictionary/database and return its exact result.

**When is it useful?** When negative queries are common and the definitive lookup is expensive. It is less attractive when the lookup is already very cheap or when keeping the filter current is costly.

## 2. Answer to the professor's open Bloom-filter homework [SUPPLEMENT]

The professor explicitly asks: **(1) how many hash functions, and (2) how many bits are needed?** He notes that the expected number of keys also matters. The mathematical answer here is *supplementary research*, not something claimed as taught on those slides.

Definitions: n = anticipated inserted keys, m = bit count, k = number of hash functions, p = desired false-positive rate.

After k*n effectively uniform bit-setting attempts, the probability a bit remains zero is:

\[
(1-1/m)^{kn}\approx e^{-kn/m}.
\]

Therefore, the approximate probability all k positions of an absent key are set is:

\[
\boxed{p\approx(1-e^{-kn/m})^k}.
\]

The k minimizing this approximate false-positive probability for fixed m and n is:

\[
\boxed{k_{\mathrm{opt}}\approx (m/n)\ln 2}.
\]

At that k, approximately half the bits are set. Solving for m with a target p gives:

\[
\boxed{m\approx -n\ln(p)/(\ln 2)^2}.
\]

**Worked example:** Store n=1,000,000 keys and target p=1%=0.01. Then m≈9,585,059 bits, or about 1.20 MB of raw bit storage, and k≈6.64, rounded to 7 hash functions. Check actual results with the implementation because these are approximations and hashes are rarely perfectly independent.

**Reasoning:** Increasing n fills more bits; lowering p costs more bits (and usually more hash operations). Making k arbitrarily large is not always beneficial because the bits become too saturated. The error probability refers to *absent keys queried*, not all queries indiscriminately.

## 3. Binary Search Trees (BST)

**[LECTURE: PDF pages 53–71, transcript pages 11–19]**

### Ordered tree invariant

A binary tree has at most two children per node. A BST additionally maintains the rule at **every node**: all keys in the left **subtree** are smaller, and all keys in the right **subtree** are larger, assuming unique keys. This is a *recursive* invariant, not a rule for immediate children only. The professor models a dictionary with unique keys; insertion of an existing key should be rejected or separately handled.

### Create a BST by insertion

Insert keys 50,30,70,20,40,60,80. Root=50; 30 branches left, 70 right; 20 left of 30, 40 right of 30, 60 left of 70, 80 right of 70.

Search 25: compare 50→30→20→NULL (right child of 20), so NOT_FOUND. Insert 25 following same path; attach it as the right child of 20. The comparisons also certify that 25 belongs in the left subtree of both 30 and 50.

### The three delete cases

1. **Leaf:** remove that node's parent reference.
2. **One child:** splice that child into the deleted node's place.
3. **Two children:** find the *inorder successor* (minimum key in the right subtree), copy its **key and value** into the deleted node's place, and delete the original successor node in the right subtree.

Example: deleting root 50 from the original tree uses successor 60. The successor is the leftmost node under 50's right child 70.

**Important:** Inorder traversal visits left subtree, node, then right subtree. On the original BST this yields 20,30,40,50,60,70,80 (sorted order). [SUPPLEMENT] Preorder is node/left/right, postorder is left/right/node; neither promises a sorted list for arbitrary BSTs.

### Why height determines complexity

Search, insert and delete follow a path proportional to tree height h: time O(h). If insert keys 10,20,30,40,50,60,70 in this order, a plain BST becomes a right-child chain; h is linear, and search can be O(n). A roughly balanced tree has logarithmic height and O(log n) searches. This motivated the next topic.

### Additional slide-only idea: balanced BST from sorted array

**[SLIDE: p. 61; not clearly described at length in transcript]** Pick the midpoint of a sorted input as root, recursively build the left half as its left subtree and the right half as its right subtree. This makes a balanced BST in O(n) time for an array of n sorted keys, assuming indexing O(1). The midpoint expression must be computed as start + (end-start)//2 to avoid overflow in integer languages.

## 4. AVL trees (self-balancing BST)

**[LECTURE: PDF pages 72–97, transcript pages 19–30]**

### What is balanced?

An AVL tree is a BST that also requires each node's **balance factor** to be -1, 0 or +1.

Define height(NULL)=0, height(leaf)=1; h(node)=1+max(h(left),h(right)). Balance factor BF(node)=h(left)-h(right).

An AVL can have unequal counts of nodes in its subtrees. The rule is about their **heights**, not equal numbers of records.

### Why rotations?

Insertion or deletion can raise the magnitude of BF above 1. Local *rotations* reconnect a small number of pointers so the BST's sorted ordering remains correct while height balance is restored.

For right rotation at node z, let y=z.left and T=y.right. Make y.right=z and z.left=T; update z's height, then y's height. Return y as the new local subtree root. Left rotation is the mirror transformation.

Never discard T: it may hold many keys. Rotation returns a new local root that must be connected to the ancestor.

### Four cases

| Heavy pattern | Repair | Mini insert example | Result |
|---|---|---|---|
| LL (left-left) | RIGHT rotate at unbalanced z | 30,20,10 | root 20, children 10 and 30 |
| RR (right-right) | LEFT rotate at z | 10,20,30 | same |
| LR (left-right) | LEFT rotate left child, RIGHT rotate z | 30,10,20 | same |
| RL (right-left) | RIGHT rotate right child, LEFT rotate z | 10,30,20 | same |

Inside patterns LR/RL need two rotations; the first changes an inside case into an outside case, and the second repairs it. See the pseudocode and exercises for every pointer update.

### Insert and delete procedures

**AVL INSERT:** Ordinary BST insertion, then walk back toward root, updating heights and BF. If imbalanced, select rotation based on child balance, repair, and return the new local root.

**AVL DELETE:** Ordinary BST deletion (same three cases) followed by height updates and rotations on the way back. Deletion may require balancing at **multiple ancestors**.

**Dictionary correctness:** The slide p. 96's pseudocode for deleting a two-child node explicitly copies successor.key but does not show successor.value. To keep a key–value dictionary correct, copy **both key and value**. This is our audited correction, not a claim that the lecturer said so.

A correct AVL maintains h=O(log n); worst-case search, insert and delete are O(log n), unlike an unbalanced BST's O(n).

## 5. Instructor warnings and content not yet taught

- The professor said he would revisit AVL in the **next class**. Record AVL here as introduced and practised, *not finished for the chapter*.
- The professor verbally noticed a **missing 10** in an AVL slide/example close to the reference to slide 83. Do not memorize exact slide-tree layouts blindly.
- The Chapter 4 PDF later covers rank/range and k-d trees (pp. 98–117). They do **not** belong in this session without new transcript evidence.
- Bloom formulas above are **supplementary completed homework**, separate from lecture-derived text.

## 6. Exam traps and self-check

- Bloom positive only says *possibly*, not definitely, present.
- Bloom filter is not a dictionary and stores no associated values.
- A classic filter cannot delete by simply clearing shared bits.
- BST comparisons apply to *entire subtrees*, not just direct children.
- Two-child delete must maintain both key and associated value.
- Inorder successor is the leftmost of the right subtree when the target has a right subtree.
- AVL balancing is measured by heights, not counts.
- LL/RR and LR/RL represent heavy-side patterns; corrective rotations may be in the opposite direction.
- AVL delete can rebalance several ancestors.

**Completion challenge:** Derive Bloom m and k for n and p, trace one BST two-child deletion, draw all four AVL patterns, and explain how height changes determine O(log n).
