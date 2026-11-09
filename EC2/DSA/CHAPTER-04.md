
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

**Lecture boundary:** Session 01 is labeled **Oct 3, 2026** in its recording (Dictionary ADT through Universal Hashing, slide PDF pp. 4–47). Session 02 is labeled **Oct 10, 2026** (Bloom filters through the AVL introduction, PDF pp. 48–97), although initially described as Oct 9; the actual date remains a metadata discrepancy. The professor intends to return to AVL in a subsequent lecture. **Slides pp. 98–117: rank/range queries and k-d trees were introduced in Lecture 04 on October 31, 2026, and are now explained in §§4.7–4.8.**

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

## 4.4 Bloom filters — answer “is this key possibly here?” quickly [Lecture: pp. 48–52]

### 4.4.1 Start with a real situation: avoid expensive misses

A dictionary/database can answer an exact question: “Does key **cat** exist, and what value belongs to it?” But a lookup may need disk or network access, and sometimes the answer is *no*. Could we cheaply reject most missing keys **before** contacting expensive storage?

A **Bloom filter** does exactly this. It is a compact **membership filter**, not an exact dictionary. It maintains a sequence of bits (zeros and ones). It can say:

- **Definitely not present** — no need to inspect the expensive dictionary.
- **Possibly present** — the dictionary must confirm the answer.

It does **not** store original keys or values, cannot return a record, and cannot conclusively say “yes, the key exists.”

### 4.4.2 A tiny example before any mathematics

Imagine a 10-bit array indexed 0 through 9. Initially:

| Index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bit | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

We choose **k=3 hash functions**. Each function takes a key and returns an index, so every inserted key may set up to three bit positions. (These positions are given for illustration; actual hash functions would compute them.)

**[Lecture]** Insert **cat**: h1(cat)=2, h2(cat)=5, h3(cat)=8. Set bits 2,5,8 to one. Insert **dog**: h1(dog)=1, h2(dog)=5, h3(dog)=7. Set bits 1,5,7 to one.

Now:

| Index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Bit | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 0 |

**Question A:** An uninserted word fox hashes to [0,2,5]. Bit 0 is zero, so fox is **definitely not present**.

**Question B:** An uninserted word cow hashes to [1,5,8]. All three bits are one, even though cow was **not** inserted. The Bloom filter says **possibly present**: a **false positive**. (The cow/fox hash positions are independent examples, not exact instructor slide outputs.)

**Why no false negatives?** After inserting cat, its bits 2,5,8 remain one if insertion only sets bits and the filter is not corrupted or reconfigured. A later cat query therefore cannot find a zero among those positions. This guarantee depends on the same hash functions, no unsafe clearing, and consistent updates.

**Why deletion is unsafe?** Both cat and dog set bit 5. Clearing cat's bits 2,5,8 would also clear bit 5 required by dog, potentially causing a **false negative** for dog. A classical Bloom filter cannot safely delete an arbitrary member by simply resetting its bit positions. **[Additional explanation]** Counting Bloom filters instead maintain counters at positions and have different memory and correctness trade-offs.

### 4.4.3 The professor's two open questions: *How many bits? How many hash functions?*

**[Lecture]** The professor explicitly leaves these questions for students and says they are connected. Let's answer them **from zero**, without memorizing a formula first.

Define **three inputs/decisions**:

| Symbol | Meaning | Example |
|---|---|---|
| **n** | How many keys do you expect to insert? | 1,000 keys |
| **m** | How many bits does your filter have? | 10,000 bits |
| **k** | How many different hash positions do you calculate for each key? | We must decide |

There is one more business requirement: **p**, the false-positive rate you can tolerate when asking about keys that are actually absent. For example, p=0.01 means roughly **one false “possibly present” result per 100 absent-key queries on average**, under the usual probabilistic assumptions. It does **not** mean 1% of stored records are lost or incorrect.

**Step 1: What goes wrong with too few hash functions?**

Suppose n=1,000 and m=10,000. If k=1, every key attempts to set one bit. Many bits remain zero, which is good; but when an absent key checks a single position, it only takes one previously set bit to report possibly present. Approximate false-positive probability: **9.52%**.

**Step 2: Increasing k initially helps.**

With k=3, an absent key must find all three queried bits equal to one, which is harder. Approximate false-positive probability falls to **1.74%**.

**Step 3: But too many hash functions become harmful.**

Every inserted key sets k bits. With k=20 and 1,000 keys, we attempt **20,000 bit writes into only 10,000 bits**. Many writes hit already-set locations, and most bit positions eventually become one. A new absent key now has a substantial chance that *all* its 20 positions are already one. Approximate false-positive probability rises to **5.46%**.

**The crucial answer:** We want *enough* hashes to make an absent key unlikely to match all positions, **but not so many** that we saturate the bit array. There is a **best k for the chosen m and n**. You cannot select a meaningful optimal number of hash functions without knowing (or estimating) capacity **m** and expected keys **n**.

### 4.4.4 Compare choices numerically

For **n=1,000 records and m=10,000 bits**, these are **approximate expected false-positive rates**:

| Hash functions k | Approx. bits set | Approx. false-positive rate |
|---:|---:|---:|
| 1 | 952 / 10,000 | 9.52% |
| 2 | 1,813 / 10,000 | 3.29% |
| 3 | 2,592 / 10,000 | 1.74% |
| 4 | 3,297 / 10,000 | 1.18% |
| 5 | 3,935 / 10,000 | 0.94% |
| 6 | 4,512 / 10,000 | 0.84% |
| **7** | **5,034 / 10,000** | **0.82% (near optimum)** |
| 8 | 5,507 / 10,000 | 0.85% |
| 10 | 6,321 / 10,000 | 1.02% |
| 20 | 8,647 / 10,000 | 5.46% |

This table illustrates the central trade-off. A Bloom filter with **k=7** uses seven hash calculations per insertion/query and approximately half the array bits become one; that is close to ideal for this example. **k=7 is not a universal recommendation**. If m or n changes, the preferred k changes.

### 4.4.5 Derive the formulas, slowly

**[Additional explanation — standard Bloom-filter analysis, not an answer given verbally by the professor.]** We assume well-distributed, approximately independent hash outputs.

**A. Probability one bit remains zero after one hash write:** Each hash selects one out of m bits. For any fixed bit, the chance it is *not selected* is **(1−1/m)**.

**B. After inserting n keys using k hashes per key:** We perform k×n hash placements. Approximate chance a given bit is still zero:

\[
P(\text{bit is 0})=(1-1/m)^{kn}\approx e^{-kn/m}.
\]

**C. Therefore probability a particular bit is one:**

\[
P(\text{bit is 1})\approx 1-e^{-kn/m}.
\]

**D. An absent query returns possibly present only when *all k positions* are one.** Under our independence approximation:

\[
\boxed{p\approx(1-e^{-kn/m})^k}.
\]

**E. Minimize this probability as k varies** while n and m stay fixed. Standard calculus (differentiating log p with respect to k) gives:

\[
\boxed{k_{\mathrm{opt}}\approx \frac{m}{n}\ln 2}.
\]

Here **ln 2 ≈ 0.693**. For n=1,000 and m=10,000:

\[
k\approx (10000/1000)\times0.693=6.93 \Rightarrow \boxed{7\text{ hashes}}.
\]

You compute a continuous optimum, then select a suitable nearby **positive integer**. That is *exactly why seven was best* in our earlier table. We didn't assume seven; **we calculated it**.

### 4.4.6 What if I know n and desired error rate p, but not m?

This is the reverse design problem. We want enough bits to meet a target p with approximately optimal k. At the optimal k, about half the bits are one; substituting the optimal k into the formula above and rearranging yields:

\[
\boxed{m\approx-\frac{n\ln p}{(\ln2)^2}}.
\]

Where **(ln2)² ≈ 0.48045**. Follow this procedure:

1. Decide expected **n** (anticipated number of inserted keys).
2. Decide acceptable **p** (false-positive probability among *absent* queries).
3. Calculate bit count **m**, rounding upward.
4. Calculate **k ≈ (m/n)ln2**, round to a practical positive integer.
5. Check the approximate rate using the first formula and test the real implementation.

**Fully worked example: 1,000 customers; acceptable 1% false positives**

- n=1,000, p=0.01.
- ln(0.01)≈−4.60517, so m≈−1000×(−4.60517)/0.48045≈**9,585.06 bits**.
- Round up: **m=9,586 bits**, or ceil(9,586/8)=**1,199 bytes** of raw bit storage (plus implementation overhead).
- k≈(9,586/1,000)×0.693≈**6.64**, so choose **k=7 hash functions**.
- If the business needs fewer false positives, allocate more bits or change the design; don't arbitrarily increase k without checking the trade-off.

**At larger scale: one million keys**, same 1% target:
- m≈**9,585,059 bits**, roughly **1.20 MB** of raw bits.
- k≈**7** hashes.
- The optimal k stays near seven because the ratio m/n stays roughly the same.

### 4.4.7 The most useful exam comparison

| Known | Unknown | Solve |
|---|---|---|
| n=1,000; m=10,000 | Best k? | k≈(m/n)ln2≈6.93 → **7** |
| n=1,000; target p=1% | Bits m? Then k? | m≈9,586 bits, then **7** hashes |
| n doubles; m fixed | What happens? | Filter fills up more; p generally increases |
| n doubles; same p required | What happens? | m must roughly double; k can stay similar |
| k increases forever | Does accuracy always improve? | **No**: saturation eventually makes false positives worse |

### 4.4.8 The actual algorithms

~~~text
BLOOM_INSERT(bits, key, hashes[1..k]):
    for each hash function h in hashes:
        bits[h(key) mod m] = 1

BLOOM_MIGHT_CONTAIN(bits, key, hashes[1..k]):
    for each hash function h in hashes:
        if bits[h(key) mod m] == 0:
            return DEFINITELY_NOT_PRESENT
    return POSSIBLY_PRESENT

