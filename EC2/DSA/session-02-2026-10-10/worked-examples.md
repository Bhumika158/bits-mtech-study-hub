# Session 02 — Worked Examples & Dry Runs

Examples tagged **LECTURE** match the lecture's stated examples; examples tagged **PRACTICE** are independently constructed and checked for consistency. For professor's image-only diagrams, verify the final tree against the updated slides/video.

## 1. Bloom bit array — LECTURE (slides pp. 49–52; transcript pp. 3–9)

Let bit indices range from 0 to 9, initially all zero, using three hashes per item.

- Insert **cat**: hash outputs `[2,5,8]`; set bits 2, 5, 8 to 1.
- Insert **dog**: hash outputs `[1,5,7]`; set bits 1, 5, 7 to 1.
- Resulting set bits: `{1,2,5,7,8}`.
- Query **fox** with hashes `[0,2,5]` → bit 0 is zero → **definitely absent** (**PRACTICE**).
- Query **cow** with hashes `[1,5,8]` → all one → **possibly present**, even though cow was not inserted → **false positive** (**PRACTICE illustration**; actual cow indexes in transcript are unclear).
- Clearing bits of cat is unsafe: clearing bit 5 would break an existing dog query, creating a false negative.

**Exam trap:** Possible present does **not** imply definitely present. Filter stores no values.

## 2. Bloom sizing — instructor's open question, SUPPLEMENTARY

The professor asks students to investigate two interdependent design choices: bit count `m`, number of hash functions `k`, considering expected inserted keys `n`. The lecture does **not** teach the following formulas; they are optional external mathematical preparation.

Approximate false-positive probability after `n` inserted keys (assuming suitably random independent hashing):
`p ≈ (1 - exp(-kn/m))^k`

Optimal number of hashes for fixed `m,n`: `k ≈ (m/n) ln 2`. To target `p`: `m ≈ -n ln(p)/(ln 2)^2`. Round to practical integer sizes.

**PRACTICE:** For n=1000 keys and p≈1%, `m≈9586` bits (~1.2 KB) and `k≈6.64`, so use 7 hashes as a starting estimate. This is an approximate sizing calculation, **not a guaranteed exact achieved error rate**.

## 3. BST search, insertion, deletion — LECTURE-inspired (slides pp. 62–68)

Initial example tree:
```text
           50
         /    \
       30      70
      /  \    /  \
    20   40  60  80
```

- Search 25: `50 → 30 → 20 → right=NULL`; NOT_FOUND.
- Insert 25: same route, attach 25 as **right child of 20**. Searching again follows same path and succeeds.
- On the **original tree**: Delete leaf 20 by unlinking it; delete node 30 (after deleting 20) by replacing it with its sole child 40.
- On the **original tree**: Delete 50 (two children). Inorder successor is **60**, the leftmost node of 50's right subtree. Replace 50's key/value with 60 and remove original node 60 beneath 70.

Inorder traversal on original tree: `20,30,40,50,60,70,80`. Time complexity O(h), where h is height.

### BST insertion order and skew — LECTURE (slide p. 71)
- Insert `10,20,30,40,50,60,70` into an ordinary BST: right-only chain, height grows proportionally to n.
- Insert `40,20,60,10,30,50,70`: balanced shape (root 40), much shorter path.
- The same key set can yield different BST structures.

## 4. AVL: recognize four rotation cases — PRACTICE derived from slide p. 83

Insert in sequence and sketch final tree.

| Pattern | Insert order | Imbalance at | Repair | Final subtree |
|---|---|---|---|---|
| LL | 30,20,10 | 30, BF=+2 | RIGHT rotate 30 | 20 with children 10 and 30 |
| RR | 10,20,30 | 10, BF=-2 | LEFT rotate 10 | 20 with children 10 and 30 |
| LR | 30,10,20 | 30, BF=+2 | LEFT rotate 10; RIGHT rotate 30 | 20 with children 10 and 30 |
| RL | 10,30,20 | 10, BF=-2 | RIGHT rotate 30; LEFT rotate 10 | 20 with children 10 and 30 |

The shapes satisfy strict BST order and node balance factors in {-1,0,1}.

## 5. AVL growing sequence — LECTURE + calculated reference

Insert `10,20,30,40,50,60,70` into an initially empty AVL tree. After balancing the final tree should be:
```text
           40
         /    \
       20      60
      /  \    /  \
    10   30  50   70
```

**Caution:** Professor explicitly notices an error/missing 10 while discussing a displayed slide (~slide 83); use the corrected representation shown above as an **independent calculated check**, not as a verbatim transcription of that slide.

## 6. AVL deletion — PRACTICE

Start from:
```text
       30
      /  \
     20   40
    /       \
   10        50
```

Delete 10, then the right subtree has height 2 and left subtree height 1, so **BF(30)=-1**: *no rotation* is needed. This checks whether you rebalance **only when needed**, not automatically after every deletion.

For a case where deletion *does* trigger a rotation, begin with this **valid AVL** (**PRACTICE**):

```text
             30
           /    \
         20      50
        /       /  \
       10      40   60
              /  \    \
             35  45    70
```

**Before deletion:** left subtree of 30 has height 2, right subtree height 3, so BF(30)=-1. Every subtree also satisfies AVL balance.

**Delete 10:** node 20 becomes a leaf. Left subtree of 30 now has height 1, right remains 3, so BF(30)=-2. At node 50, BF=0. This is the deletion form of the right-heavy case: perform **LEFT_ROTATE(30)**.

```text
              50
            /    \
          30      60
         /  \       \
        20   40      70
            /  \
           35  45
```

**After rotation:** BF(30)=-1 and BF(50)=+1. BST ordering is preserved and every node remains AVL-balanced. Remember: unlike AVL insertion, deletion may require rebalancing at additional ancestors.

## Practice workflow
For each figure: (1) draw initial tree, (2) follow comparisons, (3) update height and BF bottom-up, (4) identify **first unbalanced ancestor**, (5) apply rotations, (6) confirm inorder traversal stayed sorted, and all BF are valid.
