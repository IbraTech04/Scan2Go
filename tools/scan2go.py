"""
Scan2Go card codec and printable card generator.

Card, left to right (face up, "Start" on the right; the car reads right to left):

    [7-module black block] [P] [L0 L1 L2 L3] [C C C C] [0] [1 1 at 2-module pitch]

  thin bar = 1, thick bar = 0. Each of the 10 cells is 3 modules, space first:
  thin = 2 space + 1 bar, thick = 1 space + 2 bar.
  L = level - 1, least significant bit on the LEFT.
  C = car ID (0000 on turbo cards, which work in every car).
  P = even parity over L and C.

    python tools/scan2go.py code scorvilain 12
    python tools/scan2go.py code turbo 6
    python tools/scan2go.py decode 0101001010
    python tools/scan2go.py pdf power scorvilain [levels...]    # e.g. 9 10 11 12
    python tools/scan2go.py pdf turbo
    python tools/scan2go.py pdf super                           # power 12 + turbo 6 on one card
    python tools/scan2go.py pdf test                            # try this sheet first
    python tools/scan2go.py pdf raw 0101001010 ...              # any 10-bit code
    python tools/scan2go.py all                                 # everything, into cards/
  Add --barcode-mm N to match a real card: N = left edge of the black block to
  right edge of the last thin bar.
"""
import argparse
import os

CARS = {  # name: (ID bits left to right, animal)
    "falgor": ("1000", "falcon"), "slazor": ("0100", "shark"),
    "giamoth": ("0010", "elephant"), "leopatra": ("1100", "cheetah"),
    "wolver": ("1010", "wolf"), "jape": ("1001", "ape"),
    "junger": ("0011", "tiger"), "dragnite": ("0001", "dragon"),
    "vambat": ("0110", "bat"), "jelok": ("1101", "squid"),
    "hisstoria": ("1110", "snake"), "scorvilain": ("0101", "scorpion"),
}
TURBO_ID = "0000"
ALIASES = {animal: name for name, (_, animal) in CARS.items()}
ALIASES["cobra"] = "hisstoria"
MAX_POWER, MAX_TURBO = 12, 6


def resolve(car):
    car = car.lower()
    car = ALIASES.get(car, car)
    if car != "turbo" and car not in CARS:
        raise ValueError(f"unknown car {car!r}; choose from {', '.join(CARS)} or turbo")
    return car


def encode(car, level):
    """10-bit code, left to right, for a car name (or 'turbo') and level."""
    car = resolve(car)
    top = MAX_TURBO if car == "turbo" else MAX_POWER
    if not 1 <= level <= top:
        raise ValueError(f"{car} level must be 1..{top}")
    ident = TURBO_ID if car == "turbo" else CARS[car][0]
    body = f"{level - 1:04b}"[::-1] + ident
    return str(body.count("1") % 2) + body + "0"


def decode(bits):
    """Return (car or 'turbo' or 'unknown ID xxxx', level, list of problems)."""
    if len(bits) != 10 or set(bits) - {"0", "1"}:
        raise ValueError("expected 10 bits")
    level, ident = int(bits[1:5][::-1], 2) + 1, bits[5:9]
    names = {v[0]: k for k, v in CARS.items()}
    names[TURBO_ID] = "turbo"
    car = names.get(ident, f"unknown ID {ident}")
    problems = []
    if bits[:9].count("1") % 2:
        problems.append("parity error")
    if bits[9] != "0":
        problems.append("fixed bar next to the start guard is not thick")
    if level > (MAX_TURBO if car == "turbo" else MAX_POWER):
        problems.append("level out of range")
    return car, level, problems


def bars(bits):
    """Black bars as (x, width) in modules from the left edge of the block."""
    out, x = [(0, 7)], 7
    for b in bits:
        space, bar = (2, 1) if b == "1" else (1, 2)
        out.append((x + space, bar))
        x += 3
    out += [(x + 1, 1), (x + 3, 1)]
    return out  # total 41 modules


# ---------------------------------------------------------------- printing
CARD_W, CARD_H = 85.0, 55.0          # mm, measured
MODULES_WIDE = 41                    # block left edge to last bar right edge
LEFT_MARGIN = 1.7                    # modules of white left of the block
BARCODE_MM = 70.0                    # measured


def draw_card(c, x, y, title, subtitle, codes, barcode_mm):
    """codes[0] on the bottom edge; codes[1], if given, on the top edge
    rotated 180 degrees, so the card is flipped end for end to use it."""
    from reportlab.lib.units import mm
    scale = barcode_mm / BARCODE_MM
    w, h = CARD_W * scale * mm, CARD_H * scale * mm
    m = barcode_mm / MODULES_WIDE * mm
    bar_h = h * 0.40
    c.saveState()
    c.translate(x, y)
    for i, (bits, tag, colour) in enumerate(codes):
        c.saveState()
        if i:
            c.translate(w, h)
            c.rotate(180)
        c.setFillGray(0)
        for bx, bw in bars(bits):
            c.rect((LEFT_MARGIN + bx) * m, 0, bw * m, bar_h, stroke=0, fill=1)
        c.setFillColorRGB(*colour)
        c.setFont("Helvetica-Bold", 8)
        c.drawRightString(w - 2 * mm, bar_h + 1.5 * mm, "Start v")
        c.drawString(LEFT_MARGIN * m, bar_h + 1.5 * mm, tag)
        c.restoreState()
    c.setFillGray(0)
    c.setFont("Helvetica-Bold", 13 if len(codes) == 1 else 9)
    c.drawCentredString(w / 2, h * (0.72 if len(codes) == 1 else 0.51), title)
    if len(codes) == 1:
        c.setFont("Helvetica", 7)
        c.drawCentredString(w / 2, h * 0.63, subtitle)
    c.setStrokeGray(0.6)
    c.setLineWidth(0.3)
    c.rect(0, 0, w, h)
    c.restoreState()