EXACT_LOOKUP(key):
    if BLOOM_MIGHT_CONTAIN(key) == DEFINITELY_NOT_PRESENT:
        return NOT_FOUND
    return originalDictionary.SEARCH(key)
~~~

Time: **O(k)** hash calculations/bit operations for each insert or query (assuming hash evaluations constant-time); space: **m bits** plus hash configuration. For long strings, hash computation also depends on input length.

**Exam traps:** “Possibly present” is not “definitely present.” **Number of hash functions (k) is not the same thing as number of keys (n).** More hashes are not always better. Deletion isn't safe by clearing bits. Bloom is a probabilistic prefilter, not a replacement for exact storage.

---

## 4.5 Binary Search Trees (BST) — use ordering instead of hashing [Lecture: pp. 53–71]

### 4.5.1 Why a tree at all?

A hash table is excellent for **known-key** lookup, but doesn't ordinarily preserve keys in sorted order. A BST keeps keys **ordered by their position in a binary tree**. It can support exact-key search and sorted traversal.

A **binary tree** allows at most two children per node. A **BST** has a stronger recursive rule: for **every node**, all keys *anywhere* in its **left subtree** are smaller, and all keys *anywhere* in its **right subtree** are larger. Assume keys are unique (the dictionary policy used in these lectures). Checking only immediate children is insufficient.

Consider this tree formed by inserting 50,30,70,20,40,60,80:

~~~text
              50
           /      \
         30        70
        /  \      /  \
      20    40   60   80
~~~

At node 50, **all** of {20,30,40} are less than 50, and **all** of {60,70,80} are greater. At 30, 20<30<40, and similarly for node 70.

**Terminology:** 50=root; 20,40,60,80=leaves; 30 is parent of 20 and 40; the subtree rooted at 30 contains {30,20,40}; the height of root is 3 under our height convention.

### 4.5.2 Search — make exactly one left/right decision per node

Search for **25**:

