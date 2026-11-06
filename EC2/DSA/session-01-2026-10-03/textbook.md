# Session 01 — Comprehensive textbook: Dictionary ADT and Hashing

**Read order:** [foundations](../FOUNDATIONS.md) → this chapter → [algorithm handbook](implementation-algorithms.md) → [exam worked solutions](exam-solutions.md) → [practice questions](practice-questions.md).

**Scope:** Oct 3, 2026 lecture (recording metadata); the shared Chapter 4 PDF, **pages 4–47**, covers Dictionary ADT, hash tables, collision handling, rehashing, open addressing and universal hashing. **[LECTURE]** The instructor said the class would cover 4.1–4.3. Bloom filters onward are **not** part of this session. The slide PDF was exported Oct 23 and is provisional.

## Learning outcomes

By the end, explain **what** a dictionary promises, **how** different data structures implement it, **why** hash collisions are unavoidable, and **how** to implement and analyze insert/search/delete/update for separate chaining and open addressing. You should be able to calculate load factors, draw probe sequences, debug tombstones, resize tables and distinguish universal hashing from ordinary fixed hashing.

## 1. Dictionary ADT: design the behavior before the data structure
**[LECTURE] Slides 4–12; transcript opening.**

### 1.1 From a physical dictionary to a key-value map

The professor starts with searching a printed English dictionary for the word "chapter." The **word** is the key; its **meaning(s)** are its value. Your search has a key, and the system determines where the associated information is stored. Similar examples in class: student roll number→student data; name→phone numbers; product ID→catalogue details; domain name→IP data. The essential property is *association by key*, not the particular way data is ordered.

Consider:
| Key | Value |
|---|---|
| 101 | {name: Rahul, marks: 78} |
| 102 | {name: Priya, marks: 91} |
| 103 | {name: Amit, marks: 86} |

The value can itself be a structured object. In a single-valued map, keys must be unique; two different roll numbers may point to the same name, but a duplicate roll number needs an explicit policy. The professor mentions structures that allow repeated keys and thus multiple values per key; **[SUPPLEMENT]** this is usually modeled as a *multimap*, distinct from an ordinary unique-key map.

### 1.2 Operations and contracts

| Operation | Input and intended result | Duplicate / missing-key issue |
|---|---|---|
| INSERT(k,v) | Add a new mapping | Fail if k exists **under this course's insert contract** |
| SEARCH(k) | Return v for existing k | NOT_FOUND otherwise |
| UPDATE(k,newV) | Modify value for an existing key | Fail if k absent |
| DELETE(k) | Remove mapping | NOT_FOUND if absent |
| CONTAINS(k) | Boolean key-membership check | Returns true/false |
| ISEMPTY() | Boolean test of zero entries | Equivalent to size=0 |
| SIZE() | Number of key–value entries | Must not count duplicate insertion as new |

**[LECTURE]** The professor connects these to student enrollment, marks lookup, corrections, deletion and checking whether an ID is already assigned. **[SUPPLEMENT]** Some actual language APIs implement insert as an upsert (replace if present); exam pseudocode must explicitly state the intended contract.

### 1.3 Why dictionary ≠ list / set / stack / queue

- List or array: addresses elements primarily by *position*. A value search can be slow without an additional index.
- Set: answers "is element x present?" Usually holds keys but no user-facing value field.
- Stack: last-in-first-out access; queue: first-in-first-out access. Neither is organized around arbitrary key lookup.
- Dictionary: answers "what value belongs to this key?" It need not be ordered by key.

### 1.4 Four ways to implement the same behavior

| Implementation | Search (general) | Insert | Ordered iteration? | Critical caveat |
|---|---|---|---|---|
| Unsorted array | O(n) | O(n) if checking duplicate keys, O(1) append if uniqueness guaranteed and capacity available | No | Scan to locate key |
| Sorted array | O(log n) | O(n) due to shifts | Yes | Good read-heavy ordered data |
| Plain BST | O(h), worst O(n) | O(h), worst O(n) | Yes, inorder | Sorted insertion can produce chain |
| Hash table | Expected O(1) under assumptions | Expected O(1), amortized with resizing | Not normally sorted | Collision policy and capacity matter |

**Important comparison:** A BST and a hash table may both implement a dictionary, but they optimize different queries: hash tables generally excel at exact-key access, whereas ordered trees can support traversal and range queries.

**[LECTURE]** Slide p. 11 compares representations. The professor emphasizes that no implementation is universally best; the scenario determines the design.

## 2. Hash table mechanics
**[LECTURE] Slides 13–16.**

A hash table stores key–value pairs using a computed *index*. For integer keys, a simple example is h(k)=k mod m. It is deliberately simplistic; a production system usually uses more robust mixing of keys.

With table length m=10:
- h(12)=2
- h(22)=2
- h(32)=2

All three are **different keys with the same index** → collision. The table must resolve the collision *and* preserve the ability to search every stored key. It must compare full keys when locating an entry, not assume that having the same hash means they are equal.

A useful hashing function is:
1. **Deterministic** for the same key and table configuration.
2. **Fast** enough that hashing is cheaper than scanning.
3. **Well-distributed** over expected keys.

