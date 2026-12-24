# Scan2Go Toy Electronics

After reverse engineering the card format, I decided to turn my attention to the Scan2Go machines themselves. Maybe there would be something inside that reveals more about the cards, and how the machines accept them. As an added bonus; one of my machines refuses to accept any power cards, so I wanted to see if I could fix it.

## Electronics

<img src="assets/electronics/20261224_015441.jpg" alt="Falgor with its shell removed, showing the chassis and circuit board" width="700">

*Falgor pictured above.*

The electronics are fairly straightforward. There is a single circuit board that contains the microcontroller, the button itself, some kind of barcode scanner, and of course the battery compartment.

<img src="assets/electronics/20261224_013336.jpg" alt="Front of the Falgor circuit board, showing the button, two clear LED-style components, capacitors and a numbered grid" width="700">

*Front of the circuit board.*

<img src="assets/electronics/20261224_012722.jpg" alt="Back of the Falgor circuit board, showing the main chip (IC1), a smaller chip (IC2) and surface-mount components" width="700">

*Back of the circuit board.*

Immediately we notice two things:

1. The vehicle ID we found while reverse engineering the cards is printed on the front of the circuit board, marked with a red marker
2. The back of the circuit board contains 0-ohm (SW1-SW4) fuses which form the binary representation of the vehicle ID. 

To confirm this, I took apart my Slazor to see if the same pattern held true:

<img src="assets/electronics/20261224_020103.jpg" alt="Slazor circuit board, showing the button, two clear LED-style components, the main chip and the SW1-SW4 pads" width="700">

Slazor has SW2 bridged (with a wire this time, not a 0-ohm resistor... interesting), which corresponds to the vehicle ID of 0100. This is consistent with the vehicle ID we found while reverse engineering the cards.

Given this information, we can conclude that:

1. The vehicle ID is hardcoded into the Scan2Go machine itself, and is not changeable by the user.
2. We can give the machine a identity crisis by bridging the SW1-SW4 pads in a different configuration, which will allow it to accept cards from other vehicles.

As for how I fixed my Falgor that refused to accept any power cards; The connection of the 0-ohm resistor for the SW1 pad was broken, which caused the vehicle ID to be read as 0000. By reflowing the solder on the SW1 pad, I was able to restore the connection and fix the issue.