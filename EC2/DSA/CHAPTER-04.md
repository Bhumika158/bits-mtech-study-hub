
# Chapter 4 — Dictionaries, Hashing, Bloom Filters, BST and AVL

> **Your single study guide for DSA EC2 Sessions 01 and 02.** Read straight through from beginning to end; everything required for these lectures is gathered here: prerequisites, explanations, algorithms, numerical dry runs, implementation cautions, professor-assigned open questions, practice, answers, revision and source checks.
>
> **Status:** Consolidation in progress; text is an independently prepared learning guide, not an official BITS course publication. The current shared slide deck is provisional. Later topics are not presented as taught.

## Start here: what you will learn

This chapter solves a single problem: **How can a computer store information against a key and find it efficiently?** We start with the dictionary interface, then increasingly sophisticated implementations:

1. Dictionary = desired key → value behavior.
2. Hash table = use a function to locate candidate storage.
3. Collisions = different keys may compete for storage; resolve them using **chaining** or **open addressing**.
4. Load factor and rehashing = manage growth and performance.
5. Universal hashing = reduce systematically bad collision patterns using a suitable hash-function family.
6. Bloom filter = inexpensive membership screening **before** an expensive exact search.
7. Binary Search Tree = store keys in order, supporting search and sorted traversal.
8. AVL Tree = keep BST height small even after updates by rebalancing.

**Lecture boundary:** Session 01 is labeled **Oct 3, 2026** in its recording (Dictionary ADT through Universal Hashing, slide PDF pp. 4–47). Session 02 is labeled **Oct 10, 2026** (Bloom filters through the AVL introduction, PDF pp. 48–97), although initially described as Oct 9; the actual date remains a metadata discrepancy. The professor intends to return to AVL in a subsequent lecture. **Slides pp. 98–117: rank/range queries and k-d trees are deferred** until supplied lecture transcripts confirm coverage.

### How to read this document

