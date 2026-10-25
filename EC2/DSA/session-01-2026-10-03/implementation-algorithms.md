# Session 01 — Implementation algorithm quick reference

> **Status: Draft/reference.** Based on **Chapter 4 provisional PDF**, slides/pages listed below. The original algorithm panels on several pages are image-only; pseudocode here is a **concise reconstruction**, not a verbatim transcription. Do not represent these as exact professor quotations. The instructor mentioned a correction near the double-hashing example on slide 40. Use this alongside [master notes](master-notes.md) and [worked examples](algorithm-walkthroughs.md).

## 1. Dictionary ADT operations — slides 7, 11, 18

Key-value dictionary operations appearing in slides: `INSERT(k,v)`, `SEARCH(k)`, `DELETE(k)`, `UPDATE(k,v)`, `CONTAINS(k)`, `ISEMPTY()`, `SIZE()`. Algorithms depend on backing structure.

**Typical map contract for this reference:** INSERT rejects an existing key; UPDATE only changes an existing key; SEARCH reports NOT_FOUND otherwise. Some programming-language maps use a different INSERT/UPSERT contract — follow the stated question.

```text
SEARCH(D,k):
    find entry having key k by the implementation's search
    if present return its value; otherwise NOT_FOUND

INSERT(D,k,v):
    if SEARCH(D,k) found: return ALREADY_EXISTS
    store a new (k,v) using the implementation's insertion rule

DELETE(D,k):
    locate k; if absent return NOT_FOUND
    remove (k,v) while maintaining the representation invariant

UPDATE(D,k,v):
    locate k; if absent return NOT_FOUND
    replace only the value belonging to k
```

**Source distinction:** These are implementation-independent summaries of the slide operation diagrams (p. 7). They are not one universal executable algorithm.

## 2. Separate chaining — slides 17–18

Each `table[index]` is a linked chain. **Do not confuse a collision with a duplicate key.**

```text
CHAIN_SEARCH(table,k):
    index = h(k)
    current = table[index]
    while current != NULL:
        if current.key == k: return current.value
        current = current.next
    return NOT_FOUND

CHAIN_INSERT(table,k,v):
    index = h(k)
    walk table[index] and reject if k already exists
    add a new node (k,v) at the head of the bucket
    n = n + 1

CHAIN_DELETE(table,k):
    index = h(k)
    walk chain with previous/current pointers
    if found: unlink node; n = n - 1; return SUCCESS
    return NOT_FOUND

CHAIN_UPDATE(table,k,v):
    find node for k inside bucket h(k)
    if found: node.value = v; return SUCCESS
    return NOT_FOUND
```

Worst-case key search and key-checking insertion O(n) if keys collide in one bucket. The slide's operation comparison assumes checking for an existing key. Expected lookup can be about O(1+α) with good distribution (**supplementary complexity qualification**).

## 3. Rehashing — slide 22 (slide algorithm), slide 21 (numerical example)

**The slide explicitly supplies `REHASH(table)` for chained buckets.** Faithful logical outline:

```text
REHASH(table):
    oldTable = table
    oldSize = m
    m = NewTableSize(m)
    create new table[0 .. m-1], initialize all buckets to NULL
    for i = 0 to oldSize-1:
        current = oldTable[i]
        while current != NULL:
            nextNode = current.next
            index = h(current.key)  // uses NEW table parameters
            current.next = table[index]
            table[index] = current
            current = nextNode
    delete oldTable
```

**Slide 21 check:** `m=5, h(k)=k mod 5`, entries 12,17,22,8 → old buckets 2,2,2,3, respectively; resized `m=11` → new buckets 1,6,0,8. Load factor changes 4/5=0.8 to 4/11≈0.364. Reinsert **all entries**; do not copy bucket indices.

## 4. Open addressing: the shared implementation pattern — slides 24–43

All entries are stored in the table; a probe function `probe(k,i)` chooses a candidate. Slot states: **EMPTY** (never used), **OCCUPIED(k,v)**, and **DELETED** (tombstone). These generic versions capture the essential logic visible in the algorithm panels.