BLUE, RED = (0.05, 0.25, 0.75), (0.8, 0.15, 0.05)


def card(car, level):
    car, bits = resolve(car), encode(car, level)
    if car == "turbo":
        return f"TURBO {level}", f"any car   {bits}", [(bits, "Turbo", RED)]
    return (f"{car.upper()}  POWER {level}", f"{CARS[car][1]}   {bits}",
            [(bits, "Power", BLUE)])


def super_card(car):
    return (f"{car.upper()}  POWER 12 / TURBO 6", "",
            [(encode(car, 12), "Power 12", BLUE), (encode("turbo", 6), "Turbo 6", RED)])


def raw_card(bits, note=""):
    car, level, problems = decode(bits)
    text = "; ".join(problems) or f"{car} {level}"
    return note or f"RAW {bits}", f"{bits}   {text}", [(bits, "Raw", (0.3,) * 3)]


def write_pdf(path, cards, barcode_mm=BARCODE_MM):
    """2 x 4 cards a page, fits US Letter and A4. Print at 100% / actual size."""
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    scale = barcode_mm / BARCODE_MM
    pw, ph = 210 * mm, 279.4 * mm    # intersection of A4 and Letter
    w, h = CARD_W * scale * mm, CARD_H * scale * mm
    gx, gy = (pw - 2 * w) / 3, (ph - 14 * mm - 4 * h) / 5
    if gx < 0 or gy < 0:
        raise ValueError("cards too large for the page")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    c = canvas.Canvas(path, pagesize=(pw, ph))
    for i, (title, sub, codes) in enumerate(cards):
        if i and i % 8 == 0:
            c.showPage()
        col, row = i % 8 % 2, i % 8 // 2
        if i % 8 == 0:
            c.setFillGray(0)
            c.setFont("Helvetica", 7)
            c.drawString(gx, 9 * mm, "Print at 100% (no fit-to-page). This line must be 100 mm:")
            c.line(gx, 7 * mm, gx + 100 * mm, 7 * mm)
        draw_card(c, gx + col * (w + gx), ph - (row + 1) * (h + gy), title, sub,
                  codes, barcode_mm)
    c.save()
    print(f"wrote {path} ({len(cards)} cards)")


def test_cards():
    return [
        raw_card(encode("scorvilain", 6), "1. CONTROL Scorvilain 6"),
        raw_card(encode("wolver", 7), "2. CONTROL Wolver 7"),
        raw_card(encode("scorvilain", 12), "3. Scorvilain 12"),
        raw_card(encode("wolver", 12), "4. Wolver 12"),
        raw_card(encode("turbo", 1), "5. Turbo 1"),
        raw_card(encode("turbo", 6), "6. Turbo 6"),
        raw_card(encode("falgor", 6), "7. Wrong car: expect no"),
        raw_card("1101001010", "8. Bad parity: expect no"),
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["code", "decode", "pdf", "all"])
    p.add_argument("args", nargs="*")
    p.add_argument("-o", "--output")
    p.add_argument("--barcode-mm", type=float, default=BARCODE_MM)
    a = p.parse_args()
    try:
        run(a)
    except (ValueError, IndexError) as e:
        p.error(str(e) if isinstance(e, ValueError) else "missing argument")


def run(a):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "cards")
    if a.command == "code":
        print(encode(a.args[0], int(a.args[1])))
    elif a.command == "decode":
        car, level, problems = decode(a.args[0])
        print(car, level, *(f"[{x}]" for x in problems))
    elif a.command == "pdf":
        kind, rest = a.args[0], a.args[1:]
        if kind == "power":
            car = resolve(rest[0])
            cards = [card(car, int(n)) for n in rest[1:] or range(1, 13)]
            name = f"power_{car}"
        elif kind == "turbo":
            cards, name = [card("turbo", int(n)) for n in rest or range(1, 7)], "turbo"
        elif kind == "super":
            cards, name = [super_card(c) for c in map(resolve, rest or CARS)], "super"
        elif kind == "test":
            cards, name = test_cards(), "test_sheet"
        elif kind == "raw":
            if not rest:
                raise ValueError("raw needs at least one 10-bit code")
            cards, name = [raw_card(b) for b in rest], "raw"
        else:
            raise ValueError("pdf kind must be power, turbo, super, test or raw")
        write_pdf(a.output or os.path.join(out, name + ".pdf"), cards, a.barcode_mm)
    else:
        for car in CARS:
            write_pdf(os.path.join(out, f"power_{car}.pdf"),
                      [card(car, n) for n in range(1, 13)], a.barcode_mm)
        write_pdf(os.path.join(out, "turbo.pdf"),
                  [card("turbo", n) for n in range(1, 7)], a.barcode_mm)
        write_pdf(os.path.join(out, "super.pdf"), [super_card(c) for c in CARS], a.barcode_mm)
        write_pdf(os.path.join(out, "test_sheet.pdf"), test_cards(), a.barcode_mm)


if __name__ == "__main__":
    main()
