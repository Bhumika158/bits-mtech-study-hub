# Session 01 — Exam questions with fully explained solutions

**All questions are independently written study problems, not claimed BITS examination questions.** Refer to [textbook](textbook.md), [implementation](implementation-algorithms.md), [source register](sources.md). PDF references below are page numbers from the provisional Chapter 4 deck.

## Q1. Explain a dictionary ADT and the implementation alternatives

**Question:** A system stores employee ID→employee details. State four operations, and compare an unsorted array, sorted array, BST, and hash table for retrieving a known employee ID.

**Answer:** The key is employee ID; value is an employee record. SEARCH(id) returns its associated value; INSERT(id,record) adds one unique key; UPDATE(id,record) modifies the value; DELETE(id) removes the mapping. A dictionary is the *behavioral contract*; it can be implemented using different data structures.

- Unsorted array: key lookup O(n) worst case by linear scan.
- Sorted array: binary search O(log n), but inserts/deletes with shifts O(n).
- BST: O(h), where h is height; O(log n) balanced and O(n) skewed.
- Hash table: expected O(1) exact-key lookup under good hashing and controlled load; worst case O(n).

**Reasoning:** A structure that must preserve sorted keys performs more structural work on insertion; a hash table trades away sorted order for fast expected exact-key lookup. **Slides:** pp. 5–12.

## Q2. Compute hashing collisions and separate chains

**Question:** For m=5, h(k)=k mod 5, insert keys [12,17,22,8] using separate chaining. Show final buckets and load factor, then search 22.

**Solution step by step:**
1. 12 mod 5=2, so bucket 2 receives 12.
2. 17 mod 5=2, same bucket; append to chain after 12.
3. 22 mod 5=2, append after 17.
4. 8 mod 5=3, occupy bucket 3.
5. Table has buckets 0:empty, 1:empty, 2:12→17→22, 3:8, 4:empty.
6. n=4, m=5, α=n/m=4/5=0.8.
7. SEARCH(22) computes bucket 2; compare key 12 (no), 17 (no), 22 (yes), return the value for 22.

**Why bucket chain?** Two distinct keys share an index; they must remain distinguishable by full key comparison. **Slides:** pp. 15–19.

## Q3. Why can α exceed 1 in chaining but not open addressing?

**Answer:** Chaining lets each bucket store an unbounded sequence of nodes, so n can exceed m. Open addressing stores at most one active entry per table slot, so n≤m. Under either strategy, higher occupancy may raise search work, but the exact behavior depends on the hash function and collision resolution.

**Exam distinction:** α=1 **does not imply every chain has exactly one key**; some buckets can be empty and others crowded. **Slide:** p. 19.

## Q4. Rehash the example and explain the cost

**Question:** The chaining table in Q2 expands from m=5 to m'=11. Compute new indices. Why not copy the old buckets as-is?

**Solution:** h'(12)=12 mod 11=1, h'(17)=6, h'(22)=0, h'(8)=8. Final buckets 0:22,1:12,6:17,8:8. α'=4/11≈0.364.

If 17 stays in old bucket 2, SEARCH(17) calculates new h'(17)=6 and misses it. Therefore every key must be redistributed using the *new* hash parameters.

**Cost:** One resize moves O(n) entries. Geometric capacity doubling means total entries moved across n insertions is O(n), so expected amortized insertion can be O(1) with bounded load and suitable hashing. **Slides:** pp. 20–22. **Complexity explanation:** supplementary.

## Q5. Linear-probing insertion, searching and tombstones

**Question:** m=10, h(k)=k mod 10; insert keys 12,22,32; delete 22; search 32. Explain why deletion needs a marker.

**Solution:**
1. INSERT(12): try 2; empty → slot 2=12.
2. INSERT(22): try 2 occupied, try 3 empty → slot 3=22.
3. INSERT(32): try 2 and 3 occupied, try 4 empty → slot 4=32.
4. DELETE(22): mark slot 3 **DELETED**, not never-used EMPTY.
5. SEARCH(32): slot 2=12 (not match) → 3=DELETED (continue) → 4=32 (found).
6. If slot 3 were EMPTY, search would stop there and incorrectly say NOT_FOUND.

**Slide:** p. 24 is the same numeric insertion example; pp. 27–29 show deletion behavior.

## Q6. Compare all three open-addressing probe sequences

**Question:** Let m=11, h1(k)=k mod 11, initially empty. Insert [22,33,44] for each scheme.

**(a) Linear probing:** Slots: 22→0; 33→1; 44→2. Reason: all hash initially to 0 and each tries successive positions.

