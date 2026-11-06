"""Executable DSA reference: Bloom planning and AVL dictionary. stdlib only.
SUPPLEMENTARY independent implementation, not copied professor slide code.
Run: python3 EC2/DSA/reference_code.py
"""
from __future__ import annotations
from dataclasses import dataclass
from math import log, ceil

def bloom_plan(n, p):
    assert n > 0 and 0 < p < 1
    bits = ceil(-n * log(p) / (log(2)**2))
    hashes = max(1, round(bits / n * log(2)))
    return bits, hashes

@dataclass
class Node:
    key: int
    value: str
    left: Node | None = None
    right: Node | None = None
    height: int = 1

def height(x): return x.height if x else 0
def update(x): x.height = 1 + max(height(x.left), height(x.right))
def bf(x): return height(x.left) - height(x.right)

def rotate_left(z):
    y = z.right
    middle = y.left
    y.left, z.right = z, middle
    update(z); update(y)
    return y

def rotate_right(z):
    y = z.left
    middle = y.right
    y.right, z.left = z, middle
    update(z); update(y)
    return y

def rebalance(x):
    update(x)
    if bf(x) > 1:
        if bf(x.left) < 0:
            x.left = rotate_left(x.left)
        return rotate_right(x)
    if bf(x) < -1:
        if bf(x.right) > 0:
            x.right = rotate_right(x.right)
        return rotate_left(x)
    return x

def insert(x, key, value):
    if x is None: return Node(key, value)
    if key < x.key: x.left = insert(x.left, key, value)
    elif key > x.key: x.right = insert(x.right, key, value)
    else: raise KeyError("duplicate key")
    return rebalance(x)

def min_node(x):
    while x.left: x = x.left
    return x

def delete(x, key):
    if x is None: return None
    if key < x.key: x.left = delete(x.left, key)
    elif key > x.key: x.right = delete(x.right, key)
    else:
        if x.left is None: return x.right
        if x.right is None: return x.left
        successor = min_node(x.right)
        # Dictionary invariant: copy value as well as key
        x.key, x.value = successor.key, successor.value
        x.right = delete(x.right, successor.key)
    return rebalance(x)

def search(x, key):
    while x:
        if x.key == key: return x.value
        x = x.left if key < x.key else x.right
    return None

def assert_avl(x, lower=float("-inf"), upper=float("inf")):
    if x is None: return 0
    assert lower < x.key < upper, "BST order broken"
    a = assert_avl(x.left, lower, x.key)
    b = assert_avl(x.right, x.key, upper)
    assert abs(a-b) <= 1, "AVL imbalance"
    assert x.height == 1 + max(a,b), "height incorrect"
    return x.height

def test():
    assert bloom_plan(10000, 0.01) == (95851,7)
    for sequence in [[30,20,10],[10,20,30],[30,10,20],[10,30,20],
                     [10,20,30,40,50,60,70]]:
        x = None
        for k in sequence:
            x = insert(x, k, "v"+str(k)); assert_avl(x)
        assert x.key == (40 if len(sequence)==7 else 20)
        for k in sequence: assert search(x,k) == "v"+str(k)
        for k in sequence[::2]: x = delete(x,k); assert_avl(x)
        for k in sequence[::2]: assert search(x,k) is None
    x=None
    for k in [50,30,70,20,40,60,80]:
        x=insert(x,k,"value"+str(k)); assert_avl(x)
    x=delete(x,50); assert_avl(x)
    assert search(x,60)=="value60" and search(x,50) is None
    print("PASS: Bloom sizing, all AVL insertion patterns, deletion, values, invariants")

if __name__=="__main__": test()
