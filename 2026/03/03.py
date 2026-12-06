TEST_RESULTS = [1, 1, 1, 1, 2, 2, 2, 2, 5, 30]
TEST_RESULTS_2 = [1, 1, 1, 1, 6, 6, 5, 196]

def load_input(file_path):
    with open(file_path, 'r') as f:
        lines = [line.strip() for line in f.readlines()]
    result = {}
    current_row = 0
    for line in lines:
        result[current_row] = {}
        for col, char in enumerate(line):
            result[current_row][col] = 1 if char == '#' else 0
        current_row += 1
    return result, current_row, len(lines[0])

def find_squares(input, rows, cols):
    squares = 0
    for row in range(rows - 1):
        for col in range(cols - 1):
            if not input[row][col]:
                continue
            for delta in range(1, min(rows - row, cols - col)):
                if input[row + delta][col] and input[row][col + delta] and input[row + delta][col + delta]:
                    squares += 1
    return squares

def find_squares_rotated(input, rows, cols, debug=False):
    squares = set()
    for row in range(rows - 1):
        for col in range(cols - 1):
            if not input[row][col]:
                continue
            for delta_x in range(0, cols - col):
                for delta_y in range(0, rows - row):
                    if delta_x == 0 and delta_y == 0:
                        continue
                    #import pdb; pdb.set_trace()
                    #print("b", delta_x, delta_y, debug)
                    try:
                        if input[row + delta_y][col + delta_x] and input[row + delta_x][col - delta_y] and input[row + delta_x + delta_y][col + delta_x - delta_y]:
                            square_coords = tuple(sorted(((row, col), (row + delta_y, col + delta_x), (row + delta_x, col - delta_y), (row + delta_x + delta_y, col + delta_x - delta_y)), key=lambda x: (x[0], x[1])))
                            squares.add(square_coords)
                            if debug:
                                coords = f"({row},{col}), ({row + delta_y},{col + delta_x}), ({row + delta_x},{col - delta_y}), ({row + delta_x + delta_y},{col + delta_x - delta_y})"
                                print("Found square at", coords)
                                for r in range(rows):
                                    line = ""
                                    for c in range(cols):
                                        if (r == row and c == col) or (r == row + delta_y and c == col + delta_x) or (r == row + delta_x and c == col - delta_y) or (r == row + delta_x + delta_y and c == col + delta_x - delta_y):
                                            line += "#"
                                        else:
                                            line += "x" if input[r][c] else "."
                                    print(line)
                    except KeyError:
                        pass
    return len(squares)

if __name__ == "__main__":
    print("Running tests for part 1")
    for test_num in range(len(TEST_RESULTS)):
        test_input = load_input(f"test_input_part_1/test_input_{test_num + 1}.txt")
        test_result = find_squares(*test_input)
        print(f"Test {test_num + 1} result: {test_result}", "Expected:", TEST_RESULTS[test_num])
        assert test_result == TEST_RESULTS[test_num]

    print("\nRunning tests for part 2")
    for test_num in range(len(TEST_RESULTS_2)):
        test_input = load_input(f"test_input_part_2/test_input_{test_num + 1}.txt")
        test_result = find_squares_rotated(*test_input)
        print(f"Test {test_num + 1} result: {test_result}", "Expected:", TEST_RESULTS_2[test_num])
        try:
            assert test_result == TEST_RESULTS_2[test_num]
        except AssertionError:
            find_squares_rotated(*test_input, debug=True)
            raise AssertionError(f"Test {test_num + 1} failed.")

    print("All tests passed.")
    input = load_input("input.txt")
    result = find_squares(*input)
    print("Result for input.txt:", result)
    result_rotated = find_squares_rotated(*input)
    print("Result for input.txt (rotated):", result_rotated)
