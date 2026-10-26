# Session 02 — Practice Bank

**AI-authored practice, not BITS past-paper questions.** Solve questions before scrolling to solutions. This session introduces AVL but the professor intends to revisit it.

## Level 1 — Bloom filters
1. Is a Bloom filter a dictionary? Does it store values?
2. If any hashed bit for a queried key is zero, what can you conclude?
3. If all hashed bits are one, what can you conclude? Why can that be incorrect?
4. Insert cat at [2,5,8] and dog at [1,5,7]. Which bits are one? Could cow at [1,5,8] produce a false positive?
5. Why can't a classic Bloom filter simply clear all cat's bits to delete cat?
6. The instructor's homework: what three parameters determine bit count and number of hash functions? Which expression estimates false-positive probability? **Label external formula if used.**

## Level 2 — BST mechanics
7. Explain BST invariant for an entire subtree, not just immediate children.
8. In the tree with root 50, children 30 and 70, grandchildren 20/40 and 60/80, trace search for 25.
9. Insert 25 into that tree. What becomes its parent?
10. Delete 50 in the original tree with two children. What is the inorder successor?
11. Give all three BST deletion cases; show why two-child replacement preserves BST order.
12. What is the inorder traversal of that original tree?
13. Explain why insertion order 10,20,...,70 makes ordinary BST worst-case O(n) to search.

## Level 3 — AVL reasoning
14. Define BF and valid range for every AVL node.
15. Insert 30,20,10. Which rotation is needed?
16. Insert 10,30,20. Which two rotations are needed?
17. Insert 30,10,20. Which two rotations are needed?
18. Insert 10,20,30. Which rotation is needed?
19. What is the difference between AVL insertion and AVL deletion rebalancing?
20. For a height-balanced AVL, what is the worst-case asymptotic search complexity?
21. In a manual rotation, what happens to the middle subtree `T`? Why can't it be discarded?
22. Is rank/range or k-d tree covered in this lecture? How do you know?

## Answer key
1. No; membership test only; no key-value record stored.
2. Definitely absent (under standard consistent, insertion-only behavior).
3. Possibly present; different inserted items can set its bit positions.
4. Ones at 1,2,5,7,8; yes, cow's tested bits are all one.
5. Bit 5 is shared with dog; clearing creates a false negative for dog.
6. Expected n, bits m, hashes k; supplementary estimate `p≈(1-e^{-kn/m})^k`. Teacher left sizing open.
7. Every key in left **subtree** is smaller and every key in right **subtree** greater, recursively.
8. 50→30→20→NULL, not found.
9. 20, as right child.
10. 60.
11. Leaf unlink, 1 child splice, 2 children replace with right-subtree minimum and remove successor.
12. 20,30,40,50,60,70,80.
13. Sorted keys build a chain, h≈n, one comparison per node on long path.
14. `height(left)-height(right)`, each in -1,0,+1.
15. LL → right rotate around 30.
16. RL → right rotate 30, then left rotate 10.
17. LR → left rotate 10, then right rotate 30.
18. RR → left rotate around 10.
19. Both rebalance on return to root; deletion may require rebalancing multiple ancestors.
20. O(log n).
21. Reconnect middle subtree on opposite child pointer, preserving ordering and all keys.
22. Not established as covered: slides are shared and transcript concludes after AVL introduction.
