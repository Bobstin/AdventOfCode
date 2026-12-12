import heapq

OFFSETS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1)
}

def load_input(file_path):
    with open(file_path, "r") as f:
        lines = [line.strip() for line in f.readlines()]
    grids = []
    robots = []
    safes = []
    current_grid = []
    current_robots = []
    current_safes = []
    row = 0
    for line in lines:
        if line == "":
            grids.append(current_grid)
            robots.append(current_robots)
            safes.append(current_safes)
            current_grid = []
            current_robots = []
            current_safes = []
            row = 0
        else:
            for col, char in enumerate(line):
                if char == "@":
                    current_robots.append((row, col))
                elif char == "S":
                    current_safes.append((row, col))
            current_grid.append(line.replace("@", ".").replace("S", "."))
            row += 1
    
    grids.append(current_grid)
    robots.append(current_robots)
    safes.append(current_safes)
    return grids, robots, safes


def allowed_moves(grid):
    moves = {}
    rows = len(grid)
    cols = len(grid[0])

    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == ".":
                moves[(row, col)] = []
                for direction, (offset_row, offset_col) in OFFSETS.items():
                    new_row, new_col = row + offset_row, col + offset_col
                    if 0 <= new_row < rows and 0 <= new_col < cols and grid[new_row][new_col] == ".":
                        moves[(row, col)].append(direction)
    return moves

def find_path(allowed_moves, start, goal):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)
        if current == goal:
            return g_score[current]

        allowed = allowed_moves[current]
        for direction in allowed:
            offset_row, offset_col = OFFSETS[direction]
            neighbor = (current[0] + offset_row, current[1] + offset_col)
            tentative_g_score = g_score[current] + 1
            if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score = tentative_g_score + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score, neighbor))

    return None

def find_path_broadcast(allowed_moves, start, goal):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)
        if current == goal:
            return g_score[current]

        allowed = set()
        for position in current:
            allowed.update(allowed_moves[position])

        for direction in allowed:
            offset_row, offset_col = OFFSETS[direction]
            neighbor_positions = []
            for position in current:
                if direction in allowed_moves[position]:
                    neighbor_positions.append((position[0] + offset_row, position[1] + offset_col))
                else:
                    neighbor_positions.append(position)
            neighbor = tuple(neighbor_positions)

            tentative_g_score = g_score[current] + 1
            if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score = tentative_g_score + heuristic_broadcast(neighbor, goal)
                heapq.heappush(open_set, (f_score, neighbor))

    return None

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def heuristic_broadcast(a, b):
    return max(abs(a[i][0] - b[i][0]) + abs(a[i][1] - b[i][1]) for i in range(len(a)))

def score_grids(grids, robots, safes):
    total_score = 1
    for i, grid in enumerate(grids):
        grid_score = 0
        allowed = allowed_moves(grid)
        for j, robot in enumerate(robots[i]):
            safe = safes[i][j]
            path_length = find_path(allowed, robot, safe)
            grid_score += path_length
            # print(i, j, path_length)
            if path_length is None:
                raise ValueError(f"No path found from robot at {robot} to safe at {safe}")
        total_score *= grid_score
    return total_score

def score_grids_broadcast(grids, robots, safes):
    total_score = 1
    for i, grid in enumerate(grids):
        allowed = allowed_moves(grid)
        path_length = find_path_broadcast(allowed, tuple(robots[i]), tuple(safes[i]))
        if path_length is None:
            raise ValueError(f"No path found for broadcast from robots at {robots} to safes at {safes}")
        total_score *= path_length
        print(f"Grid {i} broadcast path length: {path_length}")
    return total_score

if __name__ == "__main__":
    test_grids, test_robots, test_safes = load_input("test_input.txt")
    test_score = score_grids(test_grids, test_robots, test_safes)
    assert test_score == 48384

    test_score_broadcast = score_grids_broadcast(test_grids, test_robots, test_safes)
    print("Test broadcast score:", test_score_broadcast)

    grids, robots, safes = load_input("input.txt")
    score = score_grids(grids, robots, safes)
    print("Score:", score)

    score_broadcast = score_grids_broadcast(grids, robots, safes)
    print("Broadcast score:", score_broadcast)
    