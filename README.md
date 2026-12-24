<div align="center">

<img src="assets/header.png" alt="Scan2Go logo" width="700">

# Scan2Go Card Generator

</div>

Generate Turbo and Power cards for your Scan2Go machines with this simple web app. 

For info on how the cards work, see [WRITEUP.md](WRITEUP.md). For a look inside the cars themselves, see [TOY_ELECTRONICS.md](TOY_ELECTRONICS.md). The writeup is written akin to that of a blog; it is a good read if you are interested in the reverse engineering process, but it is not necessary to read it to use the card generator.

There is also a local Python script for generating cards, located in `tools/scan2go.py`. It is functionally identical to the web app, but it is a command-line tool that can be run locally on your machine. See the usage instructions in the script itself.

## Screenshots

Pick a car and level:

<img src="assets/screenshots/power.png" alt="Card maker showing a Slazor power 12 card" width="700">

Collect cards on a sheet:

<img src="assets/screenshots/sheet.png" alt="Print sheet with eight power, turbo and combined cards" width="500">

Print at actual size and cut them out:

<img src="assets/screenshots/printed.png" alt="Printed page with eight cards" width="450">

## AI Usage Disclaimer

The majority of this project was written and researched by me. Claude was used to develop the tooling and web app from my research, but the research itself was done by me. The writeup is 100% human-written as well. All information in this repository is verified to the best of my abilities. If you find any errors, please open an issue or submit a pull request.