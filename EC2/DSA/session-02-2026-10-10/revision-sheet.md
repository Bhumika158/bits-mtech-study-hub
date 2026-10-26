# Session 02 — Rapid Revision (5–10 minutes)

## New topics introduced
**Bloom filters → BST → AVL.** Lecture begins with Session 01 hashing recap, then advances into Chapter 4.

### Bloom filter (slides 49–52)
- m-bit array, k hash functions; insert key → set all k selected bits to 1.
- Query any zero bit → **definitely absent**; all bits one → **possibly present**.
- Can yield **false positives**, not false negatives under conventional insert/query-only assumptions.
- Standard Bloom cannot safely delete by clearing overlapping bits.
- Use as a **prefilter** before an expensive exact dictionary/database lookup.
- Instructor's open homework: how many bits m, how many hashes k, given expected input count n? Supplementary: `k≈(m/n)ln2`, `m≈-n ln(p)/(ln2)^2`, with target false-positive rate p.

### BST (slides 53–71)
- Recursively: all keys left < node < all keys right (unique keys).
- SEARCH / INSERT follow one branch per comparison; complexity **O(h)**.
- DELETE: (0 child) unlink; (1 child) splice child; (2 children) replace with **inorder successor** = leftmost of right subtree and remove old successor.
- Inorder traversal yields sorted keys.
- Balanced h≈log n → O(log n); skewed h≈n → O(n). Insertion order matters.

### AVL (slides 72–97)
- Self-balancing BST; `BF=height(left)-height(right)`; must stay -1,0,+1.
- **LL → right rotate**, **RR → left rotate**.
- **LR → left child left rotate; then ancestor right rotate**.
- **RL → right child right rotate; then ancestor left rotate**.
- INSERT: BST insert → update heights bottom-up → rotate when |BF|>1.
- DELETE: BST delete → update heights and rebalance **all affected ancestors**; may rotate more than once.
- Search/insert/delete O(log n) when AVL invariant maintained.
- Professor plans additional AVL exercises/review in the next session.

### Exam traps
- Bloom "possibly" is not a definitive yes; don't call it a dictionary.
- BST invariant covers entire subtrees, not only immediate children.
- Successor rule requires right subtree; root replacement must retain all child subtrees.
- Rotations must reconnect the moved middle subtree and return the new subtree root.
- Different insert sequences give different *ordinary* BST shapes.
- **Not Session 02:** rank/range, k-d tree (on slides only).

### Source accuracy
Lecture date from recording = **Oct 10, 2026**, user described Oct 9; slides provisional. Instructor mentions a missing 10 in an AVL figure. Treat exact slide tree outputs cautiously.
