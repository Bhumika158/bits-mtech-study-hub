# Chapter 4 — Questions a first-time learner is likely to ask

**Provenance:** These are **supplementary teaching FAQs**, not verbatim exam questions or professor quotations. See [Session 01 textbook](session-01-2026-10-03/textbook.md) and [Session 02 textbook](session-02-2026-10-10/textbook.md) for detailed algorithms and evidence.

## Dictionary and hashing

**1. Is a dictionary the same as a hash table?** No. Dictionary is the desired key→value behavior (ADT); a hash table is one implementation. Ordered trees and arrays can implement dictionaries too.

**2. Must values be unique?** No. Keys must be unique in the ordinary map used for these lectures, but two different keys can map to equal values.

**3. If two keys hash to the same index, are they duplicates?** No. Different keys can collide. Duplicate means the *actual key* appears more than once under a unique-key policy.

**4. Why can't hashing avoid all collisions?** Fixed table positions are fewer than possible keys. By the pigeonhole principle, different keys must share slots for some inputs.

**5. What's the advantage of chaining?** Many entries can share one bucket; deletion is relatively straightforward. Long chains and pointer overhead are disadvantages.

**6. What is a load factor?** α=n/m. For chaining it is the average entries per bucket and may exceed 1. For open addressing, an active entry occupies a table slot, so n≤m.

**7. Can α=1 mean no collisions?** Only if distribution happens to place one key in every bucket. α alone does not tell you collision count.

**8. Why use open addressing?** It stores entries directly in table slots and may improve locality; collision handling must follow carefully designed probe sequences.

**9. What is primary clustering?** A long run of occupied adjacent slots in linear probing that grows as colliding insertions attach to it.

**10. Does quadratic probing solve all clustering?** No. It avoids the same contiguous pattern but keys with the same initial hash can follow identical probes (secondary clustering); some sequences fail to visit all slots.

**11. Why use a second hash in double hashing?** To derive a key-dependent step size, reducing repeated probe paths among colliding keys.

**12. Why must double-hash step and table size be coprime?** Otherwise repeated additions may cycle through only a subset of slots and miss free positions.

**13. Why can't deletion in open addressing always make the slot EMPTY?** Entries farther along the same probe chain would become unreachable to a search that stops at the first never-used slot.

**14. Why can't insertion stop at the first DELETED slot?** The key being inserted may already exist farther along the probe sequence; stopping early would create duplicates.

**15. Is rehashing a probing method?** No. In this chapter rehashing means allocating a new table (often larger) and recomputing positions of existing entries.

**16. Isn't rehashing O(n) and therefore slow?** A single resize is O(n). If growth is geometric, the total work across many insertions is bounded geometrically, yielding amortized O(1) resizing overhead per insertion.

**17. Is hash-table search guaranteed O(1)?** No. Expected O(1) relies on assumptions about hash distribution, load factor and operation behavior. Worst-case lookup can be O(n).

**18. Why universal hashing?** Randomly select from a family designed to limit collision probability for distinct keys. It doesn't eliminate collisions or permit a different hash function for every lookup.

**19. Should I always start with a huge capacity?** No. Pre-sizing reduces resize spikes when growth is predictable, but may reserve lots of unused memory. Balance latency, memory, and expected growth.

## Bloom filters

**20. Is a Bloom filter a smaller hash table?** Not exactly. It's a compact membership structure storing bits, not the actual entries or values.

**21. What does "definitely not present" mean?** At least one bit that would have been set by insertion is zero. Under correct classical operation, the key cannot have been inserted.

**22. What does "possibly present" mean?** Every checked bit is one, but other inserted keys may have set them. Verify against exact storage.

**23. Can Bloom filters give false negatives?** Not for a correct conventional insert-only filter with consistent hashing and intact state. Unsafe deletion or inconsistent hashing can break that assumption.

**24. Why not just clear a deleted key's bits?** Several keys can share a bit; clearing it can make other keys falsely absent.

**25. Why are more hashes not always better?** Hashes set more bits, which initially helps reduce accidental matches but eventually saturates the bit array. For a fixed m,n there is an optimal k.

**26. How do you size it?** For n expected keys and p target false-positive rate, approximately m=−n ln(p)/(ln2)² bits and k=(m/n)ln2 hashes. These are the **professor's unanswered homework questions**, completed in the supplementary guide.

**27. When can a Bloom filter hurt performance?** If true queries dominate, exact lookup is already cheap, hashing costs outweigh avoided work, or filter upkeep is expensive.

## BST and AVL

**28. Is a BST always balanced?** No. Inserting sorted keys into an ordinary BST can create a linked-list-like shape and O(n) searching.

**29. Does BST ordering apply only to immediate children?** No. Every descendant in the left subtree must be smaller than the ancestor, and every descendant in the right subtree greater.

**30. Why does inorder traversal produce sorted keys?** The recursive BST property ensures the entire left subtree precedes the node and the right follows it.

**31. What are the BST deletion cases?** Zero children: unlink; one child: splice the child; two children: move in the inorder successor (or a consistent predecessor alternative) and delete its original node.

**32. What is the inorder successor of a node with a right subtree?** The leftmost/minimum node in that right subtree.

**33. Why copy successor *value* during dictionary deletion?** Every key must remain paired with its original associated value; copying the key only corrupts the mapping.

**34. What is AVL balance factor?** Height(left subtree) − height(right subtree). Every node must remain at -1,0,+1.

**35. Is AVL balance defined by equal node counts?** No. It is based on subtree height difference.

**36. What are LL, RR, LR and RL?** Four ways a local subtree can become too tall. Fix with right rotation, left rotation, left-then-right, or right-then-left respectively.

**37. Do rotations reorder keys?** They change parent/child links, but preserve BST inorder ordering. The middle subtree must be reattached.

**38. Why is AVL search O(log n)?** Height-balance forces tree height to remain logarithmic in the number of nodes.

**39. Is AVL insertion just BST insertion?** It starts as BST insertion but then updates heights and rotates to repair affected ancestors.

**40. Why is AVL deletion harder than insertion?** A deletion can shorten subtrees and cause new imbalances at several ancestors, requiring repeated upward repairs.

## Exam preparation

**41. Which implementations should I memorize?** Understand all ADT operations, chaining, open-addressed search/insert/delete with tombstones, rehash, Bloom insert/query, BST search/insert/delete and AVL rotations/rebalancing. Use the algorithm handbook rather than memorizing 20 unrelated code fragments.

**42. How do I answer a complexity question?** Name n and any load factor/height assumptions; give best, average/expected and worst as appropriate. State why the bound holds.

**43. How should I draw a tree question?** Show insertion/deletion path, the exact node being changed, all affected heights and balance factors, rotation(s), and final inorder/balance verification.

**44. What if a slide example is wrong?** Flag the specific slide, show the independently checked answer with rationale and do not claim the corrected output is the lecturer's until official correction arrives.

**45. Is this material complete for Chapter 4?** No: it is a deep reference for **Sessions 01 and 02 only**. The shared deck's rank/range and k-d tree topics await lecture transcripts, and AVL is revisited next class.
