def load_input(filename):
    with open(filename, "r") as f:
        lines = f.readlines()
        lines = [int(line.strip()) for line in lines]
        return lines

def score(numbers):
    freq = {}
    for number in numbers:
        if number not in freq:
            freq[number] = 0
        freq[number] += 1

    freq_sorted = sorted(freq.items(), key=lambda item: item[1], reverse=True)
    most_result = freq_sorted[0][0] * freq_sorted[1][0] * freq_sorted[2][0]
    least_result = freq_sorted[-1][0] * freq_sorted[-2][0] * freq_sorted[-3][0]
    return most_result, least_result


if __name__ == "__main__":
    test_input = load_input("test_input.txt")
    test_most, test_least = score(test_input)
    assert test_most == 186276
    assert test_least == 193050
    puzzle_input = load_input("input.txt")
    puzzle_most, puzzle_least = score(puzzle_input)
    print(puzzle_most, puzzle_least)