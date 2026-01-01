from __future__ import annotations

from pathlib import Path


# ----------------------------
# Utilities
# ----------------------------

def sort3_desc(a: int, b: int, c: int) -> tuple[int, int, int]:
    # return x >= y >= z
    if a < b:
        a, b = b, a
    if b < c:
        b, c = c, b
    if a < b:
        a, b = b, a
    return a, b, c


def next_power_of_two(x: int) -> int:
    p = 1
    while p < x:
        p <<= 1
    return p


# ----------------------------
# Custom Hash Table (Open Addressing)
# key = (x, y)  where x>=y
# value = best two blocks by z: (z1, idx1), (z2, idx2) with z1 >= z2
# ----------------------------

class HashTableTop2:
    """
    Open addressing hash table storing:
      key: (x, y)
      value: top two (z, idx) pairs for that base
    No python dict/set used.
    """

    def __init__(self, expected_items: int):
        # keep load factor <= ~0.5 for speed
        cap = next_power_of_two(max(8, expected_items * 4))
        self.cap = cap
        self.mask = cap - 1

        # state: 0=empty, 1=filled
        self.state = bytearray(cap)

        self.kx = [0] * cap
        self.ky = [0] * cap

        self.z1 = [-1] * cap
        self.i1 = [-1] * cap
        self.z2 = [-1] * cap
        self.i2 = [-1] * cap

    @staticmethod
    def _mix64(v: int) -> int:
        # splitmix64-style mixing (works fine in Python int range)
        v &= (1 << 64) - 1
        v ^= (v >> 30)
        v = (v * 0xBF58476D1CE4E5B9) & ((1 << 64) - 1)
        v ^= (v >> 27)
        v = (v * 0x94D049BB133111EB) & ((1 << 64) - 1)
        v ^= (v >> 31)
        return v

    def _hash(self, x: int, y: int) -> int:
        # combine into 64-bit-ish then mix
        v = (x * 0x9E3779B185EBCA87 + y * 0xC2B2AE3D27D4EB4F) & ((1 << 64) - 1)
        return self._mix64(v)

    def _find_slot(self, x: int, y: int) -> int:
        h = self._hash(x, y)
        pos = h & self.mask
        while True:
            if self.state[pos] == 0:
                return pos
            if self.kx[pos] == x and self.ky[pos] == y:
                return pos
            pos = (pos + 1) & self.mask  # linear probing

    def update_top2(self, x: int, y: int, z: int, idx: int) -> None:
        pos = self._find_slot(x, y)
        if self.state[pos] == 0:
            self.state[pos] = 1
            self.kx[pos] = x
            self.ky[pos] = y
            self.z1[pos], self.i1[pos] = z, idx
            self.z2[pos], self.i2[pos] = -1, -1
            return

        # already exists: update top2 z
        z1, i1 = self.z1[pos], self.i1[pos]
        z2, i2 = self.z2[pos], self.i2[pos]

        if z > z1:
            # shift down
            self.z2[pos], self.i2[pos] = z1, i1
            self.z1[pos], self.i1[pos] = z, idx
        elif z != z1 and z > z2:
            self.z2[pos], self.i2[pos] = z, idx
        # else ignore

    def iter_filled_slots(self):
        for pos in range(self.cap):
            if self.state[pos] == 1:
                yield pos


# ----------------------------
# Solution
# ----------------------------

def solve(input_path: str = "input.txt", output_path: str = "output.txt") -> None:
    data = Path(input_path).read_text(encoding="utf-8").strip().split()
    if not data:
        raise ValueError("input.txt is empty")

    n = int(data[0])
    if n <= 0:
        raise ValueError("N must be positive")

    # Expect exactly 3n numbers after N
    if len(data) < 1 + 3 * n:
        raise ValueError("Not enough numbers for N blocks")

    ht = HashTableTop2(expected_items=n)

    best_diam = -1
    best_cnt = 1
    best_indices = (1,)  # 1-based

    p = 1
    for idx in range(1, n + 1):
        a = int(data[p]); b = int(data[p + 1]); c = int(data[p + 2])
        p += 3

        x, y, z = sort3_desc(a, b, c)

        # Option 1: single block stability = min(x,y,z) = z (since x>=y>=z)
        if z > best_diam:
            best_diam = z
            best_cnt = 1
            best_indices = (idx,)

        # Store for possible stacking: base (x,y) with height z
        ht.update_top2(x, y, z, idx)

    # Option 2: stack two blocks with same base (x,y):
    # diameter = min(y, z1+z2) (y is limiting base dimension because x>=y)
    for pos in ht.iter_filled_slots():
        z1 = ht.z1[pos]; i1 = ht.i1[pos]
        z2 = ht.z2[pos]; i2 = ht.i2[pos]
        if z2 < 0:
            continue  # need two blocks
        y = ht.ky[pos]
        diam = y if y < (z1 + z2) else (z1 + z2)

        if diam > best_diam:
            best_diam = diam
            best_cnt = 2
            a, b = (i1, i2) if i1 < i2 else (i2, i1)
            best_indices = (a, b)

    # Write output exactly 3 lines
    out_lines = []
    out_lines.append(str(best_cnt))
    if best_cnt == 1:
        out_lines.append(str(best_indices[0]))
    else:
        out_lines.append(f"{best_indices[0]} {best_indices[1]}")
    out_lines.append(str(best_diam))

    Path(output_path).write_text("\n".join(out_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    solve()
