# Session 01 — Chapter 4: Dictionaries and Hashing

**Status:** Draft study notes, source-mapped; not yet independently checked against recording visuals or latest slide revision.

**Class:** October 3, 2026 · **Lecture scope:** §4.1 Dictionary ADT, §4.2 Hash Tables, §4.3 Universal Hashing. **Do not study the remainder of the 118-page deck as if this lecture covered it.** The professor explicitly deferred Bloom filters to the next class.

**Notation:** `n` = stored key–value entries; `m` = hash table buckets/slots; `α=n/m` = load factor. Complexity assumptions matter.

## 1. Dictionary: ADT vs implementation

**Lecture-supported — slides pp. 4–12; transcript opening.** A dictionary associates a **key** with a **value** to support lookup by key. The professor began with searching an alphabetically arranged physical dictionary for a word, then student roll-number → student details, telephone directories, catalogues, DNS and other use cases. Common implementations keep unique keys; a single key may point to a composite value. Some dictionary-like structures permit repeated keys or multiple values, but whether duplicates are allowed depends on the interface.

**Important conceptual clarification (supplementary):** An *abstract data type* specifies operations and behavior, while a data structure is a concrete implementation. The lecture initially uses both phrasings for "dictionary"; the takeaway is that different structures can implement the dictionary ADT.

### Operations — slides pp. 7, 11; transcript early section

| Operation | Meaning | Key condition |
|---|---|---|
| `insert(k,v)` | Add new mapping | Explicitly handle existing key |
| `search(k)` | Retrieve value for key | Return value or NOT_FOUND |
| `delete(k)` | Remove mapping | Find key first |
| `update(k,v)` | Modify existing value | Handle absent key |
| `contains(k)` | Check key existence | Boolean |
| `isEmpty()` | Test zero entries | Boolean |
| `size()` | Count stored mappings | Non-negative integer |

**Lecture examples:** student joins → insert; marks queried → search; erroneous record removed → delete; rechecked marks → update; candidate ID checked before allocation → contains. The professor stressed that the actual search and update work depends on whether storage is an array/list, BST or hash table.

### Distinguish from other ADTs — slides pp. 8–10

- List/array: element accessed by position (or searched), whereas a dictionary associates a key with a value.
- Set: membership of an element, usually without an associated payload; dictionary: value belonging to a key.
- Stack: LIFO with push/pop/peek; queue: FIFO with enqueue/dequeue; dictionary: key-oriented operations.
- Dictionary **does not guarantee sorted key order** unless its implementation provides it.

### Four implementations compared — slides p. 11; transcript middle

| Implementation | Lookup | Practical cost / caveat |
|---|---|---|
| Unsorted array/list | Linear search, O(n) | Simple for small datasets; insertion depends on duplicate checks and storage rules |
| Sorted array | Binary search O(log n) | Ordered storage; insertion/deletion can require O(n) shifting |
| Binary search tree | O(h), typically O(log n) if balanced | Can degrade to O(n) on skewed tree; `h` = tree height |
| Hash table | Expected approximately O(1), **not worst-case guarantee** | Depends on hashing, collision strategy and load factor |

**Lecture applications — slide p. 12:** compiler symbol tables, database indexing, phone directories, records, caching, DNS, routing tables, frequency counts, dictionaries and associative arrays/maps.

## 2. Hashing fundamentals

**Lecture-supported — slides pp. 13–15; transcript after applications.** A hash table uses a hash function to map key `k` to an array index, `h(k)`. The hash function should be deterministic, inexpensive to compute and distribute keys well. A **collision** occurs when *distinct* keys map to the same index; it is **not** a duplicate key. With more possible keys than positions, collisions cannot be avoided for all possible inputs.

**Why we care:** The professor compared linear search (worst O(n)), binary search on sorted data (O(log n)) and hash-table lookup (expected O(1)). Do not turn "expected" into "always".

### Load factor — slide p. 16

`α = n/m` where `n` is the number of stored entries and `m` the number of buckets or slots. For separate chaining, α is also the average number of entries per bucket and **may exceed 1**. For open addressing, occupied-slot α is at most 1 and generally needs to stay below 1 to admit a new item.

## 3. Separate chaining

**Lecture-supported — slides pp. 17–19.** Each bucket stores a chain (often linked list) of entries mapping to the same index. A collision appends or inserts another element to the appropriate chain; searches/deletes inspect the bucket then the chain. The lecture emphasized the worst case when all entries land in one bucket: operations involving key search may be O(n).

