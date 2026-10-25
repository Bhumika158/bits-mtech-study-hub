# Session 01 — Rapid revision

**Dictionary ADT:** Maps keys to values; common operations: insert, search, delete, update, contains, isEmpty and size. ADT semantics are separate from implementation.

**Implementations:** Unsorted list has linear search; sorted array permits binary search but maintaining order costs shifts; a balanced BST searches in logarithmic time; hash table lookup is expected constant time under suitable assumptions, but worst case can be linear.

**Hashing:** h(k) maps a key to a table position. A collision is when different keys map to the same slot, not the existence of duplicate keys.

**Load factor:** α = n/m, with n stored entries and m buckets/slots. Separate chaining allows α > 1; open addressing requires room for new entries.

**Separate chaining:** Colliding entries share a bucket's chain; average chain length α; poor clustering can cause O(n) search.

**Rehashing:** Allocate a larger table and reinsert entries using the new table size/hash function.

**Open addressing:** All entries occupy table slots. Probe sequence must find the target or an available slot. Deleted entries often need tombstones to preserve search paths.

- Linear probing: h(k,i) = (h(k)+i) mod m; primary clustering.
- Quadratic probing: h(k,i) = (h(k)+c1*i+c2*i²) mod m; coverage depends on parameters and m.
- Double hashing: h(k,i) = (h1(k)+i*h2(k)) mod m; choose h2(k) relatively prime to m to cover the table.

**Universal hashing:** Choose a function randomly from a designed family to bound collision probability for distinct keys; contrast this with a fixed deterministic choice.

**Source caution:** These are condensed study statements; check instructor's correction near slide 40 before copying the slide's numerical example. **Bloom filters begin in a later session.**
