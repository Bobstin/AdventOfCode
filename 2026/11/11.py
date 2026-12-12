import re
from tqdm import tqdm

def load_input(file_path):
    with open(file_path, "r") as f:
        lines = f.read().splitlines()

    commands = []
    for line in lines:
        match_1 = re.match(r'acc = acc \+ (-?\d+)$', line)
        if match_1:
            new_command = {"addend": int(match_1.group(1)), "sign": 1, "condition": None, "condition_compare": None}
            commands.append(new_command)
            continue

        match_2 = re.match(r'acc = (-?\d+) - acc$', line)
        if match_2:
            new_command = {"addend": int(match_2.group(1)), "sign": -1, "condition": None, "condition_compare": None}
            commands.append(new_command)
            continue

        match_3 = re.match(r'acc = acc \+ (-?\d+) if acc ([<>]) (-?\d+)', line)
        if match_3:
            new_command = {"addend": int(match_3.group(1)), "sign": 1, "condition": match_3.group(2), "condition_compare": int(match_3.group(3))}
            commands.append(new_command)
            continue
        
        match_4 = re.match(r'acc = (-?\d+) - acc if acc ([<>]) (-?\d+)', line)
        if match_4:
            new_command = {"addend": int(match_4.group(1)), "sign": -1, "condition": match_4.group(2), "condition_compare": int(match_4.group(3))}
            commands.append(new_command)
            continue
        
        raise ValueError(f"Unrecognized command: {line}")
        
    return commands

def apply_command(acc, command):
    if command["condition"] is not None:
        if command["condition"] == "<" and not (acc < command["condition_compare"]):
            return acc
        if command["condition"] == ">" and not (acc > command["condition_compare"]):
            return acc
    if command["sign"] == 1:
        acc = acc + command["addend"]
    else:
        acc = command["addend"] - acc
    
    return acc


def reverse_command(command, acc):
    possible_inputs = []

    # Pass throughs
    if command["condition"] == "<" and acc >= command["condition_compare"]:
        possible_inputs.append(acc)

    elif command["condition"] == ">" and acc <= command["condition_compare"]:
        possible_inputs.append(acc)

    # Calculate the reverse operation
    if command["sign"] == 1:
        reversed_acc = acc - command["addend"]
    else:
        reversed_acc = command["addend"] - acc

    # Check if reversed value satisfies the condition
    if command["condition"] is None:
        possible_inputs.append(reversed_acc)

    elif command["condition"] == "<" and reversed_acc < command["condition_compare"]:
        possible_inputs.append(reversed_acc)

    elif command["condition"] == ">" and reversed_acc > command["condition_compare"]:
        possible_inputs.append(reversed_acc)
    
    return possible_inputs



def apply_commands(start, commands):
    acc = start
    for command in commands:
        acc = apply_command(acc, command)
    return acc

def find_solutions(end, commands):
    commands = list(reversed(commands))
    current_positions = {end}
    # pbar = tqdm(total=len(commands))
    for command in commands:
        new_positions = set()
        for position in current_positions:
            new_positions.update(set(reverse_command(command, position)))
        current_positions = new_positions
        #print(sorted(current_positions))
        # pbar.update(1)
        # pbar.set_description(f"Current positions: {len(current_positions)}")
    return current_positions


def find_solutions_2(end, commands):
    commands = list(reversed(commands))
    current_positions = [[end, end]]
    pbar = tqdm(total=len(commands))
    for command in commands:
        #print(current_positions)

        # Split if necessary
        if command["condition"] is not None:
            applied_split_point = apply_command(command["condition_compare"] - 1, command) if command["condition"] == "<" else apply_command(command["condition_compare"] + 1, command)
            for split_point in [command["condition_compare"], applied_split_point]:
                new_positions = []
                for position in current_positions:
                    # Don't split singles
                    if position[0] == position[1]:
                        new_positions.append(position)
                        continue

                    if position[0] <= split_point and position[1] >= split_point:
                        new_positions.append([split_point, split_point])
                        if position[0] < split_point:
                            new_positions.append([position[0], split_point - 1])
                        if position[1] > split_point:
                            new_positions.append([split_point + 1, position[1]])
                    else:
                        new_positions.append(position)
                current_positions = new_positions

        # Apply reverse command
        new_positions = []
        for position in current_positions:
            reversed_start = reverse_command(command, position[0])
            reversed_end = reverse_command(command, position[1])
            if len(reversed_start) != len(reversed_end):
                import pdb; pdb.set_trace()
                raise ValueError("Mismatched lengths for reversed start and end positions; this should not be possible")
            for i, start in enumerate(reversed_start):
                if start <= reversed_end[i]:
                    new_positions.append([start, reversed_end[i]])
                else:
                    new_positions.append([reversed_end[i], start])
        current_positions = new_positions

        # Combine overlapping ranges
        # import pdb; pdb.set_trace()
        sorted_positions = sorted(current_positions, key=lambda x: x[0])
        new_positions = []
        i_to_skip = []
        for i in range(len(sorted_positions)):
            if i in i_to_skip:
                continue
            if i == len(sorted_positions) - 1:
                new_positions.append(sorted_positions[i])
                continue
            new_max = sorted_positions[i][1]
            for j in range(i + 1, len(sorted_positions)):
                if sorted_positions[i][1] >= sorted_positions[j][0] - 1:
                    i_to_skip.append(j)
                    new_max = max(new_max, sorted_positions[j][1])

                    if j == len(sorted_positions) - 1:
                        new_positions.append([sorted_positions[i][0], new_max])
                        break
                else:
                    new_positions.append([sorted_positions[i][0], new_max])
                    break
        sorted_positions = new_positions

        current_positions = new_positions
        pbar.update(1)
        pbar.set_description(f"Current positions: {len(current_positions)}")
    return current_positions

def count_solutions(positions):
    count = 0
    for start, end in positions:
        count += end - start + 1
    return count


if __name__ == "__main__":
    test_commands = load_input("test_input.txt")
    test_result = apply_commands(2026, test_commands)
    assert test_result == 3545

    test_solutions = find_solutions(2026, test_commands)
    assert len(test_solutions) == 40

    test_solutions_2 = find_solutions_2(2026, test_commands)
    assert count_solutions(test_solutions_2) == 40
    #print(test_solutions_2)

    commands = load_input("input.txt")
    result = apply_commands(2026, commands)
    #print(result)
    #solutions = find_solutions(2026, commands)
    #print(len(solutions))
    solutions_count = count_solutions(find_solutions_2(2026, commands))
    print(solutions_count)