import re
import sympy as sp

def load_input(file_path):
    with open(file_path, 'r') as f:
        lines =[line.strip() for line in f]

    instructions = []
    points = set()
    for line in lines:
        matched = False
        #Check for coordinate
        coordinate_match = re.match(r'(\S+) is at (\d+),(\d+)', line)
        if coordinate_match:
            point = coordinate_match.group(1)
            x = int(coordinate_match.group(2))
            y = int(coordinate_match.group(3))
            instructions.append({'type': 'coordinate', 'point 1': point, 'x': x, 'y': y})
            points.add(point)   
            matched = True
            continue

        # Check for offset
        offset_match = re.match(r'(\S+) is ([+-]\d+),([+-]\d+) from (\S+)', line)
        if offset_match:
            point_1 = offset_match.group(1)
            x_offset = int(offset_match.group(2))
            y_offset = int(offset_match.group(3))
            point_2 = offset_match.group(4)
            instructions.append({'type': 'offset', 'point 1': point_1, 'x': x_offset, 'y': y_offset, 'point 2': point_2})
            points.add(point_1)
            points.add(point_2)
            matched = True
            continue

        # Check for between
        between_match = re.match(r'(\S+) is between (\S+) and (\S+)', line)
        if between_match:
            point_1 = between_match.group(1)
            point_2 = between_match.group(2)
            point_3 = between_match.group(3)
            instructions.append({'type': 'between', 'point 1': point_1, 'point 2': point_2, 'point 3': point_3})
            points.add(point_1)
            points.add(point_2)
            points.add(point_3)
            matched = True
            continue

        if not matched:
            raise Exception(f"Unrecognized instruction: {line}")

    num_points = len(points)
    points_map = {}
    points_so_far = 0
    for point in points:
        points_map[point] = points_so_far
        points_so_far += 1

    instructions_matrix_x = []
    instructions_matrix_y = []
    for instruction in instructions:
        if instruction['type'] == 'coordinate':
            row_x = [0] * (num_points + 1)
            row_x[points_map[instruction['point 1']]] = 1
            row_x[num_points] = instruction['x']
            instructions_matrix_x.append(row_x)

            row_y = [0] * (num_points + 1)
            row_y[points_map[instruction['point 1']]] = 1
            row_y[num_points] = instruction['y']
            instructions_matrix_y.append(row_y)
        elif instruction['type'] == 'offset':
            row_x = [0] * (num_points + 1)
            row_x[num_points] = instruction['x']
            row_x[points_map[instruction['point 1']]] = 1
            row_x[points_map[instruction['point 2']]] = -1
            instructions_matrix_x.append(row_x)

            row_y = [0] * (num_points + 1)
            row_y[num_points] = instruction['y']
            row_y[points_map[instruction['point 1']]] = 1
            row_y[points_map[instruction['point 2']]] = -1
            instructions_matrix_y.append(row_y)
            
        elif instruction['type'] == 'between':
            row = [0] * (num_points + 1)
            row[points_map[instruction['point 1']]] = 2
            row[points_map[instruction['point 2']]] = -1
            row[points_map[instruction['point 3']]] = -1
            instructions_matrix_x.append(row)
            instructions_matrix_y.append(row)

    return instructions, sp.Matrix(instructions_matrix_x), sp.Matrix(instructions_matrix_y) , points_map


def find_all_coordinates(instructions):
    coordinates = {}
    previous_unsolved_count = None
    while True:
        unsolved_instructions = []
        for instruction in instructions:
            solved = False
            if instruction['type'] == 'coordinate':
                coordinates[instruction['point 1']] = (instruction['x'], instruction['y'])
                solved = True
            
            elif instruction['type'] == 'offset':
                if instruction['point 2'] in coordinates:
                    x2, y2 = coordinates[instruction['point 2']]
                    coordinates[instruction['point 1']] = (x2 + instruction['x'], y2 + instruction['y'])
                    solved = True
                if instruction['point 1'] in coordinates:
                    x1, y1 = coordinates[instruction['point 1']]
                    coordinates[instruction['point 2']] = (x1 - instruction['x'], y1 - instruction['y'])
                    solved = True

            elif instruction['type'] == 'between':
                if instruction['point 2'] in coordinates and instruction['point 3'] in coordinates:
                    x2, y2 = coordinates[instruction['point 2']]
                    x3, y3 = coordinates[instruction['point 3']]
                    coordinates[instruction['point 1']] = ((x2 + x3) // 2, (y2 + y3) // 2)
                    solved = True
                if instruction['point 1'] in coordinates and instruction['point 3'] in coordinates:
                    x1, y1 = coordinates[instruction['point 1']]
                    x3, y3 = coordinates[instruction['point 3']]
                    coordinates[instruction['point 2']] = (x1*2 - x3, y1*2 - y3)
                    solved = True
                if instruction['point 1'] in coordinates and instruction['point 2'] in coordinates:
                    x1, y1 = coordinates[instruction['point 1']]
                    x2, y2 = coordinates[instruction['point 2']]
                    coordinates[instruction['point 3']] = (x1*2 - x2, y1*2 - y2)
                    solved = True
            if not solved:
                unsolved_instructions.append(instruction)
        if not unsolved_instructions:
            break
        if previous_unsolved_count == len(unsolved_instructions):
            break
        previous_unsolved_count = len(unsolved_instructions)
        instructions = unsolved_instructions

    return coordinates

def find_coordinates_from_matrix(instructions_matrix_x, instructions_matrix_y, points_map):
    rref_matrix_x, _ = instructions_matrix_x.rref()
    rref_matrix_y, _ = instructions_matrix_y.rref()

    reverse_points_map = {v: k for k, v in points_map.items()}
    num_points = len(points_map)
    coordinates = {}

    for i in range(rref_matrix_x.rows):
        row = rref_matrix_x.row(i)
        for j in range(rref_matrix_x.cols):
            if row[j] == 1:
                point_name = reverse_points_map[j]
                coordinates[point_name] = (row[num_points], None)

    for i in range(rref_matrix_y.rows):
            row = rref_matrix_y.row(i)
            for j in range(rref_matrix_y.cols):
                if row[j] == 1:
                    point_name = reverse_points_map[j]
                    coordinates[point_name] = (coordinates[point_name][0], row[num_points])


    return coordinates

if __name__ == "__main__":
    test_instructions, test_instructions_matrix_x, test_instructions_matrix_y, test_points_map = load_input("test_input.txt")
    test_coordinates = find_all_coordinates(test_instructions)
    test_coordinates_from_matrix = find_coordinates_from_matrix(test_instructions_matrix_x, test_instructions_matrix_y, test_points_map)
    assert test_coordinates["SHOVEL"] == (10185,13797)
    # import pdb; pdb.set_trace()
    assert test_coordinates_from_matrix["SHOVEL"] == (10185,13797)

    instructions, instructions_matrix_x, instructions_matrix_y, points_map = load_input("input.txt")
    coordinates = find_all_coordinates(instructions)
    coordinates_from_matrix = find_coordinates_from_matrix(instructions_matrix_x, instructions_matrix_y, points_map)
    print(coordinates["SHOVEL"])
    assert coordinates["SHOVEL"] == (13254,10308)
    assert coordinates_from_matrix["SHOVEL"] == (13254,10308)
    print(coordinates_from_matrix["X"])