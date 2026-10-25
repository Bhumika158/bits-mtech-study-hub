# Algorithm walkthroughs — Session 01

> **Supplementary constructed examples**, not examples attributed to the professor. Check slide diagrams before treating calculations in provisional slides as verified.

## Separate chaining

Use m=5 and h(k)=k mod 5; insert 12,17,4,9. Bucket 2 holds [12,17]; bucket 4 holds [4,9]. Load factor α=4/5=0.8. To search 17, compute bucket 2 and traverse that chain.

## Linear probing and tombstones

Let m=7, h(k)=k mod 7; insert 10,17,24. Positions are 3,4,5. Delete 17 and mark position 4 DELETED rather than EMPTY. Search 24 follows 3→4→5 and succeeds; an EMPTY marker at 4 would incorrectly stop the search.

## Quadratic probing

Let m=11, h(k)=k mod 11, h(k,i)=(h(k)+i²) mod 11. Insert 22,33,44: positions 0,1,4. Write each candidate i=0,1,2 as appropriate. Actual coverage depends on the coefficients and table size.

## Double hashing

Let m=11, h1(k)=k mod 11, h2(k)=1+(k mod 10), h(k,i)=(h1(k)+i·h2(k)) mod 11. Insert 22,33,44: positions 0,4,5, respectively. These are **not** the professor's slide-40 example, which needs correction review.

## Rehashing

At m=5, keys 12 and 17 share bucket 2. At new m=11, they move to 1 and 6. Moving to a larger array without recomputing indices is incorrect.

## How to solve any probing problem

1. Write table size, hash function and collision policy.
2. Calculate candidates in increasing probe order and mark occupied positions.
3. Show the final table clearly.
4. For deletion/search use the correct EMPTY vs DELETED semantics.
5. Check load factor, wraparound and step-size conditions.
