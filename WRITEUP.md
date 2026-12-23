# Scan2Go Card Format

*Disclaimer: Claude was used as a "senior advisor" of sorts to help reverse engineer the card format. The information here, however, is 100% human-generated and verified.*

## Reverse Engineering From First Principles

Before deciding to sink time into reverse engineering cards from a children's toy, I first tried to find any existing documentation on the Scan2Go card format. I ultimately found a [blog post](https://elhombretecnologico.blogspot.com/2012/12/hackeando-las-tarjetas-de-scan2go.html) in Spanish with broken links. While I could have spent more time looking for potential backups of the blog post, I thought it would be more fun to derive the card format from scratch instead. And thus began my journey into reverse engineering the Scan2Go card format.

## Okay, so what are we working with?

There exist two types of Scan2Go Cards: *Power* cards and *Turbo* cards. Turbo cards control how often the machine will engage the turbo boost, while power cards control the intensity of each turbo boost. Turbo cards are universal; despite having a car's icon on them, they can be used in any Scan2Go machine. Power cards, on the other hand, are car-specific; they will only work in the car whose icon is on the card.

At this point, I mentally knew I had to look for the following things within the decoded barcode:

1. Some sort of car identifier. I assumed this to be a 4-bit binary number, since there are 12 cars in total, and 4 bits can represent up to 16 unique values.
2. Some kind of level indicator. I again assumed this to be a 4-bit binary number, since there are 12 levels of power and 6 levels of turbo, and 4 bits can represent up to 16 unique values - which are more than enough to represent the 12 levels of power and 6 levels of turbo.
3. Some kind of "type" indicator, to differentiate between power and turbo cards. I assumed this to be a single bit, since there are only two types of cards.
4. Part of me thought there to be some parity or checksum bits, but this was left as a "final resort" if there were any bits I couldn't account for. This is a children's toy, so I initially thought this to be overkill. I would be proven wrong, however, as I would later discover.

With the above assumptions made, I set out to crack the Scan2Go card format. I decided to begin with power cards, as I had several times more power cards than turbo cards, and I assumed that the extra data on power cards would make them easier to reverse engineer.

The typical Scan2Go Power card looks like this:

<img src="assets/cards/Y_5.jpg" alt="Wolver's Power Card, Level 5" width="700">

Each card has a barcode, which is read by the Scan2Go machine upon swiping the card. 

## Reverse Engineering Power Cards

I scanned several of my power cards, grouped them by power level and car, then laid them out in a grid to look for patterns. I immediately noticed that all cards begin with two thin bars, followed by one thick bar. The cards also all ended with one thick bar. Anything I would be looking for would exist between these two sets of bars.

After that, I noticed very quickly that the next 4 bars after the starting pattern were identical among all cards of the same machine. I had already theorized above that there may be a 4-bit car identifier, so I took a closer look at the bar spacing and thickness.

After staring at the cards for a while, I noticed the following:

1. The thin bars are exactly half the width of thick bars.
2. Each thin bar represents one "module" of data
3. Each segment of the suspected 4-bit car identifier can be split up into 3-module segments, as follows:

<img src="assets/cards/Y_7_annotated.jpg" alt="Wolver's Power Card, Level 7, Annotated" width="700">

Each segment is either a thin black bar followed by two thin white bars, or two thin black bars (i.e: a thick black bar) followed by one thin white bar. This applies to everything except the starting and ending sequence - so it can be inferred that the ending sequence is arbitrary and the starting sequence is a sort of "calibration" for the vehicle to account for different scanning speeds.

I arbitrarily assigned segments beginning with a thin black bar as a binary 1, and segments beginning with a thick black bar as a binary 0. This would ultimately prove to be the correct assignment, as I would later discover when looking at power levels. This gave me the following binary assignments for each car:

