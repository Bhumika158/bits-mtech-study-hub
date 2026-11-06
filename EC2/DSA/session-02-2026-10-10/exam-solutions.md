# Session 02 — Exam questions with full reasoning and solved cases

**Original study exercises, not verified past BITS paper questions.** See [textbook](textbook.md), [implementation handbook](implementation-algorithms.md), [worked examples](worked-examples.md). Lecturer's Bloom sizing question is answered below; the equations are supplementary, not attributed to the lecturer.

## Q1. Insert keys in a Bloom filter and prove a false positive

Let m=10 bits, initially all zero, with three hashes per word. cat hashes to [2,5,8], dog to [1,5,7].

**Inserting cat:** set bits 2,5,8 → active {2,5,8}.
**Inserting dog:** set 1,5,7 → active {1,2,5,7,8}.
**Query absent cow:** Suppose cow hashes to [1,5,8]. All three are one, so the Bloom filter returns POSSIBLY_PRESENT, even though cow was never inserted. That is a **false positive**.
**Query absent fox:** Suppose fox hashes to [0,2,5]. Bit 0 is zero, so fox is DEFINITELY_ABSENT.

**Why no false negatives (under classical conditions)?** When x is inserted, all its hashed positions are set to one. Later insertion only sets more bits, so those positions remain one. Only unsafe deletion, changed hash rules, or corrupted state can break this argument.

**Why no simple deletion?** Cat and dog share bit 5. Clearing bit 5 for cat could cause a dog query to return absent.

**Source:** Transcript pp. 3–9, shared PDF pp. 49–52. The illustrative cow/fox positions are constructed exercises.

## Q2. Derive optimum number of Bloom hash functions and bit count

**Question:** Plan a Bloom filter for n=10,000 distinct keys with target p=0.01. Find m and k.

**Solution:**
1. Approximate false-positive probability: p≈(1−e^(−kn/m))^k.
2. Optimal hashes for fixed m,n: k≈(m/n)ln2.
3. Required bits for target p: m≈−n·ln(p)/(ln2)².
4. Substitute: m≈−10,000×(−4.60517)/0.480453≈95,851 bits.
5. k≈(95,851/10,000)×0.693147≈6.64 → use 7 functions.
6. Raw bit storage is 95,851/8≈11,981.4 bytes, approximately 12.0 KB decimal, plus overhead.

**Why not 20 hash functions?** Extra hashes saturate bits faster and can increase false positives. For fixed m,n, the minimum lies near k=(m/n)ln2.

**What if n doubles?** For the same target p, m doubles approximately. With fixed original m and k, p gets worse.

**Scope note:** The professor explicitly asked students to work out m and k; he did not supply this derivation in the uploaded transcript. This is a independently prepared solution.

## Q3. Trace a BST search and insert

Start from unique keys inserted in this order: 50,30,70,20,40,60,80.

**Search 25:** Visit 50 (25 smaller) → 30 (smaller) → 20 (larger) → right=null. Answer NOT_FOUND.

**Insert 25:** Follow the exact route, then link it as right child of 20. Show why the invariant holds: 25>20, 25<30, 25<50.

**Complexity:** O(h) comparisons, where h is tree height. In balanced shape h≈log₂n; skewed h≈n.

## Q4. Delete three BST cases; show successor correctly

Given original BST with root 50, left child 30 with 20/40, right child 70 with 60/80:

**Case 0:** Delete leaf 20 → remove parent link 30.left.
**Case 1:** On the modified tree, delete 30, which now only has child 40 → link 50.left to 40.
**Case 2:** On the **original tree independently**, delete 50 (two children): minimum of right subtree rooted at 70 is node 60. Replace **both 50's key and its associated value** with 60's key/value, then remove original 60 under 70. Inorder traversal remains 20,30,40,60,70,80.

**Why key and value?** Copying only a successor's key would pair key 60 with the value previously assigned to 50, violating the dictionary contract.

## Q5. What is inorder successor? Derive by structure

In a BST, for a node with a nonempty right subtree, successor = leftmost node of that right subtree.

- If right subtree of 50 is rooted at 70 with left child 60, successor is 60.
- If right subtree of 30 is rooted at 40 with left child 35, successor is 35.

**Proof intuition:** Every key in the right subtree is greater than current key; the smallest among those is the first greater key. It is found by repeatedly taking left children.

**Nuance:** When a node has no right subtree, its successor (if it exists) may be an ancestor; the stated shortcut applies specifically to nodes with right subtrees.

## Q6. Does a sorted input produce a good BST?

Insert 10,20,30,40,50,60,70 into an ordinary BST: each new key is greater than every prior key, so it always follows the right-most path, yielding a chain.

