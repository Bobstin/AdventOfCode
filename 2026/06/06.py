import re

TEST_KNOWN_COORDS = [(11,20), (10,22), (12,20)]
TEST_TARGET_LIGHT = 7
KNOWN_COORDS = [(47, 30), (29, 59), (56, 35)]
TARGET_LIGHT = 2026

def load_input(file_path: str):
    connections = set()
    with open(file_path) as f:
        lines =[line.strip() for line in f]
    for line in lines:
        numbers = [int(match) for match in re.findall(r"\d+", line)]
        primary = numbers[0]
        for secondary in numbers[1:]:
            if primary < secondary:
                connections.add((primary, secondary))
            else:
                connections.add((secondary, primary))
    return connections

def find_border(connections, top=None, left=None, prior_border_connections=None, corner_number=None):
    num_connections = {}
    for connection in connections:
        if connection[0] not in num_connections:
            num_connections[connection[0]] = 0
        if connection[1] not in num_connections:
            num_connections[connection[1]] = 0
        num_connections[connection[0]] += 1
        num_connections[connection[1]] += 1

    border = [light for light, count in num_connections.items() if count < 4]
    corners = [light for light, count in num_connections.items() if count == 2]
    if top is not None and left is not None:
        ordered_border = [find_next_corner(prior_border_connections, border, top, left)]
    else:
        ordered_border = [corners[corner_number]]
    while len(ordered_border) < len(border):
        for connection in connections:
            if ordered_border[-1] == connection[0] and connection[1] not in ordered_border and connection[1] in border:
                ordered_border.append(connection[1])
            elif ordered_border[-1] == connection[1] and connection[0] not in ordered_border and connection[0] in border:
                ordered_border.append(connection[0])

    return ordered_border

def find_next_corner(prior_border_connections, border, top, left):
    for candidate in border:
        left_required_connection = (left, candidate) if left < candidate else (candidate, left)
        top_required_connection = (top, candidate) if top < candidate else (candidate, top)
        if left_required_connection in prior_border_connections and top_required_connection in prior_border_connections:
            # print(f"Found next corner: {candidate} with top {top} and left {left}")
            return candidate

def find_center(connections):
    while True:
        border = find_border(connections, corner_number=0)
        # print(border)
        if len(border) == 8:
            lights = set()
            for connection in connections:
                lights.add(connection[0])
                lights.add(connection[1])
            return list(lights - set(border))[0]
        border_connections = [connection for connection in connections if connection[0] in border or connection[1] in border]
        connections = [connection for connection in connections if connection not in border_connections]

def build_grids(connections):
    grids = []
    for corner_number in range(4):
        grid, light_positions = build_grid(connections, corner_number)
        grid_size = len(grid)

        x_reflect = {light: (-x + grid_size - 1, y) for light, (x, y) in light_positions.items()}
        y_reflect = {light: (x, -y + grid_size - 1) for light, (x, y) in light_positions.items()}
        xy_reflect = {light: (-x + grid_size - 1, -y + grid_size - 1) for light, (x, y) in light_positions.items()}
        grids.append(light_positions)
        grids.append(x_reflect)
        grids.append(y_reflect)
        grids.append(xy_reflect)
        
    return grids

def build_grid(connections, corner_number):
    border = find_border(connections, corner_number=corner_number)
    grid_size = int((len(border)-4)/4+2)
    grid = [[None for _ in range(grid_size)] for _ in range(grid_size)]
    light_positions = {}
    current_size = grid_size
    top = None
    left = None
    border_connections = None
    while True:
        border = find_border(connections, top, left, border_connections, corner_number)
        border_connections = [connection for connection in connections if connection[0] in border or connection[1] in border]
        edge_positions = generate_edge_positions(current_size)
        offset = (grid_size - current_size) // 2
        for index, light in enumerate(border):
            grid[edge_positions[index][0] + offset][edge_positions[index][1] + offset] = light
            light_positions[light] = (edge_positions[index][1] + offset, edge_positions[index][0] + offset)
        
        top = border[1]
        left = border[-1]
        #print(border, top, left)
        # print(len(border), current_size)
        if len(border) == 8:
            lights = set()
            for connection in connections:
                lights.add(connection[0])
                lights.add(connection[1])
            grid[offset + 1][offset + 1] = list(lights - set(border))[0]
            light_positions[list(lights - set(border))[0]] = (offset + 1, offset + 1)
            return grid, light_positions
        current_size -= 2
        connections = [connection for connection in connections if connection not in border_connections]

def generate_edge_positions(grid_size):
    positions = []
    for i in range(grid_size):
        positions.append((i, 0))
    for i in range(1, grid_size):
        positions.append((grid_size - 1, i))
    for i in range(1, grid_size):
        positions.append((grid_size - i - 1, grid_size - 1))
    for i in range(1, grid_size - 1):
        positions.append((0, grid_size - i - 1))
    return positions

def print_grid(light_positions):
    if not light_positions:
        return
    max_x = max(pos[0] for pos in light_positions.values())
    max_y = max(pos[1] for pos in light_positions.values())
    grid = [[None for _ in range(max_x + 1)] for _ in range(max_y + 1)]
    for light, (x, y) in light_positions.items():
        grid[y][x] = light
    for row in grid:
        print(" ".join(str(cell) if cell is not None else "." for cell in row))

def adjust_coordinates(light_positions, known_1, known_2, known_3):
    for light_position in light_positions:
        known_1_grid = light_position[1]
        known_2_grid = light_position[2]
        known_3_grid = light_position[3]

        offset_x = known_1[0] - known_1_grid[0]
        offset_y = known_1[1] - known_1_grid[1]

        if known_2_grid[0] + offset_x == known_2[0] and known_2_grid[1] + offset_y == known_2[1] and known_3_grid[0] + offset_x == known_3[0] and known_3_grid[1] + offset_y == known_3[1]:
            new_grid = {light: (pos[0] + offset_x, pos[1] + offset_y) for light, pos in light_position.items()}
            return new_grid

if __name__ == "__main__":
    test_connections = load_input("test_input.txt")
    test_center_light = find_center(test_connections)
    assert test_center_light == 6

    connections = load_input("input.txt")
    center_light = find_center(connections)
    print(center_light)

    test_grids = build_grids(test_connections)
    test_adjusted_grid = adjust_coordinates(test_grids, TEST_KNOWN_COORDS[0], TEST_KNOWN_COORDS[1], TEST_KNOWN_COORDS[2])
    assert test_adjusted_grid[TEST_TARGET_LIGHT] == (12,22)

    grids = build_grids(connections)
    adjusted_grid = adjust_coordinates(grids, KNOWN_COORDS[0], KNOWN_COORDS[1], KNOWN_COORDS[2])
    print(adjusted_grid[TARGET_LIGHT])