### 2.1 Pigeonhole argument

If a function maps a vast key universe into m fixed locations, at least two possible keys must share an index when the number of keys exceeds m. Therefore *collision resolution* is fundamental, not optional.

### 2.2 Load factor and its meaning

For n stored entries and m buckets/slots, **α=n/m**.

- m=10, n=5 → α=0.5.
- m=10, n=12 → α=1.2; possible with **separate chaining**, because a bucket may have multiple entries.
- For ordinary **open addressing**, at most m entries fit directly in m slots. An insertion cannot succeed if no reachable slot is available; most implementations resize well before the table is full.

A high α raises expected chains/probes and often motivates resizing. **[SUPPLEMENT]** Load-factor thresholds are design policy, not a universal mathematical constant (0.75 is a common implementation choice, not a mandatory DSA rule).

## 3. Separate chaining
**[LECTURE] Slides 17–19.**

Each slot of the table points to a linked list (or another per-bucket container). Keys with the same index remain together, but **each entry preserves its original key and value**.

Example with m=5 and h(k)=k mod 5, insert 12,17,22,8:

| Bucket | Contents |
|---|---|
| 0 | Empty |
| 1 | Empty |
| 2 | (12,...) → (17,...) → (22,...) |
| 3 | (8,...) |
| 4 | Empty |

- Search for 17: compute h(17)=2, inspect 12 then 17, return the associated value.
- Search for 27 (not inserted): same bucket, scan its chain and conclude NOT_FOUND.
- Delete 17: relink 12→22; don't disturb other buckets.
- Update 22: locate by key and replace its **value** only.

**[SUPPLEMENT]** Different implementations insert new nodes at head or tail; the order in a bucket can change without affecting dictionary semantics. Inserting at a head without duplicate checking could be O(1), but under the course's unique-key INSERT contract you must search for an existing key first, possibly O(chain length).

### 3.1 Complexity and expected chain length

If every key hashes into one bucket, search, delete or key-checking insert is **O(n)**. If keys are distributed approximately uniformly, average bucket length is **α**, yielding expected search **O(1+α)**. For bounded α, this is expected O(1). These expectations do not apply to deliberately adversarial, badly designed hash functions.

### 3.2 What if a chain keeps growing?

Rehashing can grow the table to reduce average chain length, but a very poor hash function can still produce many collisions. Resizing is not a substitute for good distribution.

## 4. Resizing and rehashing
**[LECTURE] Slides 20–22.**

"Rehash" is sometimes loosely used for several actions. In this chapter it means **create a larger table and redistribute all existing entries using the new table size/hash mapping**.

Slide p. 21 uses four keys: 12,17,22,8. Old m=5, old locations 2,2,2,3. New m=11:

| Key | k mod 5 | k mod 11 |
|---|---:|---:|
| 12 | 2 | 1 |
| 17 | 2 | 6 |
| 22 | 2 | 0 |
| 8 | 3 | 8 |

Old α=4/5=0.8; new α=4/11≈0.364. You must recompute positions; simply copying the old bucket array leaves entries in the wrong locations.

### 4.1 Why pay O(n) to rebuild?

A single rebuild moves O(n) entries. But if capacity doubles geometrically, after n insertions total moved entries are bounded by a geometric sum 1+2+4+... < O(n). That yields **amortized O(1) resizing overhead per insertion**. To claim total expected amortized O(1) inserts, also assume suitable hashing and maintained load factor.

**Engineering decision:** Pre-sizing when the expected final count is known can avoid future resizing. To store 2,000,000 items at load factor ≤0.75, the table needs at least ceiling(2,000,000 / 0.75)=2,666,667 buckets, subject to the actual implementation's capacity rules. Resizing during peak traffic can produce latency spikes; controlled or incremental migration may be preferable in latency-sensitive software.

## 5. Open addressing: store entries in the table itself
**[LECTURE] Slides 23–44.**

Instead of chains, each entry occupies one of the table slots. When the first slot is occupied by a different key, probe an alternate slot. **Insertion, search and deletion must agree on the probe sequence.**

Important slot states:
- **EMPTY:** Never used. During lookup, this normally terminates a probe sequence for a key not found.
- **OCCUPIED(k,v):** Contains an active entry. Match the full key, not the index alone.
- **DELETED / tombstone:** Previously occupied, now logically removed. Search must **continue** past it because another key may have been displaced farther along the same sequence.

### 5.1 Linear probing
**[LECTURE] Slides 24–30.**

Formula **h(k,i)=(h(k)+i) mod m**, i=0,1,2,...

Slide p. 24 example m=10:
- Insert 12 → slot 2.
- Insert 22 → slot 2 occupied → slot 3.
- Insert 32 → slots 2 and 3 occupied → slot 4.

Search 32: test slots 2 (12), 3 (22), 4 (32). If slot 3 is deleted and wrongly marked EMPTY, search stops at 3 and falsely concludes 32 is missing. It must be marked DELETED (or the table must be rearranged through a correct removal algorithm).

