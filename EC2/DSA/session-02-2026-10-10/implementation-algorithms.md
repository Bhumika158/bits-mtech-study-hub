# Implementation Algorithms — Session 02

**Draft reconstructed pseudocode, not verbatim slide transcription.** Page references point to the shared provisional Chapter 4 PDF; use corrected slides if supplied later. Key comparisons assume a unique-key dictionary.

## A. Bloom filter (slides 49–52)
```text
BLOOM_INSERT(B, key, h[1..k]):
    for i = 1..k:
        B[h[i](key) mod m] = 1

BLOOM_MAY_CONTAIN(B, key, h[1..k]):
    for i = 1..k:
        if B[h[i](key) mod m] == 0: return DEFINITELY_NOT_PRESENT
    return POSSIBLY_PRESENT
```
Complexity O(k) hash and bit operations under a constant-time hash evaluation assumption; O(m) bits storage. Standard Bloom filters do **not** support safe arbitrary deletion by clearing bits.

## B. BST search and insert (slides 62–67)
```text
BST_SEARCH(node, key):
    while node != NULL:
        if key == node.key: return node.value
        if key < node.key: node = node.left
        else: node = node.right
    return NOT_FOUND

BST_INSERT(root, key, value):
    if root == NULL: return NEW_NODE(key, value)
    if key < root.key: root.left = BST_INSERT(root.left, key, value)
    else if key > root.key: root.right = BST_INSERT(root.right, key, value)
    else: return root  // duplicate key rejected
    return root
```

## C. BST delete — leaf / 1 child / 2 children (slides 64–68)
```text
BST_DELETE(root, key):
    if root == NULL: return NULL
    if key < root.key: root.left = BST_DELETE(root.left, key)
    else if key > root.key: root.right = BST_DELETE(root.right, key)
    else:
        if root.left == NULL: return root.right
        if root.right == NULL: return root.left
        successor = MIN_NODE(root.right)
        root.key, root.value = successor.key, successor.value
        root.right = BST_DELETE(root.right, successor.key)
    return root

MIN_NODE(node):
    while node.left != NULL: node = node.left
    return node
```
Conceptually also free/dispose the removed node in a manual-memory language. As shown, pseudocode omits allocation details. Complexity O(h).

## D. AVL height, balance and rotations (slides 78, 83–85)
```text
HEIGHT(NULL) = 0
BF(node) = HEIGHT(node.left) - HEIGHT(node.right)
UPDATE_HEIGHT(node): node.height = 1 + max(HEIGHT(node.left), HEIGHT(node.right))

RIGHT_ROTATE(z):
    y = z.left
    T = y.right
    y.right = z
    z.left = T
    UPDATE_HEIGHT(z); UPDATE_HEIGHT(y)
    return y

LEFT_ROTATE(z):
    y = z.right
    T = y.left
    y.left = z
    z.right = T
    UPDATE_HEIGHT(z); UPDATE_HEIGHT(y)
    return y

REBALANCE(z):
    UPDATE_HEIGHT(z)
    if BF(z) > 1:
        if BF(z.left) < 0: z.left = LEFT_ROTATE(z.left)  // LR
        return RIGHT_ROTATE(z)                           // LL (or LR resolved)
    if BF(z) < -1:
        if BF(z.right) > 0: z.right = RIGHT_ROTATE(z.right) // RL
        return LEFT_ROTATE(z)                              // RR (or RL resolved)
    return z
```

**Comparison with lecture framing:** For AVL insertion, LL / LR / RR / RL may also be diagnosed using the newly inserted key relative to affected ancestor and child. The **child balance-factor** version above works for both insertion and deletion, including deletion cases with BF(child)=0.

## E. AVL insert/delete (slides 88, 95–96)
```text
AVL_INSERT(root, key, value):
    if root == NULL: return NEW_NODE(key,value,height=1)
    if key < root.key: root.left = AVL_INSERT(root.left,key,value)
    else if key > root.key: root.right = AVL_INSERT(root.right,key,value)
    else: return root
    return REBALANCE(root)

AVL_DELETE(root, key):
    if root == NULL: return NULL
    if key < root.key: root.left = AVL_DELETE(root.left,key)
    else if key > root.key: root.right = AVL_DELETE(root.right,key)
    else:
        if root.left == NULL: return root.right
        if root.right == NULL: return root.left
        s = MIN_NODE(root.right)
        root.key,root.value = s.key,s.value
        root.right = AVL_DELETE(root.right,s.key)
    return REBALANCE(root)
```
**Important:** Real code must handle node allocation/destruction and maintain parent pointers if the representation uses them. Each recursive call returns the possibly changed subtree root. AVL deletion may rotate at multiple levels on the way up. Operations O(log n) with correct AVL invariant.

**Revision requirement:** Recite the BST deletion's 3 cases, and draw LL, RR, LR, RL by hand. Check the professor's corrected diagrams before memorizing exact lecture-specific output trees.
