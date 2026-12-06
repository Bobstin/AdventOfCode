import re

def append(display: int, value_1:int, value_2:int):
    return(int(str(display) + str(value_1)))

def mult(display: int, value_1:int, value_2:int):
    return display * value_1

def div(display: int, value_1:int, value_2:int):
    return display // value_1

def replace(display: int, value_1:int, value_2:int):
    return int(str(display).replace(str(value_1), str(value_2)))

def octal(display: int, value_1:int, value_2:int):
    return int(oct(display)[2:])

def backspace(display: int, value_1:int, value_2:int):
    if display == 0 or len(str(display)) == 1:
        return 0
    else:
        return int(str(display)[:-1])

def load_input(file_path: str):
    raw_line = open(file_path).read().strip()
    buttons = []

    # append matches
    matches = list(re.finditer(r"\[(\d+)\]", raw_line))
    for match in matches:
        buttons.append((append, int(match.group(1)), 0))

    # mult matches
    matches = list(re.finditer(r"\[\*(\d+)\]", raw_line))
    for match in matches:
        buttons.append((mult, int(match.group(1)), 0))

    # div matches
    matches = list(re.finditer(r"\[/(\d+)\]", raw_line))
    for match in matches:
        buttons.append((div, int(match.group(1)), 0))

    # replace matches
    matches = list(re.finditer(r"\[(\d+)->(\d+)\]", raw_line))
    for match in matches:
        buttons.append((replace, int(match.group(1)), int(match.group(2))))

    # octal matches
    matches = list(re.finditer(r"\[oct\]", raw_line))
    for match in matches:
        buttons.append((octal, 0, 0))
    
    # bksp matches
    matches = list(re.finditer(r"\[bksp\]", raw_line))
    for match in matches:
        buttons.append((backspace, 0, 0))

    return buttons

def press_buttons(inputs, buttons):
    outputs = set()
    for input_value in inputs:
        for func, value_1, value_2 in buttons:
            output = func(input_value, value_1, value_2)
            if output < 10000:
                outputs.add(output)
    return outputs

def press_multiple_times(buttons, times):   
    inputs = [0]
    for _ in range(times):
        inputs = press_buttons(inputs, buttons)
        # print(inputs)
    return inputs

def press_until_all_values(buttons):
    inputs = [0]
    seen = set()
    while True:
        inputs = press_buttons(inputs, buttons)
        if inputs.issubset(seen):
            break
        seen.update(inputs)
    return inputs



if __name__ == "__main__":
    test_buttons = load_input("test_input.txt")
    test_result = press_multiple_times(test_buttons, 3)
    test_all_values = press_until_all_values(test_buttons)
    assert sum(test_result) == 4268
    assert sum(test_all_values) == 35332647

    buttons = load_input("input.txt")
    result = press_multiple_times(buttons, 3)
    print(sum(result))
    all_values = press_until_all_values(buttons)
    print(sum(all_values))

