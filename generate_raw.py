from pathlib import Path
import random

import numpy as np
import pandas as pd


ALPHABET = "ABCD"
EMPTY = "."
LABELS = "ABCD"
GRID_SIZE = 5
N_CASES = 1800


def parse_grid(text):
    return [list(row) for row in str(text).split("/")]


def encode_grid(grid):
    return "/".join("".join(row) for row in grid)


def _rotate90(grid):
    return [list(row) for row in zip(*grid[::-1])]


def _rotate180(grid):
    return _rotate90(_rotate90(grid))


def _rotate270(grid):
    return _rotate90(_rotate180(grid))


def _flip_h(grid):
    return [row[::-1] for row in grid]


def _flip_v(grid):
    return grid[::-1]


def _transpose(grid):
    return [list(row) for row in zip(*grid)]


def _anti_transpose(grid):
    return _rotate180(_transpose(grid))


def _shift(grid, dy, dx):
    n = len(grid)
    out = [[EMPTY for _ in range(n)] for _ in range(n)]
    for y in range(n):
        for x in range(n):
            out[(y + dy) % n][(x + dx) % n] = grid[y][x]
    return out


def _swap_vertical_halves(grid):
    return [row[3:] + row[2:3] + row[:2] for row in grid]


def _swap_horizontal_halves(grid):
    return grid[3:] + grid[2:3] + grid[:2]


def _cycle_symbols(grid, shift):
    lookup = {ch: ALPHABET[(idx + shift) % len(ALPHABET)] for idx, ch in enumerate(ALPHABET)}
    lookup[EMPTY] = EMPTY
    return [[lookup[ch] for ch in row] for row in grid]


def _swap_symbols(grid, a, b):
    out = []
    for row in grid:
        new_row = []
        for ch in row:
            if ch == a:
                new_row.append(b)
            elif ch == b:
                new_row.append(a)
            else:
                new_row.append(ch)
        out.append(new_row)
    return out


def _clear_border(grid):
    n = len(grid)
    out = [row[:] for row in grid]
    for idx in range(n):
        out[0][idx] = EMPTY
        out[n - 1][idx] = EMPTY
        out[idx][0] = EMPTY
        out[idx][n - 1] = EMPTY
    return out


def _clear_cross(grid):
    n = len(grid)
    c = n // 2
    out = [row[:] for row in grid]
    for idx in range(n):
        out[c][idx] = EMPTY
        out[idx][c] = EMPTY
    return out


def build_transforms():
    transforms = []

    def add(name, family, difficulty, fn):
        transforms.append({"name": name, "family": family, "difficulty": difficulty, "fn": fn})

    add("rotate90", "geometric_rotation", "medium", _rotate90)
    add("rotate180", "geometric_rotation", "easy", _rotate180)
    add("rotate270", "geometric_rotation", "medium", _rotate270)
    add("flip_h", "mirror", "easy", _flip_h)
    add("flip_v", "mirror", "easy", _flip_v)
    add("transpose", "diagonal_reflection", "medium", _transpose)
    add("anti_transpose", "diagonal_reflection", "medium", _anti_transpose)
    add("shift_north", "cyclic_shift", "medium", lambda grid: _shift(grid, -1, 0))
    add("shift_south", "cyclic_shift", "medium", lambda grid: _shift(grid, 1, 0))
    add("shift_west", "cyclic_shift", "medium", lambda grid: _shift(grid, 0, -1))
    add("shift_east", "cyclic_shift", "medium", lambda grid: _shift(grid, 0, 1))
    add("swap_vertical_halves", "quire_fold", "hard", _swap_vertical_halves)
    add("swap_horizontal_halves", "quire_fold", "hard", _swap_horizontal_halves)
    add("clear_border", "masking", "hard", _clear_border)
    add("clear_cross", "masking", "hard", _clear_cross)

    for shift in range(1, len(ALPHABET)):
        add(f"cycle_symbols_{shift}", "ink_recode", "hard", lambda grid, shift=shift: _cycle_symbols(grid, shift))
    for a, b in [("A", "B"), ("A", "C"), ("A", "D"), ("B", "C"), ("B", "D"), ("C", "D")]:
        add(f"swap_{a}_{b}", "ink_recode", "hard", lambda grid, a=a, b=b: _swap_symbols(grid, a, b))
    return transforms


TRANSFORMS = build_transforms()


