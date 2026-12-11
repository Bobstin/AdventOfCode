import argparse
import csv
from random import seed

TEST_SEED = "abcde"
TEST_START = 60
TEST_START_2 = 100000000000000 + TEST_START
TEST_LEN = 8

SEED = "nvwdmbkh"
START = 1240
START_2 = 100000000000000 + START
LENGTH = 16

def generate_password(seed, start, length):
        steps = 1
        while True:
            string_to_add = seed[steps - 1 : (2 * steps) - 1]
            seed += string_to_add[::-1]
            steps += 1

            if len(seed) >= start + length:
                return seed[start-1:start + length-1]

def get_letter_recursive(seed, position):
    if position <= len(seed) - 1:
        return seed[position]
    step_ = 0
    start_position = 0
    end_position = len(seed) - 1

    # Find out which step contains the desired position
    while end_position < position:
         step_ += 1
         start_position = end_position + 1
         end_position = step_*(step_ + 1) // 2 + len(seed) - 1
         
    pull_from_start = step_ - 1
    pull_from_end = 2 * (step_ - 1)
    position_in_step = position - start_position
    previous_position = pull_from_end - position_in_step
    #print(previous_position)
    #import pdb; pdb.set_trace()
    return get_letter_recursive(seed, previous_position)

def generate_password_recursive(seed, start, length):
    return "".join(get_letter_recursive(seed, start + i - 1) for i in range(length))

    

         
    
     


if __name__ == "__main__":
    test_pw = generate_password(TEST_SEED, TEST_START, TEST_LEN)
    assert test_pw == "dceacbed"
    print(generate_password(SEED, START, LENGTH))

    test_pw_recursive = generate_password_recursive(TEST_SEED, TEST_START, TEST_LEN)
    assert test_pw == "dceacbed"
    input_pw = generate_password_recursive(SEED, START, LENGTH)
    print(input_pw)

    test_pw_recursive_2 = generate_password_recursive(TEST_SEED, TEST_START_2, TEST_LEN)
    assert test_pw_recursive_2 == "edebcaac"

    input_pw_2 = generate_password_recursive(SEED, START_2, LENGTH)
    print(input_pw_2)