| Car | ID |
|---|---|
| Falgor | 1000 |
| Junger | 0011 |
| Slazor | 0100 |
| Dragnite | 0001 |
| Giamoth | 0010 |
| Vambat | 0110 |
| Leopatra | 1100 |
| Jelok | 1101 |
| Wolver | 1010 |
| Hisstoria | 1110 |
| Jape | 1001 |
| Scorvilain | 0101 |

*Not sure if there's any significance to the number <=> car mapping; it is likely an arbitrary decision from New Boy*

With that said, we currently have the following structure for a power card:

<img src="assets/cards/Y_7_annotated_vehicle_id.jpg" alt="Wolver level 7 power card with the start pattern, end pattern and vehicle ID labelled, and five unknown segments" width="700">

This leaves us with five segments of unknown data. I already assumed that there would be a 4-bit level indicator, so I decided to look at the next four segments. I noticed that the next four segments were identical among all cards of the same level, regardless of car. This was a good sign, as it confirmed my assumption that these segments were indeed the level indicator. However the fifth segment was _not_ identical among all cards of the same level. I thought to myself "Surely this isn't a parity bit"

*....it was ultimately a parity bit. But one thing at a time :)*

Given the arbitrary binary assignment I made earlier, I decoded a few of my power cards and discovered that the encoded binary value for the level indicator was mapped using the following function:

$$L = (level - 1)_{10}$$

Where $L$ is the 4-bit binary value of the level indicator, and $level$ is the level of the power card. This yields the following mapping:

| Level | L | Level | L | Level | L |
|---|---|---|---|---|---|
| 1 | 0000 | 5 | 0010 | 9 | 0001 |
| 2 | 1000 | 6 | 1010 | 10 | 1001 |
| 3 | 0100 | 7 | 0110 | 11 | 0101 |
| 4 | 1100 | 8 | 1110 | 12 | 1101 |

This makes sense, since the car technically reads the level indicator backwards, with the lowest bit on the left. 

In all honesty, at this point I had no intention of looking at the fifth segment. I figured it was _some_ parity bit, but I didn't care enough to figure out the exact parity scheme. I threw all my research at Claude, who was able to figure out the parity scheme in a matter of seconds. 

To understand the parity scheme, we must first understand the current structure of a power card:

| Part | Symbol | Bars | Modules | Meaning |
|---|---|---|---|---|
| END | | 1 | 7 | Solid black block, marks the end |
| PARITY | P | 1 | 3 | Parity bit |
| LEVEL | L | 4 | 12 | Level - 1, lowest bit on the left |
| VEHICLE ID | C | 4 | 12 | Which car the card belongs to |
| START | | 3 | 7 | Two thin bars, then one thick bar (read right to left) |

<img src="assets/cards/Y_7_annotated_final.jpg" alt="Wolver level 7 power card with the start pattern, vehicle ID, level, parity bit and end pattern labelled" width="700">

The parity bit makes the total number of 1s in the vehicle ID and level indicator even. For example, the Wolver level 7 power card has a vehicle ID of `1010` and a level indicator of `0110`. This gives us a total of 4 ones, which is already even, so the parity bit is set to 0. If the total number of ones was odd, the parity bit would be set to 1 to make it even.

With that, the entire structure of a power card is known.

## Reverse Engineering Turbo Cards

With the breakthrough on power cards, we can now look at turbo cards. Applying what we know about power cards yields the following:

<img src="assets/cards/Z_4_annotated.jpg" alt="Level 4 turbo card with the start pattern, vehicle ID, level, parity bit and end pattern labelled" width="700">

After decoding a few turbo cards, we notice that the format matches that of power cards. We can also see that the vehicle ID is always `0000` - which is the indicator to the vehicle that this is a turbo card - and the level indicator is mapped using the same function:

$$L = (level - 1)_{10}$$

The parity bit is also calculated in the same way.

## Conclusion

From here, it was trivial to measure the physical barcodes and prompt Claude to create a few python-based tools for experimentation on my own machines. Once I confirmed that the decoded format was correct, I (Claude) created a simple web app for generating power and turbo cards for any Scan2Go machine.