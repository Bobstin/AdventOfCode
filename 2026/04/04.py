import itertools

def load_input(file_path):
    with open(file_path, 'r') as f:
        lines = [line.strip() for line in f.readlines()]
    return lines

def generate_barcode(line):
    test_len = 1
    while True:
        unique_colors = {p: set() for p in range(test_len)}
        for i, char in enumerate(line):
            if char != '?':
                unique_colors[i % test_len].add(char)

        max_unique = max(len(colors) for colors in unique_colors.values())
        if max_unique <= 1:
            return test_len
        
        test_len += 1

        if test_len > len(line):
            raise ValueError("No valid barcode length found")

def score(lines):
    return sum(generate_barcode(line) for line in lines)

if __name__ == "__main__":
    # Part 1
    test_input = load_input("test_input.txt")
    assert score(test_input) == 16
    input_lines = load_input("input.txt")
    print(score(input_lines))

    # Part 2
    test_input_2 = "".join(load_input("test_input_2.txt"))
    assert generate_barcode(test_input_2) == 16
    print(generate_barcode("".join(input_lines)))


    