**Primary clustering:** Adjacent occupied positions produce long runs; new keys hashing anywhere in a run may extend it.

### 5.2 Quadratic probing
**[LECTURE] Slides 31–38.**

Typical formula **h(k,i)=(h(k)+c₁i+c₂i²) mod m**, constants chosen by the implementation. With c₁=0 and c₂=1, trial offsets are 0,1,4,9,16,...

This spreads out probes relative to linear probing, but **does not ensure all slots are visited** for arbitrary m and coefficients. Keys with the same initial hash can still share the same probe sequence (**secondary clustering**).

**Slide p. 34 special detail:** In a table with tombstones, **remember the first deleted slot** but continue probing until a never-used EMPTY or completion to ensure the same key does not already appear later in the sequence. Only then reuse the remembered tombstone. This is important for maintaining unique keys.

### 5.3 Double hashing
**[LECTURE] Slides 39–44.**

Formula **h(k,i)=(h₁(k)+i·h₂(k)) mod m**. The second function supplies a step size, meaning colliding keys may move along different paths.

For a table length m, choosing **gcd(h₂(k),m)=1** ensures repeated stepping visits every slot before returning to the start. For prime m, any nonzero step modulo m is coprime to m.

**[NEEDS CHECK]** The professor indicated a numerical issue near the slide-40 example. Do not treat that diagram's individual insertion placements as verified. Our independently constructed examples and validated code serve as safe algorithm practice until the slide is corrected.

### 5.4 Why three probing methods?

| Strategy | Candidate slots | Advantage | Trade-off |
|---|---|---|---|
| Linear | start, start+1, start+2,... | Simple, often cache-friendly | Primary clustering |
| Quadratic | start+quadratic offsets | Less primary clustering | Repeated slots / incomplete coverage possible |
| Double hashing | start+i·step(key) | Different keys can use different paths | Extra hash; step must be valid |

### 5.5 Safe generic open-addressed operations

Use the pseudocode in [implementation handbook](implementation-algorithms.md), where **search**, **insert**, **update**, **delete**, tombstones and duplicate prevention are shown in full. Crucial principle: insertion cannot immediately reuse a DELETED slot if the key may already exist farther along the probing path.

## 6. Universal hashing
**[LECTURE] Slides 46–47.**

Instead of committing to one fixed hash function that might behave poorly on some key sets, randomly select a function from a **well-designed family**. A universal family has the property that for distinct keys x≠y, the probability *over random selection of the function* of a collision is at most **1/m**.

**[SUPPLEMENT] Formal textbook example:** For a suitable prime p larger than the keys considered and integers a∈{1,...,p-1}, b∈{0,...,p-1}, choose a,b at random and use hₐ,ᵦ(k)=((a·k+b) mod p) mod m. This is a common universal-hashing construction; the mathematical assumptions and key range must be respected.

Universal hashing **does not** mean every inserted key gets a freshly chosen random function. The table selects a function, then uses that same function consistently for its operations until it rebuilds/changes its hashing policy. It also cannot guarantee that no collisions ever occur.

## 7. Common exam errors

1. Calling hashing collision-free or claiming worst-case O(1) without assumptions.
2. Equating a dictionary ADT with a hash table only.
3. Confusing a collision (different keys) with a duplicate key.
4. Thinking separate chaining cannot exceed load factor 1.
5. Thinking rehash means merely copying the old array unchanged.
6. Calling rehashing a fourth open-addressing probe method.
7. Marking DELETED as EMPTY and breaking searches.
8. Reusing tombstones before checking for duplicate keys farther in the probe path.
9. Assuming quadratic probes always visit every slot.
10. Treating universal hashing as a guarantee of no collisions.

## 8. From lecture to implementations in real systems [SUPPLEMENT]

- **Java-like hash maps:** Hashed key→value lookup, dynamically resized buckets, often a chain/tree hybrid inside buckets depending on implementation.
- **Python-like dictionaries:** Hash-based mapping, probing and table growth, with implementation-specific rules.
- **Caches and API gateway metadata indexes:** Consumer ID→configuration record is a dictionary use case; actual platform internals may differ. For highly latency-sensitive software, consider resize timing and memory requirements.
- **Database indexes and ordered/range lookups:** An ordered tree can be more suitable than a hash lookup for key ranges. A specific database's actual index structure should not be assumed without documentation.

## 9. Session 01 mastery checklist

- [ ] I can state dictionary operations and unique-key rules.
- [ ] I can compare unsorted array, sorted array, BST and hash table.
- [ ] I can build a chain and correctly calculate n/m.
- [ ] I can trace all three probe strategies by hand.
- [ ] I can safely search/delete after tombstones.
- [ ] I can derive new positions after resizing.
- [ ] I can explain worst-case, expected and amortized complexity.
- [ ] I can distinguish universal hashing from "random indexing."

**Source confidence:** Main topical outline and instructor emphasis grounded in transcript + shared PDF. Supplemental examples/formulas are explicitly marked. Provisional image-only panels and slide-40 correction remain [NEEDS CHECK]. See [source register](sources.md) and [audit](coverage-audit.md).