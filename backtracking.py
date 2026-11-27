import json
import time
from collections import defaultdict


def solve_sudoku(board, size, box_rows, box_cols):
    # create a bitmask where each bit from 0 to (size - 1) represents a valid number
    full_mask = (1 << size) - 1
    num_box_cols = size // box_cols
    num_box_rows = size // box_rows

    # track numbers already used in each row, column and sub grid using bitmasks
    rows = [0] * size
    cols = [0] * size
    boxes = [[0] * num_box_cols for _ in range(num_box_rows)]
    empty_cells = []

    # map each single bit back to its actual Sudoku number
    bit_to_num = {1 << (i - 1): i for i in range(1, size + 1)}

    # record all initial numbers and keep track of empty cells
    for r in range(size):
        for c in range(size):
            val = board[r][c]
            br, bc = r // box_rows, c // box_cols
            if val != 0:
                # turn on the bit for this number in its row, column, and box
                bit = 1 << (val - 1)
                rows[r] |= bit
                cols[c] |= bit
                boxes[br][bc] |= bit
            else:
                empty_cells.append((r, c))

    def backtrack():
        # if there are no empty cells then the board is solved
        if not empty_cells:
            return True

        # find the empty cell with the fewest possible valid choices left
        min_options = size + 1
        best_idx = -1
        best_mask = 0
        cell_masks = [0] * len(empty_cells)

        for idx, (r, c) in enumerate(empty_cells):
            br, bc = r // box_rows, c // box_cols
            # combine row, col and box rules to find which numbers are still allowed
            allowed_mask = full_mask & ~(rows[r] | cols[c] | boxes[br][bc])
            # dead end so we backtrack
            if allowed_mask == 0:
                return False

            cell_masks[idx] = allowed_mask
            count = allowed_mask.bit_count()

            # pick the spot with the fewest valid options
            if count < min_options:
                min_options = count
                best_idx = idx
                best_mask = allowed_mask
                # if a cell only has one option, pick it right away
                if min_options == 1:
                    break

        # if no cell has a single forced choice, check for hidden singles
        if min_options > 1:
            row_once = [0] * size
            row_more = [0] * size
            col_once = [0] * size
            col_more = [0] * size
            box_once = [[0] * num_box_cols for _ in range(num_box_rows)]
            box_more = [[0] * num_box_cols for _ in range(num_box_rows)]

            # count how many times each candidate number appears in each row, col, and box
            for idx, (r, c) in enumerate(empty_cells):
                br, bc = r // box_rows, c // box_cols
                m = cell_masks[idx]

                row_more[r] |= row_once[r] & m
                row_once[r] ^= m

                col_more[c] |= col_once[c] & m
                col_once[c] ^= m

                box_more[br][bc] |= box_once[br][bc] & m
                box_once[br][bc] ^= m

            # see if any cell has a number that only appears once in its row, col, or box
            for idx, (r, c) in enumerate(empty_cells):
                br, bc = r // box_rows, c // box_cols
                m = cell_masks[idx]
                unique = m & (
                    (row_once[r] & ~row_more[r])
                    | (col_once[c] & ~col_more[c])
                    | (box_once[br][bc] & ~box_more[br][bc])
                )
                if unique:
                    best_idx = idx
                    best_mask = unique & -unique
                    break

        # remove this cell from list temporarily
        r, c = empty_cells.pop(best_idx)
        br, bc = r // box_rows, c // box_cols

        # try each valid choice for this cell
        mask = best_mask
        while mask:
            # pull out one allowed number bit at a time
            bit = mask & -mask
            mask ^= bit
            num = bit_to_num[bit]

            # place the choice
            board[r][c] = num
            rows[r] |= bit
            cols[c] |= bit
            boxes[br][bc] |= bit

            # move to the next empty cell recursively
            if backtrack():
                return True

            # if it didn't lead to a solution, backtrack
            rows[r] ^= bit
            cols[c] ^= bit
            boxes[br][bc] ^= bit
            board[r][c] = 0

        # if no numbers worked, put the cell back and return false
        empty_cells.insert(best_idx, (r, c))
        return False

    return backtrack()


# load puzzles from dataset
try:
    with open("data_set.json", "r") as file:
        puzzles = json.load(file)
except FileNotFoundError:
    print("Error: Please save your dataset as 'data_set.json' in the same folder.")
    puzzles = []

# store execution times grouped by difficulty level
times_by_difficulty = defaultdict(list)

# print the formatting header
print(f"{'Puzzle ID':<18} | {'Size':<4} | {'Difficulty':<10} | {'Time Taken (s)':<15} | Status")
print("-" * 65)

# run the solver on each puzzle and note execution time
for item in puzzles:
    puzzle_id = item["id"]
    size = item["size"]
    difficulty = item["difficulty"]
    box_rows = item["box_rows"]
    box_cols = item["box_cols"]

    # make a copy of the puzzle so it doesn't overwrite original data
    grid_copy = [row[:] for row in item["puzzle"]]
    expected_solution = item["solution"]

    # start timer, solve, stop timer
    start_time = time.perf_counter()
    solved = solve_sudoku(grid_copy, size, box_rows, box_cols)
    end_time = time.perf_counter()

    execution_time = end_time - start_time
    times_by_difficulty[difficulty].append(execution_time)

    # check the results against the expected output
    if solved and grid_copy == expected_solution:
        status = "Passed"
    elif solved:
        status = "Wrong Solution"
    else:
        status = "Failed"

    print(
        f"{puzzle_id:<18} | {size:<4} | {difficulty:<10} | {execution_time:.6f}s | {status}",
        flush=True,
    )

# print comparison summary table by difficulty
print("\n" + "=" * 75)
print("TIME COMPARISON BY DIFFICULTY")
print("=" * 75)
print(f"{'Difficulty':<12} | {'Count':<6} | {'Avg Time (s)':<14} | {'Total Time (s)':<15} | {'Min / Max (s)'}")
print("-" * 75)

ordered_levels = ["easy", "medium", "hard"]
seen = set()

for level in ordered_levels + list(times_by_difficulty.keys()):
    if level in times_by_difficulty and level not in seen:
        seen.add(level)
        times = times_by_difficulty[level]
        count = len(times)
        total_t = sum(times)
        avg_t = total_t / count
        min_t = min(times)
        max_t = max(times)

        print(
            f"{level:<12} | {count:<6} | {avg_t:<14.6f} | {total_t:<15.6f} | {min_t:.6f}s / {max_t:.6f}s"
        )