Read the sections **in order** the first time. Each section follows *problem → idea → operation → example → complexity → exam traps*. Afterward use the [revision checklist](#revision-checklist) and [practice with solutions](#practice-and-exam-style-answers). If you want to inspect the professor's slides, page numbers refer to the **PDF page number**, not a guessed lecture timestamp.

**Evidence labels:** **[Lecture]** means backed by the uploaded slide/transcript, **[Additional explanation]** means carefully added to make the course self-contained, **[Needs source check]** means a provisional figure or ambiguous transcript requires confirmation. Original recordings and university slides remain outside Git, in restricted-access storage.

---

## 0. Prerequisites — learn five ideas before the chapter

### 0.1 A key and a value

Imagine student records:

| Student ID (key) | Record (value) |
|---|---|
| 101 | Rahul, Maths 78, Science 84 |
| 102 | Priya, Maths 91, Science 87 |
| 103 | Amit, Maths 86, Science 80 |

If someone asks “show marks for student 102,” the **key** identifies the row and the **value** is all the information associated with that key. Different IDs may point to similar or identical values, but the **IDs must be unique** for the ordinary dictionary studied here.

### 0.2 ADT versus data structure

An **abstract data type (ADT)** states what behavior is needed. A **data structure** states how it is represented in memory. For example, the dictionary ADT says **SEARCH(102) must return Priya's record**; it does not require an array, linked list, tree or hash table. Any of those can implement the contract if operations are correct.

**Invariant** means a property that must remain true after every operation: keys are unique, BST keys are ordered, AVL subtree heights differ by at most one, and table searches can still reach keys after deletion.

### 0.3 The smallest memory vocabulary

- **Array:** slots indexed by position (0,1,2,...); direct access to an index is constant-time.
- **Linked list:** each node stores a value and a link to the next node; searching follows the links.
- **Tree:** nodes link to children; **root** is the top, **leaf** has no children, a **subtree** is a node plus its descendants.
- **Height:** length of the longest downward path. We will use height(NULL)=0, height(leaf)=1; other conventions give shifted numbers but the same balance factors when applied consistently.
- **Modulo:** k mod m gives the remainder after division by m; 22 mod 10=2, so “slot 2” is one candidate location for key 22.

### 0.4 Complexity is not a stopwatch

Let n be number of entries. O(1) means steps do not grow with n, O(log n) means repeated narrowing of the search space, and O(n) means potentially inspecting all entries. A balanced tree often gives O(log n); a sequential scan O(n).

**Worst-case** considers an unlucky input; **expected** averages over a stated distribution/randomness; **amortized** spreads the cost of occasional expensive operations across a long sequence. This distinction will explain why a single O(n) resize does not prevent a hash map from having expected amortized O(1) insertion under reasonable assumptions.

### 0.5 Why implementation details matter

Two algorithms can solve the same ADT but have different memory use, collision behavior, ordering, worst-case latency and support for range queries. The exam can ask both “what does INSERT do?” and “show how INSERT changes the actual table/tree.”

---

## 4.1 Dictionary ADT — what operations must exist? [Lecture: pp. 4–12]

**Problem:** Given a known key, retrieve or change its associated value without manually scanning unrelated information.

The professor starts with a physical dictionary: the word “chapter” is the key; its meaning is the value. Other examples are roll numbers, phone directories, product catalogues and DNS lookups.

| Operation | Input → output | Special case |
|---|---|---|
| INSERT(key,value) | New mapping → success | Reject an already-existing key under our unique-key contract |
| SEARCH(key) | Existing key → value | Return NOT_FOUND when absent |
| UPDATE(key,newValue) | Existing key → modified value | Return NOT_FOUND when absent |
| DELETE(key) | Existing key → removed record | Return NOT_FOUND when absent |
| CONTAINS(key) | Key → true/false | Returns membership, not a value |
| ISEMPTY() | → true/false | Equivalent to SIZE()==0 |
| SIZE() | → number of mappings | Must count only active entries |

**Real-world example:** “Student joined” → INSERT; “Get marks” → SEARCH; “Marks revised” → UPDATE; “Remove invalid record” → DELETE; “Is ID already assigned?” → CONTAINS.

**Important:** Some language libraries define PUT/INSERT as replacing an old value; our pseudocode explicitly rejects duplicates. State the policy before writing an algorithm.

### 4.1.1 Why a dictionary differs from other structures

| Structure | How you generally access it | Primary purpose |
|---|---|---|
| List / array | Position or linear search | Sequence of elements |
| Set | Element membership | Is x in the set? |
| Stack | Top item (LIFO) | Push/pop in reverse arrival order |
| Queue | Front item (FIFO) | Arrival-order processing |
| Dictionary | A specified key | Retrieve its associated value |

### 4.1.2 One ADT, four implementation choices

| Representation | Search | Insert with unique-key checking | What to remember |
|---|---|---|---|
| Unsorted array | O(n) | O(n) in general | Easy to implement; must scan for key |
| Sorted array | O(log n) | O(n) | Binary search is fast; shifting makes insertion costly |
| Plain BST | O(h), up to O(n) | O(h) | Ordered, but skewed input is bad |
| Hash table | Expected O(1) at controlled load | Expected amortized O(1) with growth assumptions | Fast exact-key lookups, usually not sorted |

A BST is useful for **ordered traversal** and potentially range retrieval; a hash table is optimized for **exact-key** queries. Neither is automatically better for every workload.

---

## 4.2 Hash tables — from key to storage [Lecture: pp. 13–45]

A hash table contains m slots/buckets. A hash function h(k) tells the implementation **where to start looking** for key k. With h(k)=k mod 10, keys 12,22 and 32 all produce index 2.

**Collision:** Different keys produce the same table index. A collision **does not** mean the keys are duplicates. Because a large universe of keys maps into a limited number of slots, some collisions are mathematically unavoidable.

A good hash function is deterministic (same key and parameters → same result), cheap to compute, and distributes expected keys reasonably evenly. But the resulting slot number is just a **candidate**; a search must still compare stored keys.

### 4.2.1 Separate chaining — multiple entries in one bucket [Lecture: pp. 17–19]

**Idea:** Each bucket points to a list (chain) of entries whose hash maps there.

For m=5, h(k)=k mod 5, insert keys 12,17,22,8:

| Bucket index | Chain of keys |
|---|---|
| 0 | Empty |
| 1 | Empty |
| 2 | 12 → 17 → 22 |
| 3 | 8 |
| 4 | Empty |

**Search 22:** h(22)=2; check 12 (not equal), 17 (not equal), then 22 (match). **Delete 17:** unlink only that node so bucket 2 becomes 12 → 22.

**Algorithm (unique keys):**

~~~text
CHAIN_SEARCH(table, key):
    i = h(key)
    node = table[i]
    while node is not NULL:
        if node.key == key: return node.value
        node = node.next
    return NOT_FOUND

CHAIN_INSERT(table, key, value):
    i = h(key)
    scan table[i] for identical key; if found return DUPLICATE
    add new (key,value) node to bucket i
    n = n + 1

CHAIN_DELETE(table, key):
    i = h(key)
    find node with this key, keeping its previous pointer
    if absent: return NOT_FOUND
    unlink node (or update bucket head)
    n = n - 1; return SUCCESS

CHAIN_UPDATE(table, key, value):
    find node in bucket h(key)
    if absent: return NOT_FOUND
    node.value = value; return SUCCESS
~~~

**Performance:** With approximately uniform distribution, average bucket length is α=n/m and expected search is O(1+α). With bounded α this is expected O(1). If all n keys map to one bucket, key search and checked insertion can require O(n). Chains use extra node/pointer memory and handle deletions relatively naturally.

### 4.2.2 Load factor — how crowded is the table? [Lecture: pp. 16,19]

Define **α = n/m**, where n = active stored entries, m = bucket/slot count.

- If n=4 and m=5, α=4/5=0.8.
- If n=15 and m=10, α=1.5: possible for **chaining** because each bucket can have multiple keys.
- Ordinary **open addressing** stores at most one active record per table slot, so its active load factor cannot exceed 1.

**Critical distinction:** α=1 does not mean “exactly one item in each bucket.” In chaining, some buckets can be empty while others contain several keys.

### 4.2.3 Rehashing — why and how to resize [Lecture: pp. 20–23]

**Why:** Long chains and excessive probes worsen lookup speed as more keys are inserted. Many implementations resize when their chosen load threshold is reached.

**Procedure:**
1. Allocate a new, usually larger table.
2. For every existing key–value entry, recompute the hash using **new table parameters**.
3. Insert it into the correct new bucket/slot under the same collision policy.
4. Replace the old table reference once migration is safely finished.

For the prior keys, grow m=5 to m=11:

| Key | Old key mod 5 | New key mod 11 |
|---|---:|---:|
| 12 | 2 | 1 |
| 17 | 2 | 6 |
| 22 | 2 | 0 |
| 8 | 3 | 8 |

Old α=4/5=0.8; new α=4/11≈0.364. **Copying the old array without recomputing indices is wrong**, because future SEARCH uses the new hash positions.

~~~text
REHASH(oldTable, newCapacity):
    newTable = empty hash table of newCapacity buckets
    for each bucket in oldTable:
        for each active (key,value) entry in bucket:
            newIndex = hash(key, newCapacity)
            insert (key,value) into newTable at newIndex
    return newTable
~~~

**Isn't this expensive?** Yes: moving n entries is O(n) for one resize. Suppose capacities grow 4→8→16→32→64. At those resizes, you move 4+8+16+32=60 entries in total (simplified full-capacity model). Across a long insertion sequence, geometric growth makes total migration work proportional to total inserted keys. This gives **O(1) amortized resizing overhead per insert**, and expected amortized O(1) insert with bounded load and suitable hashing. An individual insertion that triggers resize can still take O(n).

**Engineering point:** If you know final size, pre-sizing can avoid expensive migrations during peak traffic, but uses extra memory earlier. At 2,000,000 keys and maximum α=0.75, need at least ceil(2,000,000/0.75)=2,666,667 slots/buckets before any capacity rounding. A scheduled or incremental resize can reduce the latency impact on live users. **[Additional explanation]**

### 4.2.4 Open addressing — keep entries in table slots [Lecture: pp. 24–45]

**Idea:** A collision causes a search for another slot *within the same table*. This is not “no collision”; it is a different way to resolve one.

Each position is one of:
- **EMPTY** = never occupied;
- **OCCUPIED(key,value)** = active entry;
- **DELETED** = previously occupied, now a tombstone.

**Why DELETED matters:** Suppose 12,22,32 hash to 2 in m=10 and linear probing places them at slots 2,3,4. If slot 3 is marked EMPTY after deleting 22, SEARCH(32) incorrectly stops at 3. Mark it **DELETED**, so searching continues to 4.

A key cannot be inserted into the first tombstone immediately if a duplicate of that key might already lie farther along the probe path. Save the first available tombstone, **continue looking for duplicates**, then reuse it if the key is not found.

**Generic probing operations (apply with the chosen probe formula):**

~~~text
PROBE_SEARCH(T, key):
    for step = 0 to m-1:
        i = PROBE(key, step)
        if T[i] is EMPTY: return NOT_FOUND
        if T[i] is OCCUPIED and T[i].key == key: return T[i].value
        # DELETED or another key: keep probing
    return NOT_FOUND

PROBE_INSERT(T, key, value):
    firstDeleted = NONE
    for step = 0 to m-1:
        i = PROBE(key, step)
        if T[i] has identical active key: return DUPLICATE
        if T[i] is DELETED and firstDeleted is NONE: firstDeleted = i
        if T[i] is EMPTY:
            target = firstDeleted if it exists else i
            T[target] = OCCUPIED(key,value); return SUCCESS
    if firstDeleted exists:
        T[firstDeleted] = OCCUPIED(key,value); return SUCCESS
    return NO_REACHABLE_SLOT

PROBE_DELETE(T, key):
    follow exactly PROBE_SEARCH's sequence
    if matching active key found: set its slot to DELETED; return SUCCESS
    return NOT_FOUND

PROBE_UPDATE(T, key, newValue):
    follow PROBE_SEARCH's sequence
    if matching active key found: replace only stored value; return SUCCESS
    return NOT_FOUND
~~~

**Caution:** Quadratic probing may revisit the same slots before reaching all m positions, depending on its coefficients. Finishing m probe attempts does not prove that every slot was examined.

#### Linear probing [Lecture: pp. 24–30]

Formula: **PROBE(k,i) = (h(k)+i) mod m**, with i=0,1,2,...; “try next slot” with wraparound.

For m=10, insert 12,22,32 → slots 2,3,4. The occupied run can attract further collisions: **primary clustering**.

#### Quadratic probing [Lecture: pp. 31–38]

Formula: **PROBE(k,i) = (h(k)+c1·i+c2·i²) mod m**. A common exercise uses c1=0, c2=1, making offsets 0,1,4,9,...

With m=11 and keys 22,33,44, all initially hash to 0. Inserting in this order gives slots **0,1,4**. This reduces adjacent clustering compared with linear probing, but keys with equal starting hash may share an entire sequence (**secondary clustering**).

**Important limitations:** Probing is not guaranteed to visit every slot. Example with m=8, h=0 and offset i² mod 8: candidate slots repeat **0,1,4,1,0,...**, never seeing slot 2 even if free. Some implementations must resize or choose better parameters.

#### Double hashing [Lecture: pp. 39–45]

Formula: **PROBE(k,i)=(h1(k)+i·h2(k)) mod m**. First hash gives starting index; second hash gives step size.

For m=11, h1(k)=k mod 11 and h2(k)=1+(k mod 10):
- key 22 → start 0 → slot 0;
- key 33 → start 0; step=4 → slot 4;
- key 44 → start 0; step=5 → slot 5.

To visit every slot before repeating, ensure **gcd(step,m)=1**. A nonzero step alone is not always enough for composite m.

**[Needs source check]** The professor explicitly flagged a numerical issue near his slide-40 double-hashing example. The independently calculated example above is **not** represented as his corrected slide answer.

#### Compare collision strategies

| Method | Storage | Advantage | Main drawback |
|---|---|---|---|
| Chaining | list of entries per bucket | Flexible occupancy, easy unlink | Extra pointer memory; long chains |
| Linear | in-array adjacent stepping | Simple, locality | Primary clustering |
| Quadratic | in-array growing offsets | Less primary clustering | Incomplete coverage, secondary clustering |
| Double | in-array key-dependent step | Different keys take different paths | Valid step-size design required |

---

## 4.3 Universal hashing — randomize the choice of hash function [Lecture: pp. 46–47]

**Problem:** One fixed hash function may distribute some key sets very poorly. A family of possible hash functions can be designed so randomly choosing **one function from the family** bounds pairwise collision risk.

In a **universal family**, for distinct keys x and y, probability over the random selection of h that h(x)=h(y) is at most 1/m. This is a formal **[Additional explanation]** of the idea conveyed by the professor. It does not guarantee zero collisions.

**Do not choose a different unrelated function for each lookup.** Once the table chooses h, its INSERT and SEARCH must agree, until the table is intentionally rebuilt.

The family construction and proof can be left for advanced study unless the examiner explicitly asks. What matters here is *random function selection*, not random answers.

---