To find 70 you visit seven nodes. More generally for n keys the longest path is Θ(n). This demonstrates *worst-case O(n)* even though BSTs have a reputation for faster search.

**Remedy:** Balanced insertion order or self-balancing AVL structure; using an arbitrary plain BST is not enough to guarantee logarithmic time.

## Q7. Compute AVL balance factors for a three-node chain

Insert 10,20,30. Before balancing: 10 is root, right child 20, whose right child is 30.

Using h(NULL)=0 and h(leaf)=1:
- BF(30)=0−0=0; h(30)=1.
- BF(20)=0−1=−1; h(20)=2.
- BF(10)=0−2=−2; h(10)=3.

This violates allowable BF in {−1,0,+1}. It is an RR case, so LEFT_ROTATE(10) produces root 20, children 10 and 30. After rotation all BF=0.

## Q8. Trace LL, RR, LR, RL accurately

| Insert order | First unbalanced node | Classification | Rotations | Final tree |
|---|---|---|---|---|
| 30,20,10 | 30 | LL | right(30) | 20 as root, 10 left, 30 right |
| 10,20,30 | 10 | RR | left(10) | same |
| 30,10,20 | 30 | LR | left(10), right(30) | same |
| 10,30,20 | 10 | RL | right(30), left(10) | same |

**Why two rotations for LR?** Inserting at the inside grandchild cannot be repaired by a single outside rotation without leaving an unbalanced shape. Rotating the left child left first converts the configuration to an LL-like pattern; then right-rotate the ancestor.

## Q9. Why does a rotation keep all keys in sorted order?

Right rotation at z:
- Let y=z.left.
- Let T=y.right. Every key in T is greater than y but smaller than z.
- Moving T to z.left and moving z to y.right preserves those inequalities.
- Node y becomes new local root; no keys are lost.

**Critical implementation step:** Update z.height first, then y.height, because y's new height depends on z's updated height. Return y and connect it to the parent.

This is the reason rotations are pointer rewiring rather than simply swapping key values.

## Q10. AVL deletion with rebalance

**Valid AVL starting tree** (practice example):
- root 30;
- left subtree root 20 with left child 10;
- right subtree root 50 with left child 40 and right child 60;
- node 40 has left 35 and right 45;
- node 60 has right child 70.

Check heights: h(20)=2, h(40)=2, h(60)=2, h(50)=3. h(left of 30)=2, h(right of 30)=3, BF(30)=−1, valid. All interior nodes have BF in {−1,0,1}.

Delete leaf 10: node 20 becomes a leaf, so left subtree of 30 shrinks to height 1; right stays height 3. BF(30)=1−3=−2. Child 50 has BF(50)=2−2=0; perform **LEFT_ROTATE(30)**. New local root becomes 50; its left child 30 has children 20 and 40; right child 60 has right child 70. Node 40 keeps children 35 and 45. The rotated tree is a valid BST, and all AVL balance factors are valid again.

**Important lesson:** Deletion may cause more than one ancestor to need rebalancing in larger trees; insertion usually needs repair around the first violated ancestor.

## Q11. Compare BST, AVL and hash tables for an application

| Requirement | Good candidate | Explanation |
|---|---|---|
| Retrieve value for exact key | Hash map | Expected O(1) if well-designed and loaded appropriately |
| Retrieve all keys in interval [a,b] | Balanced BST/AVL | Ordered traversal with pruning, O(log n + r) for r output entries in suitable case |
| Guarantee logarithmic worst-case lookup | AVL | Maintains O(log n) height |
| Preserve sorted iteration | BST/AVL | Inorder traversal sorted |
| Compactly reject many absent keys before disk lookup | Bloom filter + exact store | Bloom negative conclusive, positive needs confirmation |

**Do not claim** a particular vendor uses one exact technique without implementation evidence.

## Q12. How to prepare for the next lecture

The professor says AVL will be revisited. Before Session 03, practice without notes:
1. Derive both Bloom design formulas using approximate bit occupancy.
2. Execute a BST deletion with two children, tracing successor removal.
3. Draw four AVL insertion sequences and show the intermediate double-rotation state.
4. Perform one AVL deletion, updating heights and balance factors bottom-up.
5. Explain *why* AVL deletion can affect multiple ancestors but ordinary BST deletion doesn't rebalance.

**Source checkpoints:** Shared PDF p. 61 has an additional sorted-array-to-BST algorithm that may not have been described verbally. p. 96 omits successor.value in two-child AVL delete for key-value dictionaries; repository algorithm includes it. A professor-mentioned missing 10 in an AVL diagram still needs corrected-slide verification.