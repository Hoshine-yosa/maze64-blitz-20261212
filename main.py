import os

# Bitset BFS: the whole maze is one big integer, one bit per cell, with a
# wall column padded on both sides so left/right shifts cannot wrap a row.
# Each BFS layer is a handful of C-level big-int operations.
# Row bytes -> bits: '.'/'S'/'E' become '1', '#' becomes '0', and the row
# parses as binary directly, so the rightmost cell is the low bit of its
# row slice (a mirrored maze has the same distances; S/E are mirrored too).
TABLE = bytes(49 if c in b".SE" else 48 for c in range(256))


def solve(data):
    lines = data.split(b"\n")
    total = int(lines[0])
    pos = 1
    answers = []
    for _ in range(total):
        head = lines[pos].split()
        rows = int(head[0])
        cols = int(head[1])
        pos += 1
        width = cols + 2
        open_bits = 0
        start = -1
        goal = -1
        shift = 1
        for _row in range(rows):
            line = lines[pos]
            pos += 1
            open_bits |= int(line.translate(TABLE), 2) << shift
            if start < 0:
                p = line.find(b"S")
                if p >= 0:
                    start = shift + cols - 1 - p
            if goal < 0:
                p = line.find(b"E")
                if p >= 0:
                    goal = shift + cols - 1 - p
            shift += width
        frontier = 1 << start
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
        answers.append(str(found))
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
