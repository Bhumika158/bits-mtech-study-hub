# Foundations: read this before Chapter 4

**Audience:** A student new to the topic, without access to the lecture video.
**Origin:** This is a **supplementary beginner primer**, not an assertion that every explanation here was spoken by the professor. It bridges prerequisites used in Sessions 01 and 02. The shared Chapter 4 PDF is the course source; its page numbers in the rest of the repository are PDF page numbers (page 1 = title).

## 1. What problem are we solving?

Imagine 1,000,000 student records. Given student ID 2026, you want the student's marks. You need two things:

- An identity, called the **key** (student ID).
- The information associated with it, called the **value** (a marks record).

A **dictionary** is an abstract mapping from keys to values. It describes desired behavior rather than committing to a particular memory layout. Java maps, Python dictionaries, hash tables and binary search trees can realize these operations differently.

A correct lookup does two jobs: **locate a candidate** and **verify its key**. The candidate's bucket or table address is not enough on its own: multiple keys can collide.

## 2. ADT versus data structure

- **Abstract data type (ADT):** Behavioral contract such as get(key), put(key,value), remove(key).
- **Data structure:** Representation (array, linked list, tree, hash table) and corresponding algorithms that implement that contract.
- **Invariant:** A property the implementation must maintain after each operation (unique keys, sorted BST subtrees, AVL balance, valid probe chains).
- **Algorithm:** A finite procedure for performing an operation while preserving its invariant.

The professor uses "dictionary" both informally and in the conventional structure sense. When solving a theoretical problem, distinguish its *contract* from its *implementation*.

## 3. Arrays, lists, chains, nodes, pointers

- **Array:** Indexed contiguous slots; direct access to slot i is O(1). If entries are unsorted, searching for a *value* generally needs a scan.
- **Sorted array:** Binary search locates a key in O(log n), but adding/removing at a position usually shifts O(n) elements.
- **Linked chain:** Each node stores data and a reference to the next node. Traverse until key matches or next = null. In hash-table chaining, the array slot points to the head of a chain.
- **Tree node:** Stores a key/value and references to children. A **binary** tree has at most two children.
- **Root:** Starting node of a tree. **Leaf:** Node with no children. **Ancestor:** Node above another. **Subtree:** A node and all its descendants.

A pointer/reference is not the actual data in a child node. An algorithm that rotates a tree must reconnect all affected pointers; dropping a middle subtree loses data.

## 4. Big-O, best/average/worst, expected/amortized

Let n be number of records.

| Order | Mental model | Example under stated assumptions |
|---|---|---|
| O(1) | Number of basic steps does not grow with n | Read an array position |
| O(log n) | Eliminate a large portion each step | Binary search in a sorted array |
| O(n) | Work grows with number of elements | Scan an unsorted list |
| O(n log n) | Logarithmic work per element | Typical efficient comparison sorting |
| O(n²) | Pairwise nested work | Naive comparison of every pair |

**Worst case:** Most expensive possible input for a fixed size. **Expected cost:** Average over an explicitly assumed distribution/randomness, such as uniformly distributed hash outputs. **Amortized cost:** Total cost of a *sequence* divided across operations, even when an occasional operation is expensive.

For a well-designed, moderately loaded hash table, a lookup may be **expected O(1)**, but no ordinary hash-table implementation promises every adversarial case is O(1). Rehashing moves many entries at once, but with geometric growth the *expected amortized* insertion cost can stay O(1).

A BST's height h determines the length of its search path: search/insert/delete take O(h). A balanced tree has h = O(log n); a skewed BST has h = O(n).

## 5. Division, mod, and hashing

For integers and positive m, **k mod m** means the remainder after dividing k by m, with the result in [0, m-1]. Example: 32 mod 10 = 2; 17 mod 5 = 2.

A **hash function for table indexing** maps a key to a valid table index. It is not necessarily a cryptographic hash. String keys are typically converted to integers by a deterministic procedure before fitting to a table range. Same key and same table parameters must give the same probe sequence throughout insert/search/delete.

Two distinct keys 12 and 22 yield 2 when reduced modulo 10: a **collision**. Hashing cannot eliminate collisions if more possible keys exist than table slots (pigeonhole principle).

## 6. Powers, logarithms, and probability

Repeated halving gives logarithmic work: 1,024 items → at most about 10 halving decisions, plus boundary checks, to isolate one item.

A Bloom filter answers membership probabilistically:
- A negative result can be conclusive for a correctly maintained classical filter.
- A positive result needs confirmation against the original data source.
- A **false positive** says *possibly in set* when the key is absent.
- A **false negative** says *absent* when the key is present. A standard insertion-only Bloom filter avoids these, assuming consistent hashing, no unsafe deletions and no corrupted state.

Probabilities need assumptions. The familiar Bloom sizing formulas are approximations based on effectively random, well-distributed hash locations; they are not exact universal guarantees.

## 7. Rules for reading this repository

We use source categories:
- **[LECTURE]**: Supported by the uploaded transcript and/or corresponding professor slide.
- **[SLIDE]**: Appears in the shared Chapter 4 PDF; not necessarily spoken in this session.
- **[SUPPLEMENT]**: Standard explanation, independent example, correction, derivation or further reading.
- **[NEEDS CHECK]**: A provisional slide, ambiguous narration, missing demo or calculation awaits verification.

Each session has a **textbook**, **implementation algorithms**, **worked examples**, **questions and full answers**, **revision sheet**, and **audit**. Start with [the DSA home page](README.md); use [Chapter 4 progress](chapter-04-progress.md) to separate lecture coverage from your mastery.

## 8. Minimum prerequisites self-test

1. Why is student ID→marks a dictionary, not merely an array?
2. Why does knowing a hash-table index not prove that the key matches?
3. What happens to the time of an ordinary BST search when the tree becomes a chain?
4. Explain O(log n) using repeated halving.
5. Give an example where one expensive O(n) resize does not contradict an amortized O(1) bound.

**Answers:** (1) It is associative key→value behavior, independent of storage. (2) Collisions put distinct keys in the same bucket/probe path. (3) Height becomes Θ(n), so search can be O(n). (4) Each decision discards a constant fraction, requiring roughly log₂n decisions. (5) Doubling tables occasionally requires copying 1,2,4,... entries, whose total across n insertions is O(n).