def _random_grid(rng):
    grid = []
    for _ in range(GRID_SIZE):
        row = []
        for _ in range(GRID_SIZE):
            if rng.random() < 0.58:
                row.append(EMPTY)
            else:
                row.append(str(rng.choice(list(ALPHABET))))
        grid.append(row)

    flat = [ch for row in grid for ch in row]
    if sum(ch != EMPTY for ch in flat) < 7:
        positions = rng.choice(np.arange(GRID_SIZE * GRID_SIZE), size=7, replace=False)
        for pos in positions:
            grid[int(pos) // GRID_SIZE][int(pos) % GRID_SIZE] = str(rng.choice(list(ALPHABET)))
    if len({ch for row in grid for ch in row if ch != EMPTY}) < 3:
        positions = rng.choice(np.arange(GRID_SIZE * GRID_SIZE), size=3, replace=False)
        for pos, ch in zip(positions, rng.choice(list(ALPHABET), size=3, replace=False)):
            grid[int(pos) // GRID_SIZE][int(pos) % GRID_SIZE] = str(ch)
    return grid


def _valid_grid(text):
    rows = str(text).split("/")
    return len(rows) == GRID_SIZE and all(len(row) == GRID_SIZE and set(row) <= set(ALPHABET + EMPTY) for row in rows)


def _matching_query_outputs(demos, query_grid):
    outputs = []
    names = []
    for transform in TRANSFORMS:
        try:
            if all(encode_grid(transform["fn"](parse_grid(inp))) == out for inp, out in demos):
                out = encode_grid(transform["fn"](query_grid))
                if _valid_grid(out):
                    outputs.append(out)
                    names.append(transform["name"])
        except Exception:
            continue
    return outputs, names


def _mutations(text, rng):
    grid = parse_grid(text)
    items = [
        encode_grid(_rotate90(grid)),
        encode_grid(_flip_h(grid)),
        encode_grid(_shift(grid, 0, 1)),
    ]
    y = int(rng.integers(0, GRID_SIZE))
    x = int(rng.integers(0, GRID_SIZE))
    altered = [row[:] for row in grid]
    choices = list(ALPHABET + EMPTY)
    choices.remove(altered[y][x])
    altered[y][x] = str(rng.choice(choices))
    items.append(encode_grid(altered))
    return [item for item in items if _valid_grid(item)]


def _choice_set(query_grid, target, rng):
    distractors = []
    shuffled = list(TRANSFORMS)
    random.Random(int(rng.integers(0, 2**31 - 1))).shuffle(shuffled)
    for transform in shuffled:
        out = encode_grid(transform["fn"](query_grid))
        if out != target and out not in distractors:
            distractors.append(out)
        if len(distractors) >= 8:
            break
    for out in _mutations(target, rng):
        if out != target and out not in distractors:
            distractors.append(out)
    if len(distractors) < 3:
        raise ValueError("not enough distractors")
    choices = [target] + distractors[:3]
    rng.shuffle(choices)
    return choices, LABELS[choices.index(target)]


def _make_case(case_index, rng):
    for _ in range(2500):
        transform = TRANSFORMS[int(rng.integers(0, len(TRANSFORMS)))]
        demo_inputs = [_random_grid(rng) for _ in range(4)]
        query_grid = _random_grid(rng)
        demos = [(encode_grid(grid), encode_grid(transform["fn"](grid))) for grid in demo_inputs]
        target = encode_grid(transform["fn"](query_grid))
        if target == encode_grid(query_grid):
            continue

        outputs, matching_names = _matching_query_outputs(demos, query_grid)
        if not outputs or set(outputs) != {target}:
            continue

        try:
            choices, label = _choice_set(query_grid, target, rng)
        except ValueError:
            continue

        demos_text = " | ".join(f"{inp}>{out}" for inp, out in demos)
        return {
            "case_id": f"bqs_raw_{case_index:06d}",
            "demonstrations": demos_text,
            "query_grid": encode_grid(query_grid),
            "choice_a": choices[0],
            "choice_b": choices[1],
            "choice_c": choices[2],
            "choice_d": choices[3],
            "answer_label": label,
            "difficulty": transform["difficulty"],
            "rule_family": transform["family"],
            "rule_name": transform["name"],
            "matching_rule_count": len(matching_names),
        }
    raise RuntimeError(f"could not make unique case {case_index}")


def main():
    root = Path(__file__).resolve().parent
    rng = np.random.default_rng(20260629)
    rows = [_make_case(idx, rng) for idx in range(N_CASES)]
    frame = pd.DataFrame(rows)
    frame.to_csv(root / "data.csv", index=False)
    print(f"wrote {len(frame)} cases to {root / 'data.csv'}")
    print(frame["answer_label"].value_counts(normalize=True).sort_index().round(3).to_dict())
    print(frame["rule_family"].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
