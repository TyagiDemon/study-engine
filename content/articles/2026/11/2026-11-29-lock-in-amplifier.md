+++
id = "2026-11-29-lock-in-amplifier"
title = "How do you measure a faint reflection in daylight?"
date = 2026-11-29
category = "Scientific instruments"
difficulty = "Beginner"
tags = ["Lock-in amplifiers", "Optical sensing", "Signal processing"]
summary = "Give a weak reflection a rhythm, then use that rhythm to pull it out of a much larger detector signal. A nearby tone shows where the trick breaks."
+++

Point an LED at a surface and measure the reflected light with a photodiode. In a dark room, the detector voltage changes when you move the surface. Now open the blinds. The detector picks up a much larger background from daylight. If that background slowly drifts, even a precise voltage reading leaves you with a puzzle. How much of it came from your LED?

You control the lamp, so you can give its light a signature. Make the LED brighten and dim at 1,000 cycles per second. The reflection carries that rhythm back to the detector. A *lock-in amplifier* measures how much of the detector signal follows the reference you used to drive the LED.

## Subtract two measurements taken close together

Start with a simpler version. Take one reading with the LED on and another with it off. Suppose the readings are 21 mV and 20 mV. If the background stays steady between the two, subtracting leaves 1 mV from your LED. Repeat the pair quickly enough and each subtraction gets a fresh estimate of the background.

A real optical reference design from Analog Devices uses this idea. It integrates the signal from a photodiode during an LED pulse, then integrates for the same duration with the LED off and the opposite sign. That second measurement subtracts the background before digitization. For a smoothly varying LED drive, we can generalize the subtraction by giving every sample a weight that follows the drive.

## Multiply by the rhythm you sent

Keep the LED lit and vary its brightness around a steady level. Imagine the detector sees a 20 mV baseline, including the average light from the LED, with a cosine that swings 1 mV above and below it. The reference is a cosine that lines up with this swing. Multiply the detector voltage by the reference, which varies between −1 and +1.

At the reference peak, the offset contributes +20 mV to the product. Half a cycle later it contributes −20 mV. Over a whole cycle the offset's contributions sum to zero. The reflection behaves differently. At the peak, its contribution is (+1 mV) × (+1). At the trough, it is (−1 mV) × (−1). Both products are positive. The weak signal keeps contributing in the same direction while the background cancels.

The reflection's product is 1 mV times cosine squared. It rises and falls twice per cycle around an average of 0.5 mV. So we multiply the average by two to report the original peak amplitude. That factor belongs to this unit-amplitude sinusoidal reference and peak-voltage convention.

Now consider a stray tone at 1,030 Hz. Multiplying two cosines splits the product into two new rhythms. One runs at the difference of the original frequencies and one at their sum. The reflection at 1,000 Hz therefore produces a steady component at 0 Hz and a ripple at 2,000 Hz. The stray tone produces a slow 30 Hz beat and a fast 2,030 Hz ripple. This multiplication is called *mixing*.

![Multiplication by a 1,000 Hz cosine moves the detector offset to 1,000 Hz, splits the reflection into 0 and 2,000 Hz, and splits a 1,030 Hz stray tone into 30 and 2,030 Hz.](../../assets/diagrams/lock-in-mixing.svg)

The slow beat matters because it can spend a large part of a short measurement on one side of zero. Suppose you average only the first **25 ms**. The reference completes 25 cycles. How many cycles of the beat do you get?

<details><summary>Work out the beat</summary><p>The 30 Hz beat completes only 0.75 of a cycle, so some of its contributions can survive the average. In 100 ms it completes exactly three cycles. The fast 2,030 Hz ripple also completes a whole number of cycles in that window, so this particular interferer cancels in the ideal model.</p></details>

A block average is a simple low-pass filter. Over 100 ms it happens to cancel a steady 30 Hz beat exactly. If the frequency drifts, that exact cancellation can disappear. Disturbances farther from the original 1,000 Hz reference produce faster beats that tend to average away faster. Longer averaging also blends old and new values when the reflection changes. A setting that measures a stationary target accurately may miss a brief movement.

## A quarter-cycle delay can hide the signal

Suppose the detector's electronics delay the reflection signal by a quarter of a cycle. Its peaks now arrive at the reference's zero crossings. The product with the cosine has equal positive and negative parts, so its average is zero even though the detector still sees the full reflection.

Run a second copy of the same calculation with a sine reference. It is shifted by a quarter cycle, so this second channel now reads 1 mV. At an arbitrary phase delay, the two channels report the parts of the signal that align with cosine and sine. Instrument manuals call these the *in-phase* value **X** and the *quadrature* value **Y**. Treat them as the two legs of a right triangle. The hypotenuse, √(X² + Y²), gives the peak amplitude in this model. The angle tells you the phase relative to the drive. Both readings come from the same samples.

## Try it without a photodiode

[Download the Python experiment](../../experiments/2026/11/lock-in/measure.py) and run `python3 measure.py` with Python 3.11 or later. It generates ideal samples at 20,000 samples per second and uses one average per channel. The reflection stays at 1 mV peak. The interference cases add a 20 mV offset and an 8 mV peak tone.

| Input and averaging window | X (mV) | Y (mV) | Reported peak (mV) |
| --- | ---: | ---: | ---: |
| Clean, 100 ms | 1.00 | 0.00 | 1.00 |
| Quarter-cycle delay, 100 ms | 0.00 | 1.00 | 1.00 |
| 1,030 Hz interference, 25 ms | −0.71 | −1.67 | 1.82 |
| 1,030 Hz interference, 100 ms | 1.00 | 0.00 | 1.00 |
| 1,000 Hz interference in phase, 100 ms | 9.00 | 0.00 | 9.00 |

The last row is the hardest failure to catch. An electrical pickup from the LED drive can arrive at the same frequency as the optical reflection. Its contribution then survives the same averaging that preserves the light signal. A useful check is to keep driving the LED and physically block its optical path. If a reading remains, you have a reference-synchronous background to investigate.

The experiment assumes a linear detector, exact sampling and stable tones. In hardware, steady daylight can saturate the detector electronics before any subtraction takes place. Even within the detector's linear range, random photon arrivals add *shot noise*. Removing the daylight's average still leaves some of that noise near the reference frequency.

## Further reading

- The Analog Devices reference design documents when the photodiode current is integrated during and after an LED pulse. [CN0569 circuit note](https://www.analog.com/en/resources/reference-designs/circuits-from-the-lab/cn0569.html)
- Zurich Instruments traces the sum and difference terms through a dual-phase instrument and explains how filter bandwidth affects settling time. Its formulas report RMS amplitude. [Principles of Lock-in Detection](https://www.zhinst.com/ch/en/resources/principles-of-lock-in-detection/)
- Stanford Research Systems explains how large disturbances can overload an instrument before they are filtered, and how detection bandwidth affects noise. [About Lock-In Amplifiers](https://www.thinksrs.com/downloads/pdfs/applicationnotes/AboutLIAs.pdf)
- Hamamatsu shows how shot noise depends on the photocurrent and measurement bandwidth. [Si Photodiodes, section 2-4](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/si_pd_kspd9001e.pdf#page=6)
