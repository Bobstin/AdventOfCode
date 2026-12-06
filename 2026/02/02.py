POSITIONS = {
    "r": 1,
    "o": 2,
    "y": 3,
    "g": 4,
    "b": 5,
    "v": 6
}

def load_input(file_path):
    with open(file_path, "r") as f:
        return f.read().strip()

def traverse(path):
    previous_location = 'r'
    total_distance = 0
    for location in path:
        if location == previous_location:
            distance = 6
        else: 
            distance = (POSITIONS[location] - POSITIONS[previous_location]) % 6
        total_distance += distance
        # print(f"Moved from {previous_location} to {location}, distance: {distance}, total_distance: {total_distance}")
        previous_location = location
    return total_distance

def max_distance(path):
    unique_locations = list(set(path))

    current_location = 'r'
    total_distance = 0
    while len(unique_locations) >= 1:
        distances = {}
        for location in unique_locations:
            if location == current_location:
                distances[location] = 6
            else:
                distances[location] = (POSITIONS[location] - POSITIONS[current_location]) % 6
        #print(distances)
        next_location = max(distances, key=distances.get)
        unique_locations.remove(next_location)
        total_distance += distances[next_location]
        total_distance += (path.count(next_location) - 1) * 6
        #print(f"Moved to {next_location}, distance: {distances[next_location]}, number of occurrences: {path.count(next_location)}, total_distance: {total_distance}")
        current_location = next_location
    return total_distance


if __name__ == "__main__":
    test_1 = load_input("test_input_1.txt")
    print(f"{test_1}: {traverse(test_1)}")
    test_2 = load_input("test_input_2.txt")
    print(f"{test_2}: {traverse(test_2)}")
    test_3 = load_input("test_input_3.txt")
    print(f"{test_3}: {traverse(test_3)}")
    test_4 = load_input("test_input_4.txt")
    print(f"{test_4}: {traverse(test_4)}")



    input_data = load_input("input.txt")
    print(f"Puzzle input: {traverse(input_data)}")

    print(max_distance("rybryb"))
    print(max_distance(input_data))