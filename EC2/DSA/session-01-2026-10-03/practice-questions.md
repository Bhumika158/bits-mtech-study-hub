# Session 01 — Practice and self-test

**AI-authored practice, not BITS past-paper questions.** Solve without the answer key first.

## Concept checks

1. Why is a dictionary an ADT rather than a single fixed data structure?
2. List insert, search, delete, update, contains, isEmpty, size and give use cases.
3. How is a collision different from a duplicate key?
4. Why is hash-table lookup expected O(1) under good assumptions but worst-case O(n)?
5. Define α. Why can it exceed 1 with chaining?
6. Compare sorted-array search and insertion costs.
7. Explain primary and secondary clustering.
8. Why can setting a deleted linear-probing slot to EMPTY break search?
9. Why recompute indices during rehashing?
10. What does universal hashing randomize, and what does it not guarantee?

## Problems

11. Chain keys 12,17,4,9 with m=5 and h(k)=k mod 5; compute α.
12. Linearly probe keys 10,17,24 with m=7, h(k)=k mod 7; delete 17 and search 24.
13. Quadratically probe 22,33,44 with m=11 and h(k,i)=(k+i²) mod 11.
14. Double-hash 22,33,44 with m=11, h1(k)=k mod 11 and h2(k)=1+(k mod 10).
15. Rehash 12 and 17 when growing modulo-hashed buckets from 5 to 11.

## Answer key

1. ADT specifies behavior; arrays, trees, hash tables can implement it.
2. Example mappings: enrollment, marks lookup, deletion, correction, ID check, emptiness, count.
3. Collision means **different** keys map to the same index; duplicate key refers to the same key repeated.
4. Well-distributed keys yield short probes/chains; worst-case concentration costs linear work.
5. α=n/m; chaining buckets can hold multiple entries.
6. Sorted-array search O(log n); insertion with shifts O(n).
7. Primary: adjacent occupied runs; secondary: same starting hash gives identical probe sequence.
8. Search stops at never-used EMPTY, missing entries displaced past deleted slot.
9. New modulus/hash parameters give different positions.
10. Random choice from a family; collisions are still possible.
11. Bucket 2: 12,17; bucket 4: 4,9; α=0.8.
12. 3:10, 4:DELETED, 5:24; find 24 after 3→4→5.
13. Positions 0,1,4.
14. Positions 0,4,5.
15. New buckets 1 and 6.

## Learner status

- Not started → Learning → Practising → Mastered.
- Only mark **Mastered** after explaining a fresh example and solving independently.