1. Compare with root 50. Since 25<50, go left to 30 (discard 50's right subtree).
2. At 30, 25<30, go left to 20.
3. At 20, 25>20, so go right. That child is NULL.
4. Return NOT_FOUND.

We visited only 50→30→20, not every node in the tree. Search cost depends on path length (height), not simply total nodes.

~~~text
BST_SEARCH(root,key):
    current = root
    while current != NULL:
        if key == current.key: return current.value
        if key < current.key: current = current.left
        else: current = current.right
    return NOT_FOUND
~~~

### 4.5.3 Insert — follow the same comparisons

Insert **25** in the example:

- At 50, go left; at 30, go left; at 20, go right.
- The right child of 20 is NULL; create new node 25 and connect it there.
- The new node satisfies every ancestor's restrictions: 25>20, 25<30, 25<50.

~~~text
BST_INSERT(root,key,value):
    if root == NULL: return NEW_NODE(key,value)
    if key < root.key: root.left = BST_INSERT(root.left,key,value)
    else if key > root.key: root.right = BST_INSERT(root.right,key,value)
    else: return DUPLICATE_KEY   # no second copy of the key
    return root
~~~

For executable recursion, implementations need a consistent duplicate-key return type or exception rather than plugging DUPLICATE_KEY into a child pointer. The pseudocode emphasizes the decision logic, not an exact programming-language API.

### 4.5.4 Delete — understand three distinct cases

**Case A: Node has no children (leaf).** Remove its parent link. For example, delete leaf 20 from the original tree; 30.left becomes NULL.

**Case B: Node has one child.** Connect its only child directly to the deleted node's parent. If 30 has only child 40 after deleting 20, deleting 30 makes 50.left point to 40. This preserves the relative ordering.

**Case C: Node has two children.** You cannot simply erase the node, because both subtrees must remain correctly attached.

Take the **original** example and delete root **50** (two children):
1. Go to its right subtree, rooted at 70.
2. Find that subtree's **smallest key**: follow left links from 70 to 60. So the **inorder successor is 60**.
3. Copy **both key and associated value** from 60 into the old 50 node.
4. Remove the original 60 node from its previous location.
5. The final root is 60. The right subtree is still rooted at 70, now with no left child; left subtree remains rooted at 30.

~~~text
BST_MIN(node):
    while node.left != NULL: node = node.left
    return node

BST_DELETE(root,key):
    if root == NULL: return NULL
    if key < root.key: root.left = BST_DELETE(root.left,key)
    else if key > root.key: root.right = BST_DELETE(root.right,key)
    else:
        if root.left == NULL: return root.right
        if root.right == NULL: return root.left
        successor = BST_MIN(root.right)
        root.key = successor.key
        root.value = successor.value
        root.right = BST_DELETE(root.right,successor.key)
    return root
~~~

**Why successor?** All keys in the right subtree exceed the deleted key. Its minimum is the *next larger* key, so moving it into the deleted node's position preserves sorted order. **[Additional explanation]** One can instead use the maximum key in the left subtree (inorder predecessor) if the deletion algorithm handles it consistently. The professor demonstrates successor.

**Important edge:** The successor may have a **right child**. Removing the successor's original node must splice that child upward, not discard it.

### 4.5.5 Inorder traversal and time complexity

**Inorder** means left subtree → node → right subtree. For the original tree: **20,30,40,50,60,70,80**, in increasing order.

BST operations take **O(h)** time, where h is tree height:
- Balanced shape: h≈O(log n), so search/insert/delete O(log n).
- Skewed shape: insert 10,20,30,40,50,60,70 in sorted order into a *plain* BST; every new key is a right child, h≈n, so operations may be O(n).

This is why “BST” alone does **not** promise logarithmic search time.

**[Slide/additional explanation: p. 61] Building a balanced BST from a sorted array:** Select the middle element as root; recursively repeat for left and right halves. Using array indices start and end, compute middle as start + (end−start)//2. The slide's displayed expression is ambiguous without parentheses; this is the corrected, conventional form. This construction takes O(n) time for n sorted array entries.

---

## 4.6 AVL Trees — keep the BST balanced after updates [Lecture: pp. 72–97]

### 4.6.1 The motivation

Suppose users register in increasing ID order. A plain BST can degenerate into a long chain. An **AVL tree** is a BST that repairs itself after insertions and deletions, keeping the height **O(log n)**.

It preserves **both** invariants:

1. BST ordering: all smaller keys on the left, all larger keys on the right (recursively).
2. Height balance: at **every node**, the left and right subtree heights differ by at most one.

**Balance factor:**

\[
BF(x)=\operatorname{height}(x.left)-\operatorname{height}(x.right).
\]

Allowed: **-1, 0, +1**.
- +1 → left subtree one level taller.
- -1 → right subtree one level taller.
- 0 → equal height.
- +2 or -2 → that node is unbalanced and requires correction.

**Not a count of nodes:** A subtree can contain more nodes than another without being taller. We compare **heights**, not numbers of keys.

### 4.6.2 Work out balance factors by hand

Before any rotation, insert 10,20,30 into an empty tree (ordinary BST placement):

~~~text
  10
    \
     20
       \
        30
~~~

Our convention: height(NULL)=0, height(leaf)=1.

- At 30: left=0, right=0, BF=0, height=1.
- At 20: left=0, right=1, BF=**-1**, height=2.
- At 10: left=0, right=2, BF=**-2**, height=3.

Node 10 violates the AVL rule. We need a rotation.

### 4.6.3 What does rotation *actually* do?

A rotation **changes links**, not sorted key order. Suppose z has a right child y, and y has left subtree T.

**LEFT_ROTATE(z)**:
1. Make y the new root of this small subtree.
2. Put z as y's **left** child.
3. Move y's old **left** subtree T to z's **right** child.
4. Recompute height(z), then height(y), and reconnect y to the parent above.

Why move T to z.right? Before rotation, every key in T is **greater than z** but **less than y**. That property remains true afterward. **Dropping T would lose records.**

**RIGHT_ROTATE(z)** is the exact mirror: let y=z.left, save T=y.right, make y.right=z and z.left=T.

~~~text
LEFT_ROTATE(z):
    y = z.right
    T = y.left
    y.left = z
    z.right = T
    UPDATE_HEIGHT(z)
    UPDATE_HEIGHT(y)
    return y

RIGHT_ROTATE(z):
    y = z.left
    T = y.right
    y.right = z
    z.left = T
    UPDATE_HEIGHT(z)
    UPDATE_HEIGHT(y)
    return y
~~~

**What happens to our 10→20→30 chain?** This is a **right-right (RR)** imbalance at 10. LEFT_ROTATE(10) gives:

~~~text
     20
    /  \
   10   30
~~~

Every node now has BF=0. The key sequence still reads 10,20,30 from left to right.

### 4.6.4 All four cases, without memorizing blindly

The letters name the direction of the **heavy path down from the first unbalanced ancestor**.

| Case | Insert order | Heavy path | Repair | Final root |
|---|---|---|---|---|
| **LL** | 30,20,10 | left then left | **RIGHT** rotate 30 | 20 |
| **RR** | 10,20,30 | right then right | **LEFT** rotate 10 | 20 |
| **LR** | 30,10,20 | left then right | **LEFT** rotate child 10, then **RIGHT** rotate 30 | 20 |
| **RL** | 10,30,20 | right then left | **RIGHT** rotate child 30, then **LEFT** rotate 10 | 20 |

**Double rotation intuition:** In LR, the inserted key is inside the left child's **right** subtree. First rotate the child left to move the middle key up; then rotate the unbalanced ancestor right. In RL do the mirror. Both steps must preserve the middle subtrees.

For each sequence above the final tree is root 20 with children 10 and 30. The direction of rotation is the opposite of the outer-heavy direction; LR/RL are fixed in two stages.

### 4.6.5 AVL insertion — first BST insert, then repair

~~~text
AVL_INSERT(root,key,value):
    if root == NULL: return NEW_NODE(key,value,height=1)
    if key < root.key: root.left = AVL_INSERT(root.left,key,value)
    else if key > root.key: root.right = AVL_INSERT(root.right,key,value)
    else: handle DUPLICATE according to dictionary API
    UPDATE_HEIGHT(root)
    balance = HEIGHT(root.left)-HEIGHT(root.right)
    if balance > 1:            # left heavy
        if BF(root.left) < 0: root.left = LEFT_ROTATE(root.left)
        return RIGHT_ROTATE(root)
    if balance < -1:           # right heavy
        if BF(root.right) > 0: root.right = RIGHT_ROTATE(root.right)
        return LEFT_ROTATE(root)
    return root
~~~

**Why updating height bottom-up matters:** Insertion occurs at a leaf. Only ancestors of that changed leaf can have altered heights. While returning upward, update their heights and balance factors. An AVL insertion needs balancing around the first unbalanced ancestor; a correct implementation preserves logarithmic height.

### 4.6.6 AVL deletion — same BST deletion, possibly multiple repairs

AVL deletion begins with the exact **three BST cases** (leaf, one child, two children). After deletion, walk back up the ancestor path, updating heights and correcting BF violations.

A deleted node can make one subtree **shorter**, and a balancing rotation may further change heights; therefore **multiple ancestors may need rebalancing**, unlike the usual single local repair after AVL insertion.

~~~text
AVL_DELETE(root,key):
    if root == NULL: return NULL
    if key < root.key: root.left = AVL_DELETE(root.left,key)
    else if key > root.key: root.right = AVL_DELETE(root.right,key)
    else:
        if root.left == NULL: return root.right
        if root.right == NULL: return root.left
        successor = MIN_NODE(root.right)
        root.key = successor.key
        root.value = successor.value
        root.right = AVL_DELETE(root.right,successor.key)
    UPDATE_HEIGHT(root)
    if BF(root) > 1:
        if BF(root.left) < 0: root.left = LEFT_ROTATE(root.left)
        return RIGHT_ROTATE(root)
    if BF(root) < -1:
        if BF(root.right) > 0: root.right = RIGHT_ROTATE(root.right)
        return LEFT_ROTATE(root)
    return root
~~~

**A source correctness point:** The provisional slide p. 96 omits copying **successor.value** when replacing a two-child node. That would be incorrect for a key–value dictionary (key and value would become mismatched). Our reference deliberately copies **both**. The professor also mentions a missing node 10 in an AVL example near the slide-83 discussion. Exact corrected figure remains **[Needs source check]**.

### 4.6.7 AVL deletion example, fully calculated [Additional explanation]

Start with this **valid AVL**:

~~~text
             30
           /    \
         20      50
        /       /  \
       10      40   60
              /  \    \
             35   45   70
~~~

Before deletion, h(20)=2, h(40)=2, h(60)=2, h(50)=3. BF(30)=2−3=−1, valid. **Delete leaf 10**:

- 20 becomes a leaf: h(20)=1.
- 50's subtree remains height 3.
- BF(30)=1−3=**-2**. Unbalanced: right-heavy.
- BF(50)=0 (left subtree height 2, right subtree height 2).
- Apply LEFT_ROTATE(30). The updated root becomes **50** and previous root 30 becomes its left child; 40 moves to be 30's right child.

~~~text
              50
            /    \
          30      60
         /  \       \
        20   40      70
            /  \
           35  45
~~~

Now at 30, left height=1, right height=2 → BF=-1; at 50, left height=3, right height=2 → BF=+1. **Every node is balanced**, and inorder sorting is preserved.

### 4.6.8 Complexity and engineering implications

With correct AVL balancing, tree height h=O(log n). SEARCH/INSERT/DELETE therefore take **O(log n) worst case**. A plain BST can degrade to O(n). The trade-off is extra height bookkeeping and rotations; AVL is worth considering when ordered data and bounded search cost matter.

**Exam traps:** Height difference is not descendant count. Recompute heights after rotations. Connect the returned new subtree root to the parent. During two-child deletion copy the value as well as the key. The professor says AVL will be revisited next session, so this coverage remains *introduced, not chapter finished*.

---


### 4.6.9 Lecture 03 — AVL deep dive: rotation mechanics, not a new chapter

**[Lecture: recording labeled 24 October 2026, 1h 55m 4s]** The professor revisits AVL balance factors, explains the two underlying pointer operations in detail, gives **five LEFT_ROTATE and five RIGHT_ROTATE slide exercises**, derives how to choose LL/RR/LR/RL programmatically, and dry-runs two AVL insertions. He ends with a **brief deletion recap**. No rank/range or k-d tree lecture is established here.

**Learning path:** Understand the five movable pieces of a rotation → follow pointer assignments → practise the 10 problems → derive rotation selection from height differences → trace recursive calls down and back up → complete the 28, 27 and 26 insertion cases → distinguish insertion versus deletion.

**Height convention for this master text:** height(NULL)=0 and height(leaf)=1, so BF(node)=height(left)-height(right). Some slide diagrams use a different starting height for empty nodes; never mix two conventions in one calculation. Consistent conventions give the same BF.

### 4.6.10 How a rotation works: five pieces Z, Y, A, T and C

**[Lecture: PDF pp. 76–78]** Before changing any links, identify five objects. Z is the current subtree root, Y is the child that will rise, A and C are outside subtrees that stay attached, and **T is the middle subtree that must move**. The professor repeatedly asks students to identify these five objects.

#### LEFT_ROTATE(Z): the right child Y rises

**Before:**
- Y = Z.right; A = Z.left.
- T = Y.left; C = Y.right.
- Because the tree is a BST, all keys in A are less than Z; all keys in T lie strictly **between Z and Y**; all keys in C are greater than Y.

**After:**
- Y is the new local root.
- Z becomes Y.left.
- T becomes Z.right.
- A remains Z.left; C remains Y.right.
- Update Z's height, then Y's; return **Y**.

~~~text
LEFT_ROTATE(Z):
    Y = Z.right
    T = Y.left
    Y.left = Z
    Z.right = T
    UPDATE_HEIGHT(Z)
    UPDATE_HEIGHT(Y)
    return Y
~~~

**Why must T move?** T contains keys greater than Z but smaller than Y. Since Z has moved below Y, these keys belong to the **right of Z**. If you discard T, you lose data. If you attach T on the wrong side, the BST order becomes invalid.

**Independent concrete example:** Z=20, Y=40, A contains 10, T contains 30 and 35, C contains 50. A left rotation at 20 produces local root 40, with left child 20 (left=10, right=30 containing 35) and right=50. The inorder keys remain **10,20,30,35,40,50**.

#### RIGHT_ROTATE(Z): the left child Y rises

**Before:**
- Y = Z.left; A = Y.left.
- T = Y.right; C = Z.right.
- Inorder relation: A < Y < T < Z < C, treating subtrees as key ranges.

**After:**
- Y is the new local root.
- Z becomes Y.right.
- T becomes Z.left.
- A remains Y.left; C remains Z.right.
- Update Z's height, then Y's; return **Y**.

~~~text
RIGHT_ROTATE(Z):
    Y = Z.left
    T = Y.right
    Y.right = Z
    Z.left = T
    UPDATE_HEIGHT(Z)
    UPDATE_HEIGHT(Y)
    return Y
~~~

**Key exam idea:** Rotations move **links**, not keys. The middle subtree T must be preserved. Returning **Y**, not Z, matters because the caller may have to connect the *new* root to the original parent. Both exact rotation algorithms are in the professor's PDF p. 78.

### 4.6.11 Ten complete rotation problems — question first, solution second

**Source:** Chapter 4 PDF pp. **79–82**, five LEFT_ROTATE questions (Q1–Q5) and five RIGHT_ROTATE questions (Q6–Q10). The source slides display a starting tree and four *picture* choices; a reader who cannot see those slides needs the complete original data. Each problem below therefore supplies the **starting tree**, the **instruction**, what to determine, the algorithmic reasoning and the **final tree**. The letter A/B/C/D is kept only to cross-check the slide; the answer does **not** depend on seeing it.

**Reading the diagrams:** “L” means *left child* and “R” means *right child*. Indentation identifies the parent. These are BST pointer rotations, **not** insertion sequences; the question does *not* ask you to decide whether an AVL rotation is needed. In these ten questions, the operation is explicitly specified. The final structure must preserve the exact set of keys and their sorted inorder traversal.

**Recipe:** Identify Z (the node named in the problem), Y (the child on the rotating side), and T (the middle subtree). **LEFT(Z):** Y=Z.right; T=Y.left; set Y.left=Z and Z.right=T. **RIGHT(Z):** Y=Z.left; T=Y.right; set Y.right=Z and Z.left=T. Return Y as the new local root. Leave all outside branches intact.

#### Exercise Q1 — LEFT_ROTATE(20)

**Question / given:** You are given the BST below. **Perform one LEFT rotation at node 20**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
20
├── L: 10
└── R: 30
    ├── L: 25
    └── R: 40
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=20.** Because this is a LEFT rotation, **Y=30** is Z.right, the child that moves up.
2. **Save T=25 (including all its descendants).** This is Y.left, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.left = Z** and **Z.right = 25**. The outside A subtree rooted at 10 stays where it was. The outside C subtree rooted at 40 stays where it was.
4. **Return Y=30** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
30
├── L: 20
│   ├── L: 10
│   └── R: 25
└── R: 40
```

**Check:** The inorder key sequence before and after is **10, 20, 25, 30, 40**; the BST property and every key are preserved. **Correct slide option: B.**

#### Exercise Q2 — LEFT_ROTATE(15)

**Question / given:** You are given the BST below. **Perform one LEFT rotation at node 15**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
15
├── L: 8
└── R: 22
    └── R: 30
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=15.** Because this is a LEFT rotation, **Y=22** is Z.right, the child that moves up.
2. **Save T=NULL.** This is Y.left, the middle subtree. There is no middle subtree to move in this example.
3. **Rewire links:** Set **Y.left = Z** and **Z.right = NULL**. The outside A subtree rooted at 8 stays where it was. The outside C subtree rooted at 30 stays where it was.
4. **Return Y=22** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
22
├── L: 15
│   └── L: 8
└── R: 30
```

**Check:** The inorder key sequence before and after is **8, 15, 22, 30**; the BST property and every key are preserved. **Correct slide option: A.**

#### Exercise Q3 — LEFT_ROTATE(40)

**Question / given:** You are given the BST below. **Perform one LEFT rotation at node 40**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
40
├── L: 20
└── R: 60
    ├── L: 50
    │   ├── L: 45
    │   └── R: 55
    └── R: 70
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=40.** Because this is a LEFT rotation, **Y=60** is Z.right, the child that moves up.
2. **Save T=50 (including all its descendants).** This is Y.left, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.left = Z** and **Z.right = 50**. The outside A subtree rooted at 20 stays where it was. The outside C subtree rooted at 70 stays where it was.
4. **Return Y=60** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
60
├── L: 40
│   ├── L: 20
│   └── R: 50
│       ├── L: 45
│       └── R: 55
└── R: 70
```

**Check:** The inorder key sequence before and after is **20, 40, 45, 50, 55, 60, 70**; the BST property and every key are preserved. **Correct slide option: C.**

#### Exercise Q4 — LEFT_ROTATE(25) (corrected source values)

**Question / given:** You are given the BST below. **Perform one LEFT rotation at node 25**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
25
├── L: 15
└── R: 35
    ├── L: 30
    └── R: 45
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=25.** Because this is a LEFT rotation, **Y=35** is Z.right, the child that moves up.
2. **Save T=30 (including all its descendants).** This is Y.left, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.left = Z** and **Z.right = 30**. The outside A subtree rooted at 15 stays where it was. The outside C subtree rooted at 45 stays where it was.
4. **Return Y=35** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
35
├── L: 25
│   ├── L: 15
│   └── R: 30
└── R: 45
```

**Check:** The inorder key sequence before and after is **15, 25, 30, 35, 45**; the BST property and every key are preserved. **Correct slide option: B.**

**Source correction:** The printed Q4 starting picture contains a duplicate **35** and a value later corrected during the lecture. The professor instructs students to treat the duplicate as **30** and also corrects **40→45** during discussion. The starting tree and answer shown here use the **corrected, valid unique-key BST**. They are **not** an unaltered transcription of the flawed slide.

#### Exercise Q5 — LEFT_ROTATE(50)

**Question / given:** You are given the BST below. **Perform one LEFT rotation at node 50**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
50
├── L: 30
└── R: 70
    ├── L: 60
    │   ├── L: 55
    │   └── R: 65
    └── R: 90
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=50.** Because this is a LEFT rotation, **Y=70** is Z.right, the child that moves up.
2. **Save T=60 (including all its descendants).** This is Y.left, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.left = Z** and **Z.right = 60**. The outside A subtree rooted at 30 stays where it was. The outside C subtree rooted at 90 stays where it was.
4. **Return Y=70** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
70
├── L: 50
│   ├── L: 30
│   └── R: 60
│       ├── L: 55
│       └── R: 65
└── R: 90
```

**Check:** The inorder key sequence before and after is **30, 50, 55, 60, 65, 70, 90**; the BST property and every key are preserved. **Correct slide option: C.**

#### Exercise Q6 — RIGHT_ROTATE(30)

**Question / given:** You are given the BST below. **Perform one RIGHT rotation at node 30**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
30
├── L: 20
│   ├── L: 10
│   └── R: 25
└── R: 40
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=30.** Because this is a RIGHT rotation, **Y=20** is Z.left, the child that moves up.
2. **Save T=25 (including all its descendants).** This is Y.right, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.right = Z** and **Z.left = 25**. The outside A subtree rooted at 10 stays where it was. The outside C subtree rooted at 40 stays where it was.
4. **Return Y=20** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
20
├── L: 10
└── R: 30
    ├── L: 25
    └── R: 40
```

**Check:** The inorder key sequence before and after is **10, 20, 25, 30, 40**; the BST property and every key are preserved. **Correct slide option: B.**

#### Exercise Q7 — RIGHT_ROTATE(40)

**Question / given:** You are given the BST below. **Perform one RIGHT rotation at node 40**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
40
├── L: 25
│   └── L: 10
└── R: 60
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=40.** Because this is a RIGHT rotation, **Y=25** is Z.left, the child that moves up.
2. **Save T=NULL.** This is Y.right, the middle subtree. There is no middle subtree to move in this example.
3. **Rewire links:** Set **Y.right = Z** and **Z.left = NULL**. The outside A subtree rooted at 10 stays where it was. The outside C subtree rooted at 60 stays where it was.
4. **Return Y=25** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
25
├── L: 10
└── R: 40
    └── R: 60
```

**Check:** The inorder key sequence before and after is **10, 25, 40, 60**; the BST property and every key are preserved. **Correct slide option: C.**

#### Exercise Q8 — RIGHT_ROTATE(80)

**Question / given:** You are given the BST below. **Perform one RIGHT rotation at node 80**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
80
├── L: 50
│   ├── L: 30
│   └── R: 60
│       ├── L: 55
│       └── R: 70
└── R: 90
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=80.** Because this is a RIGHT rotation, **Y=50** is Z.left, the child that moves up.
2. **Save T=60 (including all its descendants).** This is Y.right, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.right = Z** and **Z.left = 60**. The outside A subtree rooted at 30 stays where it was. The outside C subtree rooted at 90 stays where it was.
4. **Return Y=50** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
50
├── L: 30
└── R: 80
    ├── L: 60
    │   ├── L: 55
    │   └── R: 70
    └── R: 90
```

**Check:** The inorder key sequence before and after is **30, 50, 55, 60, 70, 80, 90**; the BST property and every key are preserved. **Correct slide option: D.**

#### Exercise Q9 — RIGHT_ROTATE(65)

**Question / given:** You are given the BST below. **Perform one RIGHT rotation at node 65**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
65
├── L: 45
│   └── R: 55
│       └── R: 60
└── R: 80
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=65.** Because this is a RIGHT rotation, **Y=45** is Z.left, the child that moves up.
2. **Save T=55 (including all its descendants).** This is Y.right, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.right = Z** and **Z.left = 55**. The outside A subtree is empty. The outside C subtree rooted at 80 stays where it was.
4. **Return Y=45** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
45
└── R: 65
    ├── L: 55
    │   └── R: 60
    └── R: 80
```

**Check:** The inorder key sequence before and after is **45, 55, 60, 65, 80**; the BST property and every key are preserved. **Correct slide option: B.**

#### Exercise Q10 — RIGHT_ROTATE(100)

**Question / given:** You are given the BST below. **Perform one RIGHT rotation at node 100**. What is the new root of this local tree, how do the child links change, and which slide option shows the result?

**Starting tree:**

```text
100
├── L: 75
│   ├── L: 60
│   │   └── L: 50
│   └── R: 90
└── R: 120
```

**What you must find:** The rotated subtree root and *every* changed parent–child relationship. No node may be dropped.

**Solve it step by step:**

1. **Identify Z=100.** Because this is a RIGHT rotation, **Y=75** is Z.left, the child that moves up.
2. **Save T=90 (including all its descendants).** This is Y.right, the middle subtree. It must move, not disappear.
3. **Rewire links:** Set **Y.right = Z** and **Z.left = 90**. The outside A subtree rooted at 60 stays where it was. The outside C subtree rooted at 120 stays where it was.
4. **Return Y=75** as the rotated subtree root; reconnect it to its previous parent if this subtree was part of a larger tree.

**Final tree (answer):**

```text
75
├── L: 60
│   └── L: 50
└── R: 100
    ├── L: 90
    └── R: 120
```

**Check:** The inorder key sequence before and after is **50, 60, 75, 90, 100, 120**; the BST property and every key are preserved. **Correct slide option: D.**

**Final self-test:** Close the answer portion and solve any two random questions again. Before looking at the final tree, say out loud: *What is Z? What is Y? Where does the middle subtree T go? What is the returned local root?* If you can explain those four facts, you no longer need the original multiple-choice slide.

### 4.6.12 From visual patterns to the IDENTIFY_ROTATION decision algorithm

**[Lecture: PDF pp. 83–86]** The computer cannot inspect a drawing. It must use numbers. First compute BF(Z)=h(Z.left)-h(Z.right). Then, **only if Z is unbalanced**, check the balance factor of its heavy child.

| BF at Z | BF at relevant child | Case | Rotate |
|---|---|---|---|
| BF(Z)>+1 (left heavy) | BF(Z.left)>=0 | **LL** | RIGHT_ROTATE(Z) |
| BF(Z)>+1 | BF(Z.left)<0 | **LR** | LEFT_ROTATE(Z.left), then RIGHT_ROTATE(Z) |
| BF(Z)<−1 (right heavy) | BF(Z.right)<=0 | **RR** | LEFT_ROTATE(Z) |
| BF(Z)<−1 | BF(Z.right)>0 | **RL** | RIGHT_ROTATE(Z.right), then LEFT_ROTATE(Z) |
| −1<=BF(Z)<=+1 | — | Balanced | No rotation |

**Interpret the two letters:** BF(Z)>1 tells you the first direction is **Left**. Checking BF of that left child tells you whether the second direction is Left or Right. For a right-heavy Z, the same reasoning applies symmetrically.

**Special attention to equality:** The professor's p. 85 algorithm uses **>=0** for LL and **<=0** for RR. A balanced child with BF=0 can occur when **deletion** makes the parent imbalanced. It still uses a single rotation; don't use a test that wrongly classifies child BF=0 as LR/RL.

~~~text
REBALANCE(Z):
    UPDATE_HEIGHT(Z)
    if BF(Z) > 1:
        if BF(Z.left) < 0:
            Z.left = LEFT_ROTATE(Z.left)     # LR first step
        return RIGHT_ROTATE(Z)               # LL or LR finish
    if BF(Z) < -1:
        if BF(Z.right) > 0:
            Z.right = RIGHT_ROTATE(Z.right)  # RL first step
        return LEFT_ROTATE(Z)                # RR or RL finish
    return Z
~~~

**Don't confuse the name and repair:** LL means *left-side growth along a left-side path*, but the repair is a **right rotation**. RR needs a **left rotation**. LR/RL are the two inside cases with two primitive rotations.



### 4.6.13 Recursive AVL insertion: going down, returning up

**[Lecture: PDF p. 88, transcript pp. 18–23.]** The professor stresses two phases:

**Downward:** compare the inserted key to the current node, recursively descend left or right, then create a new leaf when the relevant pointer is NULL.

**Upward:** each recursive call returns the **root of its modified subtree** to its caller. The parent replaces its old child pointer with that returned root, updates its height and BF, rotates if needed, and returns upward again. A rotation may change the subtree root, so simply calling insertion without saving its returned node is incorrect.

~~~text
AVL_INSERT(node,key,value):
    if node == NULL: return NEW_NODE(key,value,height=1)
    if key < node.key: node.left = AVL_INSERT(node.left,key,value)
    else if key > node.key: node.right = AVL_INSERT(node.right,key,value)
    else: return node    # dictionary rejects duplicate key
    UPDATE_HEIGHT(node)
    return REBALANCE(node)
~~~

**Only insertion-path ancestors can be affected.** Inserting in the left subtree of root 50 does not change heights in an unrelated right subtree. For insertion into a previously valid AVL, a repair at the *lowest unbalanced ancestor* suffices; an LR/RL repair can nonetheless involve **two individual rotations** at that one rebalancing site.

### 4.6.14 Complete problem A — Insert 28 into an existing AVL tree

**Source:** Chapter 4 PDF pp. 90–92 and the October 24 lecture transcript. The slide establishes the relevant insertion path 50→30→20→25→27. **The complete displayed tree below is an independently constructed, AVL-valid completion of those source-supported links**, not a claimed verbatim transcription of every peripheral branch in the slide. Those additional branches let a reader solve and verify a complete standalone tree without the video.

**Question (self-contained adaptation of the lecturer's example):** The valid AVL tree shown below already contains the keys 10, 20, 25, 27, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85. **Insert key 28** using AVL_INSERT. Show (a) the comparison path; (b) the first unbalanced node and its balance factor; (c) rotation(s); (d) the final tree and whether the overall root changes.

**Given — starting AVL tree (before inserting 28):**

~~~text
50
├── L: 30
│   ├── L: 20
│   │   ├── L: 10
│   │   └── R: 25
│   │       └── R: 27
│   └── R: 40
│       ├── L: 35
│       └── R: 45
└── R: 70
    ├── L: 60
    │   ├── L: 55
    │   └── R: 65
    └── R: 80
        ├── L: 75
        └── R: 85
~~~

**What must be found:** The correct location for new key 28 **and** a fully valid AVL after rebalancing. Use height(NULL)=0, height(leaf)=1 and BF=left height−right height.

**Step 1 — descend as in a BST:** At 50, 28<50, so go left to 30; at 30, 28<30, so go left to 20; at 20, 28>20, so go right to 25; at 25, 28>25, so go right to 27; at 27, 28>27, so attach 28 as its right child. The visited path is **50 → 30 → 20 → 25 → 27 → NULL**.

**Step 2 — return from recursion and recompute:** Node 28 is a leaf of height 1. Node 27 has left height 0 and right height 1, so BF(27)=−1, which is valid. Next, at node 25, left height 0 and right height 2, so **BF(25)=−2**, invalid.

**Step 3 — identify the required repair:** Node 25 is right-heavy, and its right child 27 has BF(27)=−1, also right-heavy. This is an **RR** imbalance. Perform **LEFT_ROTATE(25)**. That makes 27 the new root of this *local subtree*; 25 is its left child and 28 its right child.

**Step 4 — reconnect the new subtree root:** The recursive call from node 20 originally targeted its right child 25. After the rotation it returns **27**, so set 20.right=27. Update height/BF on the return path 20→30→50. The other branches were never traversed or changed.

**Final answer — AVL tree after insertion and rotation:**

~~~text
50
├── L: 30
│   ├── L: 20
│   │   ├── L: 10
│   │   └── R: 27
│   │       ├── L: 25
│   │       └── R: 28
│   └── R: 40
│       ├── L: 35
│       └── R: 45
└── R: 70
    ├── L: 60
    │   ├── L: 55
    │   └── R: 65
    └── R: 80
        ├── L: 75
        └── R: 85
~~~

**Verification:** The exact same existing keys are preserved, key 28 is inserted once, every left subtree key is smaller than its parent, and all node balance factors are in {−1,0,+1}. **Final overall root = 50; new local subtree root = 27; rotation = LEFT at 25.** The **self-contained reconstructed** initial and final trees were checked by an AVL invariant validation. Only the relevant insert path and rotation are attributed to the lecture.

### 4.6.15 Complete problem B — Build an AVL, then insert 27 and 26

**Source:** October 24 lecture transcript pp. 24–28. This is the professor's narrated scratch-built example; the final trees below are **independently validated reconstructions** because the transcript does not reproduce the full final diagram in text.

**Question:** Start with an **empty AVL tree** and insert these keys **in the given order**:

**40, 20, 60, 10, 30, 50, 70, 25, 35, 27, 26.**

After each insertion, apply AVL rebalancing. Specifically show: (1) the tree after the **first nine keys**, (2) the imbalance and rotations when **27** is inserted, (3) the imbalance and rotations when **26** is inserted, and (4) the final root, inorder traversal and BF checks.

**Given:** Empty AVL tree; unique integer keys; height(NULL)=0, height(leaf)=1, BF=height(left)−height(right).

**Stage 1 — Insert the first nine keys through 35.** Each new key follows BST left/right comparisons. No rotations are required yet.

~~~text
40
├── L: 20
│   ├── L: 10
│   └── R: 30
│       ├── L: 25
│       └── R: 35
└── R: 60
    ├── L: 50
    └── R: 70
~~~

**Check before proceeding:** BF(30)=0, BF(20)=−1, BF(60)=0, BF(40)=+1. This tree is a valid AVL.

**Stage 2 — The next key is 27. What is the ask?** Insert 27 into the Stage 1 tree, then repair the *first* imbalanced ancestor.

1. Insertion path: **40 → 20 → 30 → 25 → NULL** (25.right is empty), so insert 27 there.
2. Returning upward: BF(25)=−1, BF(30)=+1, **BF(20)=−2**.
3. Node 20 is right-heavy; its right child 30 is left-heavy, so this is **RL**.
4. Do **RIGHT_ROTATE(30)** followed by **LEFT_ROTATE(20)**; subtree root changes from 20 to **25**.
5. Parent 40 reconnects its left link to node 25. Overall root remains **40**.

**Answer after inserting 27:**

~~~text
40
├── L: 25
│   ├── L: 20
│   │   └── L: 10
│   └── R: 30
│       ├── L: 27
│       └── R: 35
└── R: 60
    ├── L: 50
    └── R: 70
~~~

**Stage 3 — The final key is 26. What is the ask?** Insert 26 into the Stage 2 tree and rebalance without losing any earlier key.

1. Insertion path: **40 → 25 → 30 → 27 → NULL** (27.left is empty), so insert 26 there.
2. Returning upward: BF(27)=+1, BF(30)=+1, BF(25)=−1, **BF(40)=+2**.
3. Node 40 is left-heavy; its left child 25 is right-heavy, so this is **LR**.
4. Do **LEFT_ROTATE(25)** and then **RIGHT_ROTATE(40)**. The new local root **30** becomes the new root of the *whole tree*.

**Final answer after inserting 26:**

~~~text
30
├── L: 25
│   ├── L: 20
│   │   └── L: 10
│   └── R: 27
│       └── L: 26
└── R: 40
    ├── L: 35
    └── R: 60
        ├── L: 50
        └── R: 70
~~~

**Verification:** Sorted inorder keys = **10,20,25,26,27,30,35,40,50,60,70**. The final root is **30**. Each node's BF is −1, 0, or +1. The independent rotation log confirms:

- Insert 27 → **RIGHT(30), LEFT(20)**.
- Insert 26 → **LEFT(25), RIGHT(40)**.

**What this exercise teaches:** Two rotations at one rebalancing site may be needed. After inserting 27 only the local subtree root changes (20→25); after inserting 26 the overall root changes (40→30). Always reconnect the subtree root returned by recursive insertion.

### 4.6.16 What this lecture says about deletion

**[Lecture: PDF pp. 95–96; transcript ending pp. 28–29.]** The instructor closes by *reviewing the procedure*, not by finishing a new step-by-step AVL deletion demonstration.

1. Find the target with BST comparisons.
2. Apply one of three deletion cases: **leaf**, **one child**, **two children**.
3. For a two-child case, use the inorder successor method taught here and remove its original node; preserve **both key and associated value** in a dictionary.
4. Return upward, updating heights/BF and rotating wherever required.
5. Unlike insertion, deletion can require repairs at **multiple ancestor sites** because subtree heights may shrink.

**Correction to a verbal simplification:** Successor replacement applies to the **two-child** deletion case, not every deletion. The independently prepared complete deletion example remains in §4.6.7.

### 4.6.17 New solved practice (Lecture 03)

**Q21. During LEFT_ROTATE(Z), where does T=Y.left go?** To **Z.right**, because all keys in T are greater than Z but smaller than Y.

**Q22. Can one AVL insertion require two rotations?** Yes, LR/RL use two primitive rotations. That does not mean it must rebalance at two different ancestor sites.

**Q23. BF(Z)=+2 and BF(Z.left)=−1. Case?** **LR:** LEFT_ROTATE(Z.left), then RIGHT_ROTATE(Z).

**Q24. BF(Z)=−2 and BF(Z.right)=0 after deletion. Case?** The **RR-style single LEFT_ROTATE(Z)**; zero belongs in the less-than-or-equal test.

**Q25. Which node first becomes unbalanced when 28 is inserted along 50→30→20→25→27?** **25**, with BF=−2; RR → LEFT_ROTATE(25). Return local root 27 to parent 20.

**Q26. What happens when 27 is inserted after 40,20,60,10,30,50,70,25,35?** At node 20, BF=−2 and right child 30 has positive BF. RL → RIGHT(30), LEFT(20). Local subtree root becomes **25**.

**Q27. After that, what happens when 26 is inserted?** At root 40, BF=+2; child 25 has BF=−1. LR → LEFT(25), RIGHT(40). New overall root is **30**.

**Q28. Why assign the result of recursive INSERT to the parent link?** Because a rotation may return a **different local root**. Ignoring the returned pointer can corrupt the tree.

**Q29. Are the ten left/right rotation MCQs automatically examples of required AVL rebalancing?** No. They test **correct pointer rotation** for an explicitly requested action, even if no imbalance demands it.

**Q30. Did the professor demonstrate a complete deletion dry run this lecture?** No. The recording ends with a recap; this master guide's earlier complete deletion example is **independently constructed**, not claimed to have been narrated then.

### 4.6.18 Source checks and remaining boundaries

- This is the **October 24, 2026** recording (1h55m4s), distinct from Sessions 01 and 02.
- The PDF pp. 79–82 contains an erroneous **duplicate key in Q4**. In class, the professor asks students to treat the duplicate as 30 and mentions a separate 45 correction. The corrected illustration in §4.6.11 must be distinguished from the original flawed slide.
- PDF p. 78 has the exact single-rotation algorithms; p. 85 the decision algorithm; p. 88 the insertion algorithm; pp. 89–94 the visual examples; pp. 95–96 the deletion recap/algorithm.
- **Rank/range and k-d trees remain deferred.** There is no verified teaching of them in the October 24 transcript.
- Any extra exercise file the professor might have distributed was **not supplied**. The ten slide tasks and reconstructed insertion dry runs above are the available source-backed practice.



## 4.7 Rank and Range Queries — ordered keys matter [Lecture 04: October 31, PDF pp. 98–105]

**Source boundary:** This section was actually covered in the October 31 recording, which opens by reviewing AVL and then introduces rank/range. We now have both the transcript **and the original Chapter 4 slides**, including algorithms and illustrations. Everything needed to solve the problems appears below; the slide is a source reference, not a prerequisite.

### 4.7.1 First, what is the question?

Suppose a dictionary has **keys** [10,20,25,30,35,40,50,60,70] in sorted order. They may be IDs, scores or dates; the associated values do not determine ordering.

**Rank question:** “What position does key **35** occupy in ascending key order?” Equivalently, “how many keys are strictly smaller than 35?”

**Range question:** “Which keys fall between **25 and 60**, inclusive?”

**Answers before algorithms:**
- Smaller keys than 35 are **10,20,25,30** — four keys. Its **zero-based rank is 4**; its **one-based position is 5**.
- The keys in inclusive range [25,60] are **25,30,35,40,50,60** — six entries, returned in sorted order.

**Important slide convention discrepancy:** PDF p. 99 defines rank as the **number smaller** (zero-based): rank(35)=4. But the pseudocode on pp. 100 and 102 adds **+1**, and p. 103 calls rank(35)=5 (one-based). The professor says either convention can be used. **Always state which convention you are using.** In this guide, **rank0(x)=number of smaller keys**; **position1(x)=rank0(x)+1** for an existing key.

### 4.7.2 Why a hash table has to scan

**Question:** “Given a normal unordered hash-table dictionary H, find the rank of an existing key 35.” There is no automatic sorted traversal: the hash function groups entries by slot, not numerical key order. Search for 35 tells us only that 35 exists, **not how many smaller keys exist elsewhere**.

**Solution:**
1. Iterate over **every active entry** in H.
2. Count keys smaller than 35, and separately check that 35 exists.
3. Return count for zero-based rank or count+1 for one-based position.

~~~text
RANK_HASH_TABLE(H, x):
    smaller = 0
    found = false
    for each active (key,value) in H:
        if key == x: found = true
        if key < x: smaller = smaller + 1
    if not found: return NOT_FOUND
    return smaller            # zero-based rank
    # Or return smaller+1 for one-based position
~~~

**Why O(n)?** Every one of n stored keys could affect the count. The ordinary hash table has no built-in ordering or subtree-size information.

**Range in a hash table — full problem:** “Given H, return every record whose key is between L=25 and R=60, inclusive.”

~~~text
RANGE_HASH_TABLE(H,L,R):
    if L > R: return []
    result = []
    for each active (key,value) in H:
        if L <= key <= R:
            append (key,value) to result
    return result
~~~

The scan is **O(n)**. **Output order is not guaranteed** because hash-table iteration generally isn't sorted by key. If the question requires sorted output, explicitly sort the matches (additional O(r log r) for r results). The algorithm from slide p. 101 returns matches, not necessarily sorted.

### 4.7.3 The BST/AVL alternative — problem data included

**Question:** In the following BST, calculate the rank of 35 and report keys in [25,60]. The same algorithms work on a valid AVL because it is also a BST. A balanced AVL additionally ensures logarithmic tree height.

**Given starting tree:**

~~~text
                 40
               /    \
             20      60
            /  \    /  \
          10   30  50  70
              /  \
             25  35
~~~

**New field needed for efficient rank:** Store **size** at each node: size(NULL)=0; size(node)=1+size(left)+size(right).

| Node | Size of subtree |
|---|---:|
| 10,25,35,50,70 | 1 each |
| 30 | 3 |
| 20 | 5 |
| 60 | 3 |
| 40 | 9 |

The root's left subtree has 5 keys, the root itself is another key, and the right subtree has 3. **Maintaining size fields during insert, delete and rotations** is necessary for fast rank queries. If you recursively count nodes from scratch at every step, the advertised O(h) rank algorithm no longer follows.

### 4.7.4 Rank(35) — full dry run, with an explicit answer

**Ask:** Find number of keys strictly smaller than 35 (**zero-based rank**) and also its one-based position.

**Algorithm:**

~~~text
COUNT_LESS(root,x):
    count = 0
    while root != NULL:
        if x <= root.key:
            root = root.left
        else:
            count = count + SIZE(root.left) + 1
            root = root.right
    return count

RANK_BST(root,x):
    if BST_SEARCH(root,x) == NOT_FOUND: return NOT_FOUND
    return COUNT_LESS(root,x)  # zero-based
    # Add 1 if one-based position is requested
~~~

**Trace on the supplied tree:**

| Current node | Compare x=35 | Action | Running count |
|---|---|---|---:|
| 40 | 35 < 40 | Go left; 40 and its right subtree aren't smaller | 0 |
| 20 | 35 > 20 | Add size(20.left)=1 plus node 20; go right | 2 |
| 30 | 35 > 30 | Add size(30.left)=1 plus node 30; go right | 4 |
| 35 | 35 = 35 | Go left, add nothing | 4 |
| NULL | Stop | Return count | **4** |

**Final answer:** **rank0(35)=4**; **position1(35)=5**. Both are correct with their declared convention. This resolves the slides' mixed use rather than pretending they are identical.

**Why O(h)?** At every node we go down *one branch* and consult a stored size in O(1). With correct maintained size metadata, **O(h)** time, i.e., **O(log n)** on AVL and worst-case **O(n)** on a skewed ordinary BST.

### 4.7.5 Range [25,60] — show what is pruned

**Ask:** On the same starting tree, return all keys **L<=key<=R**, with L=25 and R=60, in ascending order.

**Algorithm (inorder traversal with pruning):**

~~~text
RANGE_BST(node,L,R):
    if node == NULL or L > R: return
    if node.key > L:
        RANGE_BST(node.left,L,R)
    if L <= node.key <= R:
        OUTPUT node.key
    if node.key < R:
        RANGE_BST(node.right,L,R)
~~~

**Trace:**
1. Start 40: it is within range; recursively inspect promising left subtree first.
2. At 20: 20<25, so **skip node 10 and the entire left subtree**; continue right to 30.
3. At 30: left child 25 is in range → output **25**; then output **30**; then right child 35 → output **35**.
4. Return to 40 → output **40**.
5. Go right to 60. Visit its left subtree → output **50**, then output **60**. Because 60=upper bound, **skip right subtree (70)**.

**Final answer:** **[25,30,35,40,50,60]**, ascending. Exactly six keys. **Performance:** O(h+r) when reporting r keys, so **O(log n+r)** for AVL/balanced BST, worst **O(n)** for a skewed BST. Auxiliary recursion stack O(h). **Unlike rank, ordinary BST ordering is sufficient; range reporting does not require subtree sizes.**

**Common pitfalls:** Count **keys**, not their values. State inclusive/exclusive bounds. Report rank's indexing convention. Do not blindly count each left subtree if stored sizes were never maintained.

---

## 4.8 k-d Trees — searching by multiple coordinates [Lecture 04, PDF pp. 106–117]

**Source boundary:** The professor gives a **brief conceptual introduction** to k-dimensional trees, explains x/y median splitting and mentions nearest-neighbor search. The more detailed construction, variants and nearest-neighbor pseudocode below are expanded from the Chapter 4 **slides**, not all demonstrated verbally in this recording. They are included to make the repository independently useful.

### 4.8.1 What problem does a k-d tree solve?

**Question:** You have locations (x,y), such as hospitals plotted on a map. How can you organize points so you can quickly find locations in a rectangular region or a nearby point?

A 2-D point has **two coordinates**, a 3-D point has **three**; k in k-d tree means the number of **coordinate dimensions**, **not** the number of dictionary values or the number of children. A k-d tree is still **binary**: each split divides the space into two sides.

A conventional BST compares one key along one axis of ordering. A point k-d tree changes the coordinate used at successive levels: in 2D use **x at depth 0**, **y at depth 1**, **x at depth 2**, and repeat. Other implementations may choose the coordinate with the greatest spread at each node; the selected rule must be stated.

### 4.8.2 Full construction problem — the slide's seven points

**Given:** The point set **P={(2,3),(4,7),(5,4),(6,5),(7,2),(8,1),(9,6)}**.

**Ask:** Construct a **balanced 2-D point k-d tree**, choosing the median of the active axis at each recursive level and alternating x/y.

**Step 1 — x split at depth 0:** Sort by x:
(2,3),(4,7),(5,4),**(6,5)**,(7,2),(8,1),(9,6).

The median is **(6,5)**, so it becomes root. The three points with x<6 go left, the three with x>6 go right.

**Step 2 — y split at depth 1:**
- Left group {(2,3),(4,7),(5,4)} sorted by y → (2,3),**(5,4)**,(4,7); left child is **(5,4)**.
- Right group {(7,2),(8,1),(9,6)} sorted by y → (8,1),**(7,2)**,(9,6); right child is **(7,2)**.

**Step 3 — depth 2 x split:** Each remaining side contains one point, so attach them as leaves.

**Complete final tree:**

~~~text
                       (6,5)  [x]
                     /             \
               (5,4) [y]         (7,2) [y]
                /     \           /     \
            (2,3)   (4,7)      (8,1)   (9,6)
~~~

**Check:** Root x split puts points x<6 on left, x>6 on right. Node (5,4) compares **y**: y=3 left, y=7 right. Node (7,2) compares **y**: y=1 left, y=6 right. This is precisely the seven-point example in PDF pp. 113–114; the complete tree is shown here so no slide is required.

**Implementation (supplementary reconstruction, not verbatim slide code):**

~~~text
BUILD_KD(points,depth,k):
    if points empty: return NULL
    axis = depth mod k                # in 2D: x,y,x,y,...
    sort points by coordinate axis, using a consistent tie rule
    mid = floor(length(points)/2)
    node = points[mid]
    node.left = BUILD_KD(points before mid,depth+1,k)
    node.right = BUILD_KD(points after mid,depth+1,k)
    return node
~~~

This pedagogical implementation sorts at each level, approximately **O(n log² n)** for balanced median partitions with ordinary sorting; more careful median selection can improve construction. The transcript itself does **not** teach this complexity bound.

### 4.8.3 Point k-d tree versus region k-d tree

- **Point k-d tree:** Stores individual points at nodes; node coordinate supplies its splitting plane. That is the seven-point example above.
- **Region k-d tree:** Recursively partitions geometric regions; points may be stored in leaf-region buckets. The slide's illustration begins with **0<=x<=10, 0<=y<=10**, first splits at **x=5**, then splits each half at **y=5**, producing four rectangular quadrants.

The dividing boundary requires a consistent convention: e.g., points exactly on x=5 must be assigned to one side or handled as boundary cases. The course slide does not prescribe every possible tie policy.

### 4.8.4 Nearest-neighbor search — complete question and solution

**Question (independently constructed using the slide's point set):** In the seven-point tree above, which stored point is closest in **Euclidean distance** to query Q=(8.2,1.4)?

**Given:** Use ordinary Euclidean distance, and use the same x/y axes as the built tree.

**Method:**
1. At a node, compare the query coordinate in the node's splitting axis and search the **near side** first.
2. Track the closest point seen so far.
3. Before skipping the **far side**, compare the perpendicular distance from query to the node's split plane against the best known point distance. If the plane is close enough, search the far side too.
4. Return the closest point found.

**Dry run:**
- Root (6,5), x split: Q.x=8.2>6, so go **right** to (7,2).
- At (7,2), y split: Q.y=1.4<2, so go **left** to (8,1).
- At (8,1), distance to Q is sqrt((8.2−8)²+(1.4−1)²) = sqrt(0.20) ≈ **0.447**. This is the best so far.
- Back at (7,2), distance from Q to plane y=2 is **0.6**, which exceeds 0.447. Its other branch cannot produce a closer point, so **prune** (9,6).
- Back at root (6,5), distance from Q to plane x=6 is **2.2**, also larger than 0.447. **Prune** the entire left branch.
- **Answer: point (8,1), distance ≈0.447.**

~~~text
KD_NEAREST(node,Q,depth,best):
    if node == NULL: return best
    if best is NULL or DIST2(Q,node.point) < DIST2(Q,best):
        best = node.point
    axis = depth mod k
    if Q[axis] < node.point[axis]:
        near = node.left; far = node.right
    else:
        near = node.right; far = node.left
    best = KD_NEAREST(near,Q,depth+1,best)
    delta = Q[axis] - node.point[axis]
    if delta*delta <= DIST2(Q,best):
        best = KD_NEAREST(far,Q,depth+1,best)
    return best
~~~

**DIST2** is squared Euclidean distance; comparing squared distances avoids unnecessary square roots. A tie policy may be needed if several points have the same distance. The algorithm is from the method in slides pp. 115–116 with this implementation refinement clearly **supplementary**.

**Complexity warning:** Nearest-neighbor search can examine **all n points in the worst case: O(n)**. It can be much faster in balanced, favorably distributed low-dimensional data, but **O(log n) is not an unconditional average-case guarantee**. Search cost degrades with dimension and geometry.

### 4.8.5 Rank/range versus k-d: choose for the query

| Question you need to answer | Suitable structure | Why |
|---|---|---|
| Value for one exact key | Hash table | Expected fast exact lookup with suitable hashing |
| Position of key in sorted order | BST/AVL **with subtree sizes** | Count entire known-smaller subtrees |
| All keys between L and R | BST/AVL | Preserve ordering, prune irrelevant branches |
| Points inside a geometric box | k-d tree | Partition spatial coordinates |
| Closest point to a location | k-d tree | Explore nearby region, prune distant regions |

**Chapter 4 ends here in the October 31 recording.** The following lecture material starts **Chapter 5**; do not add greedy algorithms or knapsack to this chapter.

### 4.8.6 Chapter 4 final practice: complete questions and answers

**Q31. What is rank(35) in the nine-key tree shown in §4.7.3?** Four keys are smaller → **zero-based rank 4**; **one-based position 5**. Always declare convention.

**Q32. Why can an ordinary hash table not answer rank in O(1) merely by hashing the query key?** Hash index identifies an entry's bucket, not how many other keys are numerically smaller. Scan all active keys → O(n), barring extra ordering/indexing.

**Q33. What metadata lets a BST answer rank in O(h)?** Maintain **subtree size** at each node and update it on insert/delete/rotation. Without this, counting subtree nodes may take extra traversal time.

**Q34. What does RANGE_BST(root,25,60) return for §4.7.3?** **[25,30,35,40,50,60]** in order. Skip subtree rooted at 10 because its keys are too small, and skip node 70 because it exceeds 60.

**Q35. Build the 2-D k-d tree for the seven points in §4.8.2. What are the root and its children?** Root **(6,5)** (x median), left **(5,4)** (y median of left group), right **(7,2)** (y median of right group). Leaves as drawn in §4.8.2.

**Q36. Why is it safe to prune a far k-d subtree during nearest-neighbor search?** If the minimum possible distance from the query to the region's separating plane is already greater than the current best point distance, that entire subtree cannot contain a closer point. Example Q=(8.2,1.4): prune across y=2 because 0.6>0.447.


## Practice and exam-style answers

**How to use:** Answer each question *before* reading the answer. These questions are **independently authored practice**, not claims of actual previous BITS exam questions. All numerical examples are worked with explicit assumptions.

### Q1. Is a dictionary just a hash table?

**Answer:** No. Dictionary is an ADT specifying key–value operations; a hash table is one concrete way to implement them. Arrays, BSTs and AVL trees can also implement a dictionary. A good exam answer specifies that behavior is separate from storage.

### Q2. What is a collision and how is it different from a duplicate key?

**Answer:** If h(12)=2 and h(22)=2, keys 12 and 22 **collide** even though they are different. A duplicate key means attempting to store another entry with the *same key*, which the ordinary dictionary policy rejects or updates, depending on the stated interface.

### Q3. Chain keys 12,17,22,8 with m=5. What is the load factor?

**Solution:** h(k)=k mod 5 gives 2,2,2,3. Bucket 2 contains a three-node chain; bucket 3 holds key 8. n=4, m=5, α=4/5=**0.8**. Search for 22: compute bucket 2, compare keys in its chain until matching 22.

### Q4. Why can the load factor exceed 1 in chaining?

**Answer:** Buckets are references to *lists*, so one bucket can hold multiple entries. For m=10 and n=15, α=1.5 is possible. Open addressing stores at most one entry per slot, so it cannot hold 15 active records directly in 10 slots.

### Q5. Rehash the four keys from m=5 to m=11.

**Solution:** Old indices for 12,17,22,8 were 2,2,2,3. New indices are 1,6,0,8 respectively. The map has not lost its values; they have only been *redistributed*. Searching under the new modulus would be wrong without this redistribution. One resize is O(n), but geometric growth spreads total migrations across many insertions.

### Q6. Compare linear, quadratic and double hashing with an actual insertion.

**Problem:** Insert [22,33,44] into m=11 with h1(k)=k mod 11.

- **Linear** h1+i: 22→0; 33 collides, goes to 1; 44 collides at 0 and 1, goes to 2.
- **Quadratic** h1+i²: 22→0; 33→1; 44 collides at 0 and 1, goes to 4.
- **Double** h2(k)=1+(k mod 10), use h1+i×h2: 22→0; 33 step=4 →4; 44 step=5 →5.

These are **constructed practice numbers**, not the professor's unverified slide-40 result.

### Q7. Why must deleted slots be marked specially?

**Solution:** With m=10, linear probing puts 12 at slot 2, 22 at 3, 32 at 4. Delete 22. If slot 3 is EMPTY, searching 32 stops at 3 before reaching slot 4. If slot 3 is **DELETED**, search continues and finds 32. When reusing tombstones in insertion, keep searching for an existing duplicate key before committing.

### Q8. Can quadratic probing fail to find a free slot?

**Answer:** Yes. For m=8, start=0 and offset i² mod 8, visited positions for i=0..7 are 0,1,4,1,0,1,4,1. Several free table slots might exist but are **never reached**. Proper table-size/probe-parameter design is essential.

### Q9. Explain a universal hashing family.

**Answer:** We choose a function randomly **once** from a family designed to bound collision probabilities over function choice. Then all operations on the table use the chosen function consistently. Universal hashing reduces systematic collision risk; it does **not** eliminate collisions.

### Q10. Why does a Bloom filter require *several* hashes?

**Answer:** One hash tests only one bit; accidental matches are too common. Testing several different bit positions lowers the chance that an absent key finds **all** its positions already set. But excessive hashes saturate the bit array, so accuracy deteriorates again. **The ideal number depends on bits per expected key (m/n)**.

### Q11. Professor's open question: n=1,000 keys, m=10,000 bits. How many hashes?

**Solution:**
1. Identify known values: n=1,000, m=10,000; unknown k.
2. Use the approximate optimum k=(m/n)×ln2.
3. k=(10,000/1,000)×0.693≈6.93.
4. Select **7 independent/well-distributed index calculations**.
5. Approximate p=(1−exp(−kn/m))^k=(1−exp(−0.7))^7≈**0.00819 = 0.819%**.

**Critical reasoning:** It's not always 7; changing the bit capacity per item changes the optimum. With fewer bits per item, fewer hashes may be optimal.

### Q12. I have n=1,000 keys and want ≤1% false positives. How many bits and hashes?

**Solution:**
1. n=1,000; p=0.01.
2. m≈−n ln(p)/(ln2)².
3. m≈−1,000×(−4.60517)/0.48045≈9,585.06; round up to **9,586 bits**.
4. k≈(9,586/1,000)×0.693≈6.64 → **7 hashes**.
5. Raw bit storage ceil(9,586/8)=1,199 bytes, excluding overhead.
6. Formula is **approximate**; validate hash distribution and measured false-positive rate with real data.

**Why the two homework questions are connected:** The first calculates k **from m and n**. The second calculates m **from n and target p**, then uses that m to determine k.

### Q13. Does “Bloom positive” prove that a key exists?

**Answer:** No. If all relevant bits are one, different previously inserted keys may be responsible. A Bloom filter must return “possibly present,” and exact storage must resolve the uncertainty. If any required bit is zero, the key is definitely absent under conventional correct insertion-only operation.

### Q14. Why can't we delete cat by clearing its hash positions?

**Answer:** If dog and cat both set bit 5, clearing bit 5 for cat causes a query for dog to see a zero and return absent incorrectly. Ordinary Bloom deletion must not indiscriminately clear shared bits. Counting Bloom is one possible alternative **[Additional explanation]**.

### Q15. Insert 50,30,70,20,40,60,80 into a BST. Search 25. Where would 25 be inserted?

**Answer:** Root is 50, then 30 left, 20 left. Since 25>20 and 20.right is NULL, SEARCH returns NOT_FOUND; INSERT attaches 25 as **right child of 20**. It remains smaller than ancestors 30 and 50.

### Q16. Delete node 50 from the original BST (two children).

**Answer:** Find the inorder successor = minimum of right subtree. Right subtree root 70 has left child 60, so successor=60. Copy successor's **key and associated value** into node 50, then delete the original 60 node. Final inorder traversal is **20,30,40,60,70,80**.

### Q17. Why may a normal BST be O(n), even though it uses comparisons?

**Answer:** Inserting sorted keys 10,20,30,40,50,... creates a one-sided chain; there is no balanced split at each step. The search path can visit all n nodes. AVL prevents such degeneration by keeping subtree heights within one.

### Q18. Calculate BF for insert 10→20→30 and identify the rotation.

**Answer:** h(30)=1, BF(30)=0; h(20)=2, BF(20)=−1; h(10)=3, BF(10)=−2. The heavy path is right→right (**RR**), so **LEFT_ROTATE(10)** produces root 20 with 10 left, 30 right.

### Q19. Which rotations fix all four insertion patterns?

| Insertion order | Pattern | Rotations |
|---|---|---|
| 30,20,10 | LL | RIGHT(30) |
| 10,20,30 | RR | LEFT(10) |
| 30,10,20 | LR | LEFT(10), then RIGHT(30) |
| 10,30,20 | RL | RIGHT(30), then LEFT(10) |

Each ends with 20 as local root and children 10,30. Verify sorted inorder after each step.

### Q20. What must be preserved when an AVL node with two children is deleted?

**Answer:** First do the BST successor replacement **including both key and its value**. Then update heights and restore balance on the path back up. Rotations must preserve moved middle subtrees and return the new local root. A deletion can require rebalancing at multiple ancestors.

---

## Fast revision checklist

Read these aloud without opening the explanation; if you cannot explain one, return to that topic.

- [ ] I can distinguish the dictionary ADT from its implementations.
- [ ] I can trace hash indices, identify collisions and draw chains.
- [ ] I can compute α=n/m and explain chaining α>1.
- [ ] I can rehash keys and explain resize costs and amortized analysis.
- [ ] I can write/search/delete with linear, quadratic and double hashing, including tombstones.
- [ ] I understand quadratic incomplete coverage and double-hash step coprimality.
- [ ] I can distinguish universal hashing from picking a new random function per lookup.
- [ ] I can explain *why* one versus three versus seven versus twenty Bloom hashes behave differently.
- [ ] I can compute **k from m,n**, and **m from n,p**, for Bloom filters.
- [ ] I can explain false positives, no-false-negative assumptions and the deletion limitation.
- [ ] I can perform BST search, insert, delete (0/1/2 children) and inorder traversal.
- [ ] I can calculate AVL heights and balance factors at every affected ancestor.
- [ ] I can identify and draw LL, RR, LR, RL repairs and explain a double rotation.
- [ ] I can explain how AVL deletion rebalances while preserving successor **key and value**.

## Quick formula reference

| What | Formula | Conditions/meaning |
|---|---|---|
| Hash load factor | α=n/m | n entries, m buckets/slots |
| Linear probe | (h(k)+i) mod m | i=0,1,... |
| Quadratic probe | (h(k)+c1·i+c2·i²) mod m | Coverage depends on parameters |
| Double probe | (h1(k)+i·h2(k)) mod m | gcd(h2(k),m)=1 for full cycle |
| Bloom false-positive probability | p≈(1−e^(−kn/m))^k | Approximation, uniform hashing |
| Bloom optimal hash count | k≈(m/n)ln2 | m bits, n expected keys |
| Bloom required bits | m≈−n ln(p)/(ln2)² | For desired p at near-optimal k |
| BST operation cost | O(h) | h=height, potentially O(n) |
| AVL balance factor | BF=h(left)−h(right) | Must be −1,0,+1 |
| AVL height | O(log n) | With rebalancing invariant |

## Source integrity, corrections, and what comes next

**Original material supplied:** one provisional 118-page Chapter 4 slide deck (generated 23 Oct 2026), lecture transcripts dated **3 Oct 2026 (1h42m53s)**, **10 Oct 2026 (1h39m7s)**, **24 Oct 2026 (1h55m4s)** and **31 Oct 2026 (1h55m32s)**. The October 31 recording completes Chapter 4 and starts Chapter 5. The second lecture was initially described as Oct 9; **recording label** is used provisionally. The same deck spans both and later lectures.

**Important corrections and caveats:**
1. Professor flagged a double-hashing worked-example issue near **slide/PDF p. 40**. The independently calculated example here is **not** presented as a corrected copy of his slide.
2. Professor mentioned a missing 10 in an **AVL** illustration around the slide-83 discussion. Our independent AVL trees are validated by BST and height invariants; exact corrected slide is still needed for equivalence.
3. Slide p. 96's AVL delete pseudocode appears to copy a successor's **key** without its **value**. In an actual key–value dictionary, copy both.
4. Slide p. 61's sorted-array midpoint expression is ambiguous as rendered; we give the standard safe arithmetic expression.
5. The professor's **Bloom filter number-of-hashes and bit-count questions were left open in the lecture**. Our full derivation and numerical answers are added as **Additional explanation**, not represented as teacher-provided answers.
6. Rank/range queries and k-d trees appear on **PDF pp. 98–117** and were introduced on **October 31, 2026**. These are covered in §§4.7–4.8, with detailed k-d algorithms marked as slide-supported/supplementary where not fully discussed orally.
7. The October 31 recording now provides lecture evidence for rank/range and a brief k-d introduction; §§4.7–4.8 add self-contained verified slide explanations and explicitly labeled supplementary examples. This text does **not** guarantee coverage of unforeseen exam questions. The slide deck is provisional; image-only examples require comparison with the final updated deck.

**Programmatic reference:** The repository also retains a separate [Python AVL + Bloom planning script](reference_code.py) for executable exercises. Python code is a **supplementary implementation**, not professor-supplied source. Git history preserves earlier material and corrections.

**How to study in order:** Read 0, 4.1, 4.2, 4.3, 4.4, 4.5, then 4.6.1–4.6.18, **4.7 and 4.8**, then solve Q1–Q36 without answers → check your gaps → review the formula table. Chapter 4 is complete to the supplied lecture boundary. The October 31 lecture continues in the separate [Chapter 5 master guide](CHAPTER-05.md).
