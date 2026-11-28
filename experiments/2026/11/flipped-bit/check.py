"""Run with Python 3. One-based position labels, written left to right."""
from functools import reduce
from operator import xor


def syndrome(word):
    return reduce(xor, (pos for pos, bit in enumerate(word, 1) if bit), 0)


def encode(data):
    word = [0, 0, data[0], 0, data[1], data[2], data[3]]
    address = syndrome(word)
    for mask in (1, 2, 4):
        word[mask - 1] = int(bool(address & mask))
    return word


def flip(word, position):
    noisy = word.copy()
    noisy[position - 1] ^= 1
    return noisy


if __name__ == "__main__":
    from itertools import product

    checked = 0
    for message in product((0, 1), repeat=4):
        sent = encode(message)
        assert syndrome(sent) == 0
        for pos in range(1, 8):
            received = flip(sent, pos)
            found = syndrome(received)
            assert found == pos and flip(received, found) == sent
            checked += 1
    print(f"Recovered all {checked} single-bit errors across 16 messages.")
    sent = encode([1, 0, 1, 1])
    damaged = flip(flip(sent, 3), 5)
    print(f"Flips at 3 and 5 impersonate a single error at {syndrome(damaged)}.")