```text
PROBE_SEARCH(table,k):
    for i = 0 .. m-1:
        j = probe(k,i)
        if table[j] == EMPTY: return NOT_FOUND
        if table[j] == OCCUPIED and table[j].key == k:
            return table[j].value
        // DELETED or different key: keep probing
    return NOT_FOUND

PROBE_INSERT(table,k,v):
    firstDeleted = NONE
    for i = 0 .. m-1:
        j = probe(k,i)
        if table[j] == OCCUPIED and table[j].key == k:
            return ALREADY_EXISTS
        if table[j] == DELETED and firstDeleted == NONE:
            firstDeleted = j
        if table[j] == EMPTY:
            target = (firstDeleted if saved, else j)
            table[target] = OCCUPIED(k,v)
            return SUCCESS
    if firstDeleted != NONE:
        table[firstDeleted] = OCCUPIED(k,v)
        return SUCCESS
    return TABLE_FULL_OR_PROBE_EXHAUSTED

PROBE_DELETE(table,k):
    for i = 0 .. m-1:
        j = probe(k,i)
        if table[j] == EMPTY: return NOT_FOUND
        if table[j] == OCCUPIED and table[j].key == k:
            table[j] = DELETED
            return SUCCESS
    return NOT_FOUND

PROBE_UPDATE(table,k,newValue):
    follow same probe sequence as search
    if found: replace entry.value; return SUCCESS
    return NOT_FOUND
```

**Caution:** The loop `i=0..m-1` is a maximum probing budget; particular quadratic parameters might repeat slots before covering the entire table. In that case `PROBE_EXHAUSTED` does not necessarily mean no empty slot exists anywhere.

### Linear probing — slides 24–29

`probe(k,i) = (h(k)+i) mod m`. Linear INSERT/SEARCH/DELETE/UPDATE are shown in image-based panels **pp. 25, 26, 27, 29**.

- Insertion checks successive slots; deletion must use DELETED where required to preserve the probe chain.
- Search stops at EMPTY but skips tombstones.
- **Pitfall:** deleting a middle position as EMPTY may hide a later collided key.
- **Drawback:** primary clustering.

### Quadratic probing — slides 31–37

`probe(k,i) = (h(k)+c1*i+c2*i²) mod m` (or `h(k)+i²` when specified). Algorithm panels **pp. 33, 35, 36, 37** show insertion, search, delete and update.

- Keep `firstDeleted` when inserting to allow reuse, **but do not stop immediately at the tombstone**, since the duplicate key might be found farther along the probe sequence; specifically explained on **p. 34**.
- Search, delete and update use exactly the insertion probe sequence.
- Coverage depends on `m,c1,c2`; secondary clustering is possible.

### Double hashing — slides 39–43

`probe(k,i)=(h1(k)+i*h2(k)) mod m`. Algorithm panels **pp. 40–43** show insert, search, delete and update.

- First hash decides start; second hash decides jump.
- Ensure `h2(k) != 0`; typically choose it relatively prime to table size to make a complete cycle.
- Same tombstone principles apply.
- **NEEDS SOURCE CORRECTION:** The lecture transcript flags an example on slide 40 for correction. **Formula/pattern above is generic; do not trust the original slide's numerical worked result until corrected.**

## 5. Exam-style implementation checklist

For each algorithm question, write **(a)** data representation (chain vs open-addressed slots), **(b)** exact hash/probe formula, **(c)** collision and duplicate-key behavior, **(d)** stop condition, **(e)** treatment of DELETED, **(f)** rehash trigger if applicable, **(g)** best/expected/worst performance *with assumptions*.

**Revision priority:** Learn the 4 operations for chaining, REHASH, and the reusable probing operations once. Then memorize the **different probe formula**, limitations and special cases for linear, quadratic and double hashing — rather than treating them as 12 unrelated algorithms.

## Coverage note

The **image-based pseudocode** was consulted for logic, but this document is a reconstructed study aid. Comparing exact pseudocode line-by-line with the professor's final updated deck remains an open verification task. **Bloom filters and later material are deliberately not included; they belong to later sessions.**