**Supplementary performance qualification:** With approximately uniform hashing and manageable α, typical successful/unsuccessful searches are O(1+α). An unchecked head insertion can be constant-time, but the lecture's dictionary insertion checks for an existing key, which may make it O(n) in the worst case.

## 4. Rehashing

**Lecture-supported — slides pp. 20–23.** When the table becomes crowded, allocate a bigger table and **recompute indices** for all existing keys against the new table parameters. Rehashing is not merely copying elements to the same indices: a different `m` changes `k mod m` and may redistribute entries.

**Exam trap:** An individual rehash is O(n) over existing entries, even though resizing strategies can make ordinary insertion efficient amortized over many operations (supplementary, contingent on resize policy).

## 5. Open addressing

**Lecture-supported — slides pp. 24–45.** Instead of external bucket chains, each key is stored in a slot of the table itself. Upon collision, generate a *probe sequence* and try later candidate slots. During `search`, use the same probe sequence used for `insert`.

### A. Linear probing — slides pp. 24–30

Candidate slot: `h_i(k) = (h(k) + i) mod m`, for `i=0,1,2,...`. Easy to implement, but contiguous runs of occupied slots create **primary clustering**.

**Deletion warning from lecture:** A deleted entry in the middle of a probe chain cannot usually be turned straight into a never-used EMPTY marker: this could cause later searches to stop prematurely. Use a **DELETED / tombstone** marker (or a valid deletion-and-reorganization algorithm) so lookups continue past it.

### B. Quadratic probing — slides pp. 31–38

General form: `h_i(k) = (h(k) + c1*i + c2*i^2) mod m` (exact constants depend on the provided method). Probe offsets spread out more than linear probing; they do not necessarily visit every slot for every choice of `m`, `c1` and `c2`. **Secondary clustering** may remain for keys with the same initial hash.

### C. Double hashing — slides pp. 39–45

General form: `h_i(k) = (h1(k) + i*h2(k)) mod m`. Use a nonzero step `h2(k)` chosen so the probe can cycle through the necessary table positions (for example, coprime with `m`). Different keys can have different steps, helping mitigate clustering.

**UNVERIFIED:** The professor says near the end that there is a problem with a slide example and refers to "slide number 40"; do not memorize numerical outcomes of this worked example until comparing with corrected slides/video. The form of the method above is standard supplementary explanation; numerical examples in this package are independently constructed.

### Collision-resolution comparison

| Strategy | Where elements live | Clustering / limitation | Deletion |
|---|---|---|---|
| Separate chaining | Multiple entries per bucket | Chains may grow | Remove chain node |
| Linear probing | Table slots | Primary clustering | Tombstone or careful compaction |
| Quadratic probing | Table slots | Secondary clustering; incomplete probe coverage possible | Tombstone |
| Double hashing | Table slots | Better variation of probe steps; proper step critical | Tombstone |

## 6. Universal hashing (§4.3)

**Lecture-supported — slides pp. 46–47; transcript final topic.** Rather than always fixing one hash function, choose a function from a *family* of candidate hash functions (often randomly). The instructor presented this as a way to reduce the chance of consistently bad collisions.

**Supplementary precision:** The useful guarantee comes from properties of the **family**, not merely choosing any random function. A commonly stated family property is that for distinct keys `x≠y`, when a function is selected at random, `Pr[h(x)=h(y)] ≤ 1/m`. Random choice does **not** eliminate collisions.

## 7. Not part of Session 01

The slide deck continues from **p. 48** with Bloom filters and later BST, AVL, rank/range, k-d trees etc. The transcript explicitly says, "we will continue ... from the Bloom filter ... in the next lecture." These topics are **deferred**, not marked as covered here.

## 8. Lecture-specific caution and follow-up

- Slides labeled "To be uploaded," exported **Oct 23**, whereas lecture occurred **Oct 3**: version mismatch possible.
- The professor explicitly mentions slide typos, and flags a double-hashing example for correction.
- The transcript has ASR transcription errors. Source-check ambiguous names and mathematical statements before exam memorization.
- No per-topic video timecodes preserved, so references are to slide pages / identifiable transcript passages only.
- Before calling this module VERIFIED: inspect slide figures pp. 7, 11, 15, 18, 22–45; confirm any arithmetic and the corrected double-hash example; compare updated slides if provided.
