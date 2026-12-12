import os

# Bitset BFS: the whole maze is one big integer, one bit per cell, so each
# BFS layer is a handful of C-level big-int shifts and ANDs.
#
# Parsing a maze is also one C-level pass. The maze's raw bytes (rows joined
# by LF) are translated so open cells ('.', 'S', 'E') become '1' and walls
# and LFs become '0', then reversed and parsed as a binary integer. In the
# reversed string the byte at region offset j lands on bit j, so a cell's
# bit index is exactly its byte offset in the region: row * (cols + 1) +
# col, where the LF at each row's end is a permanently-zero pad column.
# That single pad column stops left/right shifts wrapping a row: shifting
# right from column 0 lands on the previous row's pad bit, and shifting
# left from the last column lands on this row's pad bit, and both are 0 in
# the open-cell mask. S and E bit indices are just their byte offsets.
TABLE = bytes(49 if c in b".SE" else 48 for c in range(256))

# Lazily built byte -> its 8 bits as bytes, for the per-cell fallback below.
# Building it costs a fraction of a millisecond, so mazes that never switch
# never pay for it.
_BYTE_BITS = None


def _per_cell_bfs(unvisited, cells, goal, width, rows, dist):
    """Finish a BFS cell by cell from `cells` (all at distance `dist`).

    `unvisited` is the open-cell bitmask with visited cells cleared; `goal`
    and `cells` are bit indices into it. Returns the goal distance or -1.
    """
    global _BYTE_BITS
    if _BYTE_BITS is None:
        _BYTE_BITS = [bytes((b >> i) & 1 for i in range(8)) for b in range(256)]
    # Expand the bitmask to one byte per cell. A width of zero bytes padded
    # on both ends (indices shifted by width) makes every neighbour lookup
    # land inside the array, so the inner loop needs no bounds checks: the
    # pad column and the padded rows are all zero, i.e. walls.
    nbytes = (rows * width + 7) // 8
    open_arr = bytearray(width)
    open_arr += b"".join(
        _BYTE_BITS[b] for b in unvisited.to_bytes(nbytes, "little")
    )
    open_arr += bytes(width)
    goal += width
    cur = [idx + width for idx in cells]
    for idx in cur:
        open_arr[idx] = 0
    while cur:
        nxt = []
        append = nxt.append
        dist += 1
        for idx in cur:
            nb = idx - 1
            if open_arr[nb]:
                if nb == goal:
                    return dist
                open_arr[nb] = 0
                append(nb)
            nb = idx + 1
            if open_arr[nb]:
                if nb == goal:
                    return dist
                open_arr[nb] = 0
                append(nb)
            nb = idx - width
            if open_arr[nb]:
                if nb == goal:
                    return dist
                open_arr[nb] = 0
                append(nb)
            nb = idx + width
            if open_arr[nb]:
                if nb == goal:
                    return dist
                open_arr[nb] = 0
                append(nb)
        cur = nxt
    return -1


def solve(data):
    find = data.find
    nl = find(b"\n")
    total = int(data[:nl])
    pos = nl + 1
    answers = []
    for _ in range(total):
        nl = find(b"\n", pos)
        space = find(b" ", pos, nl)
        rows = int(data[pos:space])
        cols = int(data[space + 1:nl])
        start = nl + 1
        width = cols + 1
        end = start + rows * width
        open_bits = int(data[start:end].translate(TABLE)[::-1], 2)
        goal = find(b"E", start, end) - start
        frontier = 1 << (find(b"S", start, end) - start)
        goal_bit = 1 << goal
        unvisited = open_bits ^ frontier
        dist = 0
        found = -1
        while frontier:
            frontier = (
                (frontier << 1)
                | (frontier >> 1)
                | (frontier << width)
                | (frontier >> width)
            ) & unvisited
            dist += 1
            if frontier & goal_bit:
                found = dist
                break
            unvisited ^= frontier
            # A bitset layer costs the same however few cells are in the
            # frontier, so a long thin corridor (frontier of a cell or two
            # for thousands of layers) is far cheaper cell by cell. Check
            # occasionally: if the frontier is tiny and even the Manhattan
            # distance to the goal says many layers remain, switch. The
            # check itself is one AND per layer plus a rare bit_count.
            if dist & 127 == 0 and frontier and frontier.bit_count() <= 8:
                goal_row, goal_col = divmod(goal, width)
                cells = []
                nearest = rows + cols
                rest = frontier
                while rest:
                    low = rest & -rest
                    idx = low.bit_length() - 1
                    cells.append(idx)
                    rest ^= low
                    row, col = divmod(idx, width)
                    apart = abs(row - goal_row) + abs(col - goal_col)
                    if apart < nearest:
                        nearest = apart
                if nearest > 160:
                    found = _per_cell_bfs(
                        unvisited, cells, goal, width, rows, dist
                    )
                    break
        answers.append(str(found))
        pos = end
    return "\n".join(answers) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        data = fh.read()
    out = solve(data)
    stem = name[:-3] if name.endswith(".in") else name
    with open(out_dir + "/" + stem + ".out", "w") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()
