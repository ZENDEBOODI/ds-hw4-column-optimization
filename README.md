# DS HW4 – Hash Table with Open Addressing

This repository contains the solution for Homework 4 of the Data Structures course.

## Key Constraints
- Python dictionary (`dict`) is NOT used.
- A custom hash table is implemented.

## Implementation Details
- Each block is normalized as (x ≥ y ≥ z).
- Stability of one block: min(x, y, z).
- Stability of two stacked blocks with the same base (x, y):
  min(y, z1 + z2).
- For each base (x, y), only the two largest heights are kept.
- Hash table collision handling is done using **open addressing (linear probing)**.

## Files
- solution.py
- input.txt
- output.txt

## Complexity
- Time complexity: O(N)
- Space complexity: O(N)
