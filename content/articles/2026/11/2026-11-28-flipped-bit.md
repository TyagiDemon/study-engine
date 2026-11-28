+++
id = "2026-11-28-flipped-bit"
title = "How do you find one flipped bit?"
date = 2026-11-28
category = "Information theory"
difficulty = "Intermediate"
tags = ["Error correction", "Parity", "Hamming codes"]
summary = "A receiver gets seven bits. One may be wrong. Three overlapping parity checks can point straight to the damaged bit, even when a check bit itself breaks."
cover = "parity-map.svg"
cover_alt = "A Venn diagram places bit 6 inside checks 2 and 4, outside check 1."
cover_caption = "Each circle is a check. Each position belongs to a unique combination."
+++

Imagine sending four switches’ worth of information down a wire. Somewhere along the wire a zero might become a one. When the message arrives, the sender is gone. What extra information could you send now so the receiver can repair the damage later?

You could send every bit three times and let the receiver take a majority vote on each group. That costs twelve transmissions. Richard Hamming worked out a way to do the job in seven. The trick is to give each possible mistake its own address.

## Give a mistake an address

Start with one extra switch. Set it so that the total number of ones in the block is even. A single flip changes the total by one, so the receiver can tell that something went wrong. This property is called *even parity*. It gives the receiver one yes-or-no answer. Every possible single-bit mistake produces the same “odd” answer.

Now turn the question around. Suppose the transmitted block contains seven bits. The receiver must distinguish eight possibilities: everything arrived intact, or exactly one of positions 1 through 7 changed. Three yes-or-no answers have eight possible outcomes. The count looks promising, but it leaves a design problem. Can we arrange three parity checks so that **each position produces a different pattern of failures**?

Number the bits from 1 to 7, left to right. Write each position number in binary. Use the three binary digits as instructions for deciding which checks cover that position. For instance, six is 110 in binary. Its fours digit and twos digit are set, so position 6 belongs to checks 4 and 2. Its ones digit is clear, so it sits outside check 1.

![The seven bit positions placed inside their parity-check circles. Bit six lies in the overlap of checks two and four.](../../assets/diagrams/parity-map.svg)

| Check weight | Positions it covers | What a failure contributes |
| --- | --- | --- |
| 1 | 1, 3, 5, 7 | 1 to the error address |
| 2 | 2, 3, 6, 7 | 2 to the error address |
| 4 | 4, 5, 6, 7 | 4 to the error address |

Position 7 is in all three circles. Position 1 is in just one. No two positions occupy the same region. That picture supplies the missing piece of the counting argument. We have a way to *construct* all seven nonzero answers.

## Send four bits in seven slots

Take the message **1011**. Reserve positions 1, 2 and 4 for the checks and write the message into the open positions 3, 5, 6 and 7. The choice of those reserved positions makes encoding particularly easy. Each belongs to exactly one circle. Adjusting it leaves the other two circles alone.

| Position | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Job | Check | Check | Data | Check | Data | Data | Data |
| Starting contents | ? | ? | 1 | ? | 0 | 1 | 1 |
| Transmitted bits | 0 | 1 | 1 | 0 | 0 | 1 | 1 |

Check 1 covers three known data bits: 1, 0 and 1. They already contain an even number of ones, so its reserved bit becomes 0. Check 2 sees three ones, so it needs another 1. Check 4 sees two ones and needs a 0. The word on the wire is **0110011**, and every circle now contains an even number of ones.

Suppose the sixth bit changes in transit. The receiver sees **0110001**. Check 1 still passes. Checks 2 and 4 each lost a one, so both fail. Add their weights and you get 6. Flipping that bit back restores all three checks. The pattern of check results is called the *syndrome*. With this arrangement its binary value is the address we assigned to the damaged bit.

<!-- parity-lab -->

Try flipping a check bit in the figure. A change at position 2 only upsets the circle with weight 2. The receiver follows precisely the same rule to repair it. We never needed perfectly reliable storage for our extra checks.

## When two errors look like one

What would the receiver do if positions **3 and 5** both changed? Trace the circles before opening the answer.

<details><summary>Trace the two flips</summary><p>Both positions belong to check 1. Two flips cancel there, so it passes. Position 3 also upsets check 2, and position 5 upsets check 4. The syndrome is 6. A receiver committed to its single-error assumption will flip a healthy bit at position 6. All checks then pass, but the decoded message has changed.</p></details>

The receiver has run out of answers. All eight syndromes already have jobs. Every pair of distinct flips produces a nonzero syndrome, so a receiver that merely reports a failed check can detect the pair. The seven-bit word alone cannot tell it whether correction is safe.

Hamming also described extending the word with one more parity bit, chosen to make the **entire eight-bit block** even. With at most two flips, one flip makes the entire block odd and two keep it even. A nonzero seven-bit syndrome together with even overall parity now signals two errors. If only the new bit changes, the seven-bit syndrome stays zero and overall parity becomes odd. This is the single-error-correction, double-error-detection trade-off. Three or more flips fall outside that guarantee.

## Try every possible message

There are only sixteen four-bit messages. For each one, an experiment can flip each of its seven transmitted bits and ask whether the receiver recovers the original. That gives 112 individual cases to check. The decoder can calculate the syndrome in one pass using exclusive OR (XOR). XOR adds each binary digit modulo two, so every position holding a one contributes once to each circle that contains it.

```python
address = 0
for position, bit in enumerate(received, start=1):
    if bit:
        address ^= position
```

[Download the complete Python experiment](../../experiments/2026/11/flipped-bit/check.py). Run `python3 check.py` with ordinary Python 3. It verifies all 112 cases and then demonstrates how two errors can send the decoder to position 6. This tests a channel that flips bits in a block of known length. A lost bit, which shifts every later position, is a different problem.

## Further reading

- Richard W. Hamming’s 1950 paper develops the counting argument, constructs the checking positions and shows how the extra parity bit changes the guarantee. [Error Detecting and Error Correcting Codes, especially pp. 150–153](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf)
- MIT’s 6.02 lecture presents the same mechanism as a parity-check matrix. Look at its columns and you can read off the addresses drawn as circles here. [Block codes and syndrome decoding](https://web.mit.edu/6.02/www/f2014/handouts/L05_slides.pdf)