**(b) Quadratic probing:** Use h(k,i)=(k+i²) mod 11. Slots 22→0; 33→1 (i=1); 44→4 (i=2; slot 1 occupied). The offsets are 0,1,4,...

**(c) Double hashing:** h1(k)=k mod 11; h2(k)=1+(k mod 10). For 22: h2=3 → slot 0. For 33: h2=4 → slot 4 after collision at 0. For 44: h2=5 → slot 5 after collision at 0. All steps are nonzero and coprime to 11.

**What varies?** Chaining stays in bucket 0 as linked nodes; open addressing distributes into different slots according to the probe rule.

**Important:** These are constructed and arithmetically checked solutions, **not** claimed to match the professor's flawed/unconfirmed slide-40 diagram.

## Q7. Demonstrate why quadratic probing may fail despite an empty slot

**Question:** Let m=8 and h(k,i)=(0+i²) mod 8. What distinct indices are visited?

**Solution:** For i=0..7, i² mod 8 yields 0,1,4,1,0,1,4,1. Only indices {0,1,4} are visited. If those slots are occupied but 2,3,5,6,7 are empty, an insertion using this probe sequence cannot find those empty slots.

**Conclusion:** Quadratic probing needs carefully selected table size/constants and a suitable resize policy. Do not assume that O(m) probes always find free space. **[SUPPLEMENT]** Demonstration generalizing slide pp. 31–38.

## Q8. Explain firstDeleted (tombstone reuse) without creating duplicate keys

**Question:** A key probes positions 2→4→8→5. Slot 2 has a different key; slot 4 is DELETED; slot 8 contains the **same** key you are inserting; slot 5 is EMPTY. Should INSERT put a new copy at 4?

**Answer:** No. Save index 4 as firstDeleted, **continue** probing, find that the key already exists at index 8 and reject/update per API policy. Inserting at 4 prematurely would create two entries for the same key, breaking the unique-key dictionary invariant. **Slide:** p. 34.

## Q9. Compare collision handling methods by performance and correctness

**Answer structure:** State representation, probe/chain walk, stop condition, deletions, complexity, drawbacks.

| Technique | Representation | Expected search | Worst search | Deletion |
|---|---|---|---|---|
| Chaining | array + bucket lists | O(1+α) with uniform hashing | O(n) | unlink matching node |
| Linear | array slots + adjacent probes | O(1) at bounded load under favorable hashing | O(n) | tombstone or correct compaction |
| Quadratic | array + quadratic offsets | Conditional O(1), depends on hash/load/coverage | O(n) | tombstone |
| Double | array + two hash functions | Conditional O(1), depends on hash/load/step | O(n) | tombstone |

**No method eliminates all collisions.** Separate chaining trades pointer overhead for flexible bucket length; open addressing can be cache-friendly but requires careful probing and deletion.

## Q10. Universal hashing: what gets randomized?

**Answer:** Randomly choose a function from a family designed to bound collision probability between two distinct keys. For a universal family, Pr[h(x)=h(y)]≤1/m for x≠y (probability over function choice). Once chosen, **use the same function consistently** for table operations. It reduces the risk of pathological fixed-key collision patterns, not the mathematical possibility of collisions.

**Trap:** Choosing a new unrelated random function for each SEARCH would make entries unrecoverable. **Slides:** pp. 46–47 (concept graphic); exact probability statement is a supplementary formalization.

## Q11. A design/engineering question

**Question:** You will store 2,000,000 keys. At maximum α=0.75, should you allocate 2,000,000 buckets or more?

**Calculation:** m≥ceil(2,000,000/0.75)=2,666,667. Allocating 2,000,000 gives α=1 at full size, too high for the chosen threshold. Production implementations may round to a supported power-of-two capacity and account for other overhead.

**Follow-up:** Why presize a known future workload? Avoid resizing during peak traffic; trade-off is memory reserved sooner.

## Q12. Checklist for writing any insertion/search algorithm

1. Define interface policy for duplicate keys.
2. State hash table size and exact hash/probe formula.
3. Show index calculation for each key.
4. Compare full keys on occupied candidates.
5. Explain collision handling (chain or probe).
6. Use NOT_FOUND / insertion failure explicitly.
7. For deletion, preserve search invariant (tombstones or chain links).
8. Show expected/worst-case claims **with assumptions**.
9. If resizing, recompute every key's new index.
10. Recompute load factor after changes.

**Additional practice:** Change m, key insertion order, and step sizes; test whether your answer still holds. Record weak areas in the chapter tracker.