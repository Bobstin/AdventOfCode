# FORCED_TRACES_FROM_BLOCKED = {
#     ("L", "R"): "|",
#     ("T", "B"): "-",
#     ("L", "T"): "F",
#     ("R", "T"): "7",
#     ("L", "B"): "L",
#     ("R", "B"): "J",
# }

# FORCED_TRACES_FROM_CONNECTED = {
#     ("L", "R"): "-",
#     ("T", "B"): "|",
#     ("L", "T"): "J",
#     ("R", "T"): "L",
#     ("L", "B"): "7",
#     ("R", "B"): "F",
# }

BLOCKED = {
    "L": ["#","|", "7", "J"],
    "R": ["#","|", "F", "L"],
    "T": ["#","-", "L", "J"],
    "B": ["#","-", "F", "7"],
}

CONNECTED = {
    "L": ["-", "L", "F"],
    "R": ["-", "7", "J"],
    "T": ["|", "F", "7"],
    "B": ["|", "L", "J"]
}

RELATIVE_POSITION = {
    "L": (-1, 0),
    "R": (1, 0),
    "T": (0, -1),
    "B": (0, 1)
}

CONNECTIONS = {
    "|": ["T", "B"],
    "-": ["L", "R"],
    "F": ["B", "R"],
    "7": ["B", "L"],
    "L": ["T", "R"],
    "J": ["T", "L"]
}

TRACE_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
    ".": 0,
    "#": 0,
}

DIRECTION_FLIPS = {
    "L": "R",
    "R": "L",
    "T": "B",
    "B": "T"
}


def load_grid(filename):
    with open(filename, "r") as f:
        return [list(line.strip()) for line in f]

def get_possible_traces(grid, position):
    connected = []
    blocked = []

    for direction in ["L", "R", "T", "B"]:
        #import pdb; pdb.set_trace()
        test_position = (position[0] + RELATIVE_POSITION[direction][0], position[1] + RELATIVE_POSITION[direction][1])
        if test_position[0] < 0 or test_position[1] < 0:
            blocked.append(direction)
        else:
            try:
                trace_in_direction = grid[test_position[1]][test_position[0]]
                if trace_in_direction in BLOCKED[direction]:
                    blocked.append(direction)
                if trace_in_direction in CONNECTED[direction]:
                    connected.append(direction)
            except IndexError:
                blocked.append(direction)

    possible = []
    for trace in CONNECTIONS.keys():
        if CONNECTIONS[trace][0] in blocked or CONNECTIONS[trace][1] in blocked:
            continue

        found_invalid_connection = False
        for direction in connected:
            if direction not in CONNECTIONS[trace]:
                found_invalid_connection = True
                break

        if not found_invalid_connection:
            possible.append(trace)

    return possible

def clean_grid(grid):
    impossible_grid = False
    while True:
        made_fix = False
        number_of_possible_traces = {}
        for y in range(len(grid)):
            for x in range(len(grid[y])):
                if grid[y][x] == ".":
                    possible_traces = get_possible_traces(grid, (x, y))
                    number_of_possible_traces[(x, y)] = len(possible_traces)
                    if len(possible_traces) == 0:
                        impossible_grid = True
                    if len(possible_traces) == 1:
                        grid[y][x] = possible_traces[0]
                        made_fix = True
        if not made_fix or impossible_grid:
            break
    return grid, impossible_grid, number_of_possible_traces

def time_grid(grid):
    total_time = 0
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            time_factor = 1 + y + 1000 * x
            # print(f"Adding time for cell ({x}, {y}): {grid[y][x]}: {time_factor} * {TRACE_TIMES[grid[y][x]]}")
            total_time += time_factor * TRACE_TIMES[grid[y][x]]
    return total_time

def print_grid(grid):
    for row in grid:
        print("".join(row))


def detect_loops(grid):
    visited_positions = set()
    #import pdb; pdb.set_trace()
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            if (x, y) in visited_positions:
                continue
            if grid[y][x] in [".", "#"]:
                continue

            visited_positions.add((x, y))

            # Try one direction
            next_direction = CONNECTIONS[grid[y][x]][0]
            next_position = (x + RELATIVE_POSITION[next_direction][0], y + RELATIVE_POSITION[next_direction][1])
            loop_size = 1
            while True:
                visited_positions.add(next_position)
                #print(next_position)
                if grid[next_position[1]][next_position[0]] in [".", "#"]:
                    break
                possible_directions = CONNECTIONS[grid[next_position[1]][next_position[0]]]
                flipped_direction = DIRECTION_FLIPS[next_direction]
                next_direction = possible_directions[0] if possible_directions[0] != flipped_direction else possible_directions[1]
                next_position = (next_position[0] + RELATIVE_POSITION[next_direction][0], next_position[1] + RELATIVE_POSITION[next_direction][1])
                loop_size += 1
                if next_position in visited_positions:
                    return loop_size

            # Try the other direction
            next_direction = CONNECTIONS[grid[y][x]][1]
            next_position = (x + RELATIVE_POSITION[next_direction][0], y + RELATIVE_POSITION[next_direction][1])
            loop_size = 1
            while True:
                visited_positions.add(next_position)
                #print(next_position)
                if grid[next_position[1]][next_position[0]] in [".", "#"]:
                    break
                possible_directions = CONNECTIONS[grid[next_position[1]][next_position[0]]]
                flipped_direction = DIRECTION_FLIPS[next_direction]
                next_direction = possible_directions[0] if possible_directions[0] != flipped_direction else possible_directions[1]
                next_position = (next_position[0] + RELATIVE_POSITION[next_direction][0], next_position[1] + RELATIVE_POSITION[next_direction][1])
                loop_size += 1
                if next_position in visited_positions:
                    return loop_size
                
    return None

def get_max_loop_size(grid):
    max_loop_size = 0
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            if grid[y][x] == "#":
                continue
            max_loop_size += 1
    return max_loop_size

def solve_grid(grid, max_loop_size = None):
    if max_loop_size is None:
        max_loop_size = get_max_loop_size(grid)
    cleaned_grid, impossible, number_of_possible_traces = clean_grid(grid)
    loop_size = detect_loops(cleaned_grid)
    #import pdb; pdb.set_trace()
    if loop_size is not None and loop_size < max_loop_size:
        return None
    if impossible:
        return None

    # if there are no more cells with multiple possibilities, return the completed grid
    if number_of_possible_traces == {}:
        return cleaned_grid

    # Find a cell with the fewest possible traces and try each one
    min_possibilities = min(number_of_possible_traces.values())
    for cell, possibilities in number_of_possible_traces.items():
        if possibilities == min_possibilities:
            for trace in get_possible_traces(cleaned_grid, cell):
                new_grid = [row[:] for row in cleaned_grid]
                new_grid[cell[1]][cell[0]] = trace
                solved = solve_grid(new_grid, max_loop_size)
                if solved is not None:
                    return solved
            return None

    return cleaned_grid

if __name__ == "__main__":
    test_grid = load_grid("test_input.txt")
    test_cleaned_grid = clean_grid(test_grid)
    test_cleaned_grid, _, _ = clean_grid(test_grid)
    total_time_test_1 = time_grid(test_cleaned_grid)
    #print("Total time for test case 1:", total_time_test_1)
    assert total_time_test_1 == 290521

    test_grid_2 = load_grid("test_input_2.txt")
    total_time_test_2 = time_grid(test_grid_2)
    assert total_time_test_2 == 50104

    test_grid_3 = load_grid("test_input_3.txt")
    test_3_cleaned_grid, _, _ = clean_grid(test_grid_3)
    total_time_test_3 = time_grid(test_3_cleaned_grid)
    assert total_time_test_3 == 1853455

    grid = load_grid("input.txt")
    cleaned_grid, _, _ = clean_grid(grid)
    total_time = time_grid(cleaned_grid)
    print("Total time for input:", total_time)

    test_solved_grid = solve_grid(test_grid)
    test_total_time_solved_1 = time_grid(test_solved_grid)
    assert test_total_time_solved_1 == 662985

    test_solved_grid_3 = solve_grid(test_grid_3)
    test_total_time_solved_3 = time_grid(test_solved_grid_3)
    assert test_total_time_solved_3 == 2663193

    solved_grid = solve_grid(grid)
    total_time_solved = time_grid(solved_grid)
    print("Total time for solved input:", total_time_solved)