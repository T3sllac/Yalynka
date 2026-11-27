#!/usr/bin/env python3
"""Генератор принципової схеми «Ялинка» у SVG.
Запуск: python3 tools/draw_schematic.py  ->  hardware/schematic.svg
Змінити автора можна у змінних AUTHOR / GROUP нижче.
"""
import os

AUTHOR = "Тесля М.М."
GROUP = "група Б-172-24-1-ТК"
TITLE = "Ялинка — світлодіодна ялинка з ESP32-C3"
DATE = "27.11.2026"

W, H = 2000, 1500
out = []
STROKE = "#7a0000"   # колір ліній символів (як у KiCad/Altium)
WIRE = "#006400"     # колір провідників
TXT = "#000080"


def add(s):
    out.append(s)


def line(x1, y1, x2, y2, c=STROKE, w=2):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')


def wire(*pts):
    p = " ".join(f"{x},{y}" for x, y in pts)
    add(f'<polyline points="{p}" fill="none" stroke="{WIRE}" stroke-width="2"/>')


def dot(x, y):
    add(f'<circle cx="{x}" cy="{y}" r="4" fill="{WIRE}"/>')


def text(x, y, s, size=13, anchor="start", c=TXT, bold=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    fw = ' font-weight="bold"' if bold else ""
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}"{fw}>{s}</text>')


def ref(x, y, r, v, anchor="start"):
    text(x, y, r, 13, anchor, "#000000", True)
    text(x, y + 15, v, 12, anchor)


# ---------------- примітиви ----------------
def res_v(x, y, r, v, L=80):
    line(x, y, x, y + 20); line(x, y + 60, x, y + L)
    add(f'<rect x="{x-8}" y="{y+20}" width="16" height="40" fill="#ffffe0" stroke="{STROKE}" stroke-width="2"/>')
    ref(x + 14, y + 36, r, v)
    return y + L


def res_h(x, y, r, v):
    line(x, y, x + 20, y); line(x + 60, y, x + 80, y)
    add(f'<rect x="{x+20}" y="{y-8}" width="40" height="16" fill="#ffffe0" stroke="{STROKE}" stroke-width="2"/>')
    text(x + 40, y - 14, r, 13, "middle", "#000", True)
    text(x + 40, y + 24, v, 12, "middle")
    return x + 80


def cap_v(x, y, r, v):
    line(x, y, x, y + 26); line(x - 14, y + 26, x + 14, y + 26, w=3)
    line(x - 14, y + 34, x + 14, y + 34, w=3); line(x, y + 34, x, y + 60)
    ref(x + 18, y + 26, r, v)
    return y + 60


def led_v(x, y, r, v, fill="#ff9999"):
    line(x, y, x, y + 25)
    add(f'<polygon points="{x-12},{y+25} {x+12},{y+25} {x},{y+50}" fill="{fill}" stroke="{STROKE}" stroke-width="2"/>')
    line(x - 12, y + 50, x + 12, y + 50); line(x, y + 50, x, y + 80)
    for dy in (28, 40):
        line(x + 12, y + dy, x + 22, y + dy - 8, w=1.5)
        add(f'<polygon points="{x+22},{y+dy-8} {x+16},{y+dy-7} {x+20},{y+dy-3}" fill="{STROKE}"/>')
    ref(x + 26, y + 46, r, v)
    return y + 80


def gnd(x, y):
    line(x - 12, y, x + 12, y); line(x - 8, y + 5, x + 8, y + 5); line(x - 4, y + 10, x + 4, y + 10)


def pwr(x, y, name):
    line(x - 12, y, x + 12, y, c="#b00000", w=3)
    text(x, y - 6, name, 13, "middle", "#b00000", True)


def label(x, y, name, side="right"):
    """Мітка кола. side=right: провід підходить зліва, прапорець праворуч."""
    w = len(name) * 7.6 + 14
    if side == "right":
        pts = f"{x},{y} {x+8},{y-9} {x+w},{y-9} {x+w},{y+9} {x+8},{y+9}"
        tx = x + 10
    else:
        pts = f"{x},{y} {x-8},{y-9} {x-w},{y-9} {x-w},{y+9} {x-8},{y+9}"
        tx = x - w + 4
    add(f'<polygon points="{pts}" fill="#fff4cc" stroke="#806000" stroke-width="1.5"/>')
    text(tx, y + 4, name, 12, "start", "#604000", True)


def ic(x, y, w, r, v, left=(), right=(), bottom=(), top=(), sp=30, fill="#ffffcc"):
    n = max(len(left), len(right), 1)
    h = (n + 1) * sp
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{STROKE}" stroke-width="2"/>')
    text(x, y - 22, r, 14, "start", "#000", True)
    text(x, y - 7, v, 13)
    P = {}
    for i, (num, name) in enumerate(left):
        py = y + sp * (i + 1)
        line(x - 30, py, x, py)
        text(x - 3, py - 4, str(num), 10, "end", STROKE)
        text(x + 5, py + 4, name, 12)
        P[name] = (x - 30, py)
    for i, (num, name) in enumerate(right):
        py = y + sp * (i + 1)
        line(x + w, py, x + w + 30, py)
        text(x + w + 3, py - 4, str(num), 10, "start", STROKE)
        text(x + w - 5, py + 4, name, 12, "end")
        P[name] = (x + w + 30, py)
    for i, (num, name) in enumerate(bottom):
        px = x + w * (i + 1) / (len(bottom) + 1)
        line(px, y + h, px, y + h + 30)
        text(px + 4, y + h + 22, str(num), 10, "start", STROKE)
        text(px, y + h - 6, name, 12, "middle")
        P[name] = (px, y + h + 30)
    for i, (num, name) in enumerate(top):
        px = x + w * (i + 1) / (len(top) + 1)
        line(px, y - 30, px, y)
        text(px + 4, y - 12, str(num), 10, "start", STROKE)
        text(px, y + 16, name, 12, "middle")
        P[name] = (px, y - 30)
    return P


def mosfet(x, y, r, v, ptype=False):
    """Вертикальний MOSFET. Повертає (gate, top, bottom).
    N: top=drain, bottom=source. P: top=source, bottom=drain."""
    line(x - 40, y, x - 22, y)
    line(x - 22, y - 16, x - 22, y + 16)
    for yy in (y - 12, y, y + 12):
        line(x - 15, yy - 6, x - 15, yy + 6)
    line(x - 15, y - 12, x, y - 12); line(x, y - 12, x, y - 30)
    line(x - 15, y + 12, x, y + 12); line(x, y + 12, x, y + 30)
    if not ptype:
        line(x - 15, y, x, y); line(x, y, x, y + 12)
        add(f'<polygon points="{x-15},{y} {x-7},{y-5} {x-7},{y+5}" fill="{STROKE}"/>')
    else:
        line(x - 15, y, x, y); line(x, y, x, y - 12)
        add(f'<polygon points="{x},{y} {x-8},{y-5} {x-8},{y+5}" fill="{STROKE}"/>')
    add(f'<circle cx="{x-10}" cy="{y}" r="24" fill="none" stroke="{STROKE}" stroke-width="1.5"/>')
    ref(x + 22, y - 4, r, v)
    return (x - 40, y), (x, y - 30), (x, y + 30)


def schottky_h(x, y, r, v):
    line(x, y, x + 38, y); line(x + 62, y, x + 100, y)
    add(f'<polygon points="{x+38},{y-12} {x+38},{y+12} {x+62},{y}" fill="#ffd9a0" stroke="{STROKE}" stroke-width="2"/>')
    line(x + 62, y - 12, x + 62, y + 12)
    line(x + 62, y - 12, x + 67, y - 12); line(x + 67, y - 12, x + 67, y - 8)
    line(x + 62, y + 12, x + 57, y + 12); line(x + 57, y + 12, x + 57, y + 8)
    text(x + 50, y - 18, r, 13, "middle", "#000", True)
    text(x + 50, y + 28, v, 12, "middle")
    return x + 100


def switch_h(x, y, r, v):
    line(x, y, x + 20, y); line(x + 60, y, x + 80, y)
    add(f'<circle cx="{x+22}" cy="{y}" r="3" fill="white" stroke="{STROKE}" stroke-width="2"/>')
    add(f'<circle cx="{x+58}" cy="{y}" r="3" fill="white" stroke="{STROKE}" stroke-width="2"/>')
    line(x + 24, y - 2, x + 58, y - 18)
    text(x + 40, y - 26, r, 13, "middle", "#000", True)
    text(x + 40, y + 22, v, 12, "middle")
    return x + 80


def button_v(x, y, r, v):
    line(x, y, x, y + 20); line(x, y + 40, x, y + 60)
    add(f'<circle cx="{x}" cy="{y+22}" r="3" fill="white" stroke="{STROKE}" stroke-width="2"/>')
    add(f'<circle cx="{x}" cy="{y+38}" r="3" fill="white" stroke="{STROKE}" stroke-width="2"/>')
    line(x - 14, y + 20, x - 14, y + 40); line(x - 14, y + 30, x - 24, y + 30)
    ref(x + 10, y + 26, r, v)
    return y + 60


def ldr_v(x, y, r, v):
    res_v(x, y, r, v)
    add(f'<circle cx="{x}" cy="{y+40}" r="26" fill="none" stroke="{STROKE}" stroke-width="1.5"/>')
    for dy in (24, 38):
        line(x - 40, y + dy - 12, x - 24, y + dy, w=1.5)
        add(f'<polygon points="{x-24},{y+dy} {x-31},{y+dy-2} {x-27},{y+dy-7}" fill="{STROKE}"/>')
    return y + 80


def block(x, y, w, h, title):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#999" stroke-width="1.5" stroke-dasharray="8,5"/>')
    text(x + 8, y + 18, title, 14, "start", "#555", True)


# ---------------- рамка ----------------
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">')
add(f'<rect width="{W}" height="{H}" fill="white"/>')
add(f'<rect x="15" y="15" width="{W-30}" height="{H-30}" fill="none" stroke="#000" stroke-width="3"/>')

# ================= 1. USB Type-C =================
block(30, 30, 470, 450, "1. USB Type-C (живлення 5 В + USB для прошивки)")
J1 = ic(80, 110, 150, "J1", "USB-C 16P (TYPE-C-31-M-12)",
        right=[("A4,A9,B4,B9", "VBUS"), ("A5", "CC1"), ("B5", "CC2"),
               ("A6,B6", "D+"), ("A7,B7", "D-"), ("A1,A12,B1,B12", "GND"), ("SH", "SHIELD")])
x, y = J1["VBUS"]; wire((x, y), (x + 140, y)); label(x + 140, y, "VBUS")
for nm, xr, rr in (("CC1", 450, "R1"), ("CC2", 390, "R2")):
    x, y = J1[nm]; wire((x, y), (xr, y)); res_v(xr, y, rr, "5.1k"); wire((xr, y + 80), (xr, 400)); gnd(xr, 400)
x, y = J1["D+"]; wire((x, y), (x + 25, y)); label(x + 25, y, "USB_D+")
x, y = J1["D-"]; wire((x, y), (x + 25, y)); label(x + 25, y, "USB_D-")
x, y = J1["GND"]; wire((x, y), (x + 20, y), (x + 20, 400)); gnd(x + 20, 400)
xs_, ys_ = J1["SHIELD"]; wire((xs_, ys_), (xs_ + 20, ys_)); dot(x + 20, y)
text(50, 455, "CC1/CC2 → 5.1 кОм на GND: джерело видає 5 В (USB-C Sink)", 11, "start", "#444")

# ================= 2. Зарядка TP4056 =================
block(520, 30, 560, 450, "2. Зарядка Li-ion акумулятора")
U1 = ic(640, 110, 150, "U1", "TP4056 (SOP-8)",
        left=[(4, "VCC"), (8, "CE"), (1, "TEMP"), (3, "GND"), (2, "PROG")],
        right=[(5, "BAT"), (7, "~CHRG"), (6, "~STDBY")])
xv, yv = U1["VCC"]; xc, yc = U1["CE"]
wire((xv, yv), (570, yv)); wire((xc, yc), (570, yc), (570, yv)); dot(570, yv)
wire((570, yv), (570, 85)); pwr(570, 85, "VBUS")
xt, yt = U1["TEMP"]; xg_, yg_ = U1["GND"]
wire((xt, yt), (545, yt), (545, 420)); wire((xg_, yg_), (545, yg_)); dot(545, yg_); gnd(545, 420)
x, y = U1["PROG"]; wire((x, y), (595, y)); res_v(595, y, "R3", "2k"); wire((595, y + 80), (595, 420)); gnd(595, 420)
xb, yb = U1["BAT"]
wire((xb, yb), (1010, yb)); dot(900, yb); dot(960, yb); label(1010, yb, "VBAT")
cap_v(900, yb, "C2", "10µF"); wire((900, yb + 60), (900, 420)); gnd(900, 420)
J2 = ic(990, 300, 60, "J2", "JST-PH 2P", left=[(1, "+"), (2, "−")], sp=30)
wire((960, yb), J2["+"])
x, y = J2["−"]; wire((x, y), (x - 10, y), (x - 10, 420)); gnd(x - 10, 420)
x, y = U1["~CHRG"]; wire((x, y), (x + 15, y)); label(x + 15, y, "CHRG")
x, y = U1["~STDBY"]; wire((x, y), (x + 15, y)); label(x + 15, y, "STDBY")
text(540, 455, "Iзар = 1200 / R3 ≈ 580 мА. TEMP на GND (без NTC).", 11, "start", "#444")
text(540, 470, "Акумулятор 18650 3.7 В — з вбудованою платою захисту.", 11, "start", "#444")

# ================= 3. Живлення: power-path, вимикач, LDO =================
block(1100, 30, 870, 450, "3. Автоматичний вибір джерела, вимикач, стабілізатор 3.3 В")
yL = 120
pwr(1150, 250, "VBUS"); wire((1150, 250), (1150, 270)); cap_v(1150, 270, "C1", "10µF"); wire((1150, 330), (1150, 350)); gnd(1150, 350)
label(1250, yL, "VBUS", "left")
xe = schottky_h(1250, yL, "D3", "SS14")
wire((xe, yL), (1520, yL)); dot(1400, yL)
text(1355, yL - 8, "VSYS", 13, "start", "#b00000", True)
g, s, d = mosfet(1400, yL + 70, "Q1", "AO3401 (P)", ptype=True)
wire((1400, yL), s); wire(d, (1400, yL + 140)); label(1400, yL + 140, "VBAT", "left")
gx, gy = g
wire(g, (1290, gy)); dot(1310, gy); label(1290, gy, "VBUS", "left")
res_v(1310, gy, "R6", "100k"); wire((1310, gy + 80), (1310, 300)); gnd(1310, 300)
xs = switch_h(1520, yL, "SW1", "ON/OFF")
wire((xs, yL), (1680, yL)); dot(1640, yL); dot(1660, yL)
text(1606, yL - 8, "VSW", 13, "start", "#b00000", True)
U2 = ic(1720, yL - 30, 110, "U2", "AP2112K-3.3 (SOT-23-5)",
        left=[(1, "VIN"), (3, "EN")], right=[(5, "VOUT"), (4, "NC")], bottom=[(2, "GND")])
wire((1680, yL), U2["VIN"])
xen, yen = U2["EN"]; wire((xen, yen), (1660, yen), (1660, yL))
wire((1640, yL), (1640, 250)); cap_v(1640, 250, "C3", "1µF"); wire((1640, 310), (1640, 340)); gnd(1640, 340)
xg2, yg2 = U2["GND"]; wire((xg2, yg2), (xg2, 340)); gnd(xg2, 340)
xo, yo = U2["VOUT"]
wire((xo, yo), (1930, yo)); dot(1900, yo)
pwr(1930, 80, "+3V3"); wire((1930, 80), (1930, yo)); dot(1930, yo) if False else None
wire((1900, yo), (1900, 200)); cap_v(1900, 200, "C4", "10µF"); wire((1900, 260), (1900, 340)); gnd(1900, 340)
x, y = U2["NC"]; text(x + 4, y + 4, "×", 14, "start", "#c00")
for i, (nm, rr, dd, col, fill) in enumerate((("CHRG", "R4", "D1", "черв.", "#ff8080"),
                                            ("STDBY", "R5", "D2", "зел.", "#80ff80"))):
    lx = 1470 + i * 90
    pwr(lx, 235, "VBUS"); wire((lx, 235), (lx, 240))
    res_v(lx, 240, rr, "1k")
    led_v(lx, 320, dd, col, fill)
    wire((lx, 400), (lx, 410)); label(lx, 410, nm, "left") if False else None
    text(lx, 425, nm, 12, "middle", "#604000", True)
text(1120, 455, "Є USB: Q1 закритий, живлення від VBUS через D3.", 11, "start", "#444")
text(1120, 470, "Нема USB: Q1 відкритий (R6 тягне затвор на GND), живлення від акумулятора.", 11, "start", "#444")

# ================= 4. ESP32-C3 =================
block(30, 500, 800, 830, "4. Мікроконтролер ESP32-C3-MINI-1 (Wi-Fi/BLE, вбудований USB-JTAG)")
U3 = ic(300, 580, 260, "U3", "ESP32-C3-MINI-1-N4",
        left=[(3, "3V3"), (8, "EN"), (23, "IO9/BOOT"), (22, "IO8"), (5, "IO2"),
              (30, "IO20/RXD0"), (31, "IO21/TXD0")],
        right=[(12, "IO0/ADC1_0"), (13, "IO1/ADC1_1"), (6, "IO3"), (18, "IO4"), (19, "IO5"),
               (20, "IO6"), (21, "IO7"), (16, "IO10"), (26, "IO18/USB_D-"), (27, "IO19/USB_D+")],
        bottom=[("1,2,11,14,36–53", "GND")])
nets_r = ["LDR_ADC", "VBAT_ADC", "LED1", "LED2", "LED3", "LED4", "LED5", "LED6", "USB_D-", "USB_D+"]
for nm, net in zip(["IO0/ADC1_0", "IO1/ADC1_1", "IO3", "IO4", "IO5", "IO6", "IO7", "IO10",
                    "IO18/USB_D-", "IO19/USB_D+"], nets_r):
    x, y = U3[nm]; wire((x, y), (x + 20, y)); label(x + 20, y, net)
nets_l = [("3V3", "+3V3"), ("EN", "EN"), ("IO9/BOOT", "BOOT"), ("IO8", "IO8"), ("IO2", "IO2"),
          ("IO20/RXD0", "RXD0"), ("IO21/TXD0", "TXD0")]
for nm, net in nets_l:
    x, y = U3[nm]; wire((x, y), (x - 20, y)); label(x - 20, y, net, "left")
x, y = U3["GND"]; wire((x, y), (x, y + 10)); gnd(x, y + 10)

# підтримка МК
yb0 = 1080
text(45, yb0 - 10, "Розв'язка живлення, скидання, BOOT, підтяжки, UART", 12, "start", "#555", True)
# C5 C6
pwr(70, yb0 + 20, "+3V3"); wire((70, yb0 + 20), (70, yb0 + 40), (130, yb0 + 40)); dot(70, yb0 + 40)
for xx, rr, vv in ((70, "C5", "10µF"), (130, "C6", "100nF")):
    cap_v(xx, yb0 + 40, rr, vv); wire((xx, yb0 + 100), (xx, yb0 + 200)); gnd(xx, yb0 + 200)
wire((70, yb0 + 180), (130, yb0 + 180), (130, yb0 + 100)) if False else None
# EN: R7 до 3V3, C7 та SW3 на GND
ex = 260
pwr(ex, yb0 + 20, "+3V3"); wire((ex, yb0 + 20), (ex, yb0 + 30)); res_v(ex, yb0 + 30, "R7", "10k")
wire((ex, yb0 + 110), (ex, yb0 + 125)); dot(ex, yb0 + 125)
label(ex - 10, yb0 + 125, "EN", "left"); wire((ex, yb0 + 125), (ex - 10, yb0 + 125))
wire((ex, yb0 + 125), (ex, yb0 + 135)); cap_v(ex, yb0 + 135, "C7", "1µF"); wire((ex, yb0 + 195), (ex, yb0 + 200)); gnd(ex, yb0 + 200)
wire((ex, yb0 + 125), (ex + 60, yb0 + 125)); button_v(ex + 60, yb0 + 125, "SW3", "RESET"); wire((ex + 60, yb0 + 185), (ex + 60, yb0 + 200)); gnd(ex + 60, yb0 + 200)
# BOOT
bx = 440
pwr(bx, yb0 + 20, "+3V3"); wire((bx, yb0 + 20), (bx, yb0 + 30)); res_v(bx, yb0 + 30, "R8", "10k")
wire((bx, yb0 + 110), (bx, yb0 + 125)); dot(bx, yb0 + 125)
wire((bx, yb0 + 125), (bx - 10, yb0 + 125)); label(bx - 10, yb0 + 125, "BOOT", "left")
button_v(bx, yb0 + 125, "SW2", "BOOT / режим"); wire((bx, yb0 + 185), (bx, yb0 + 200)); gnd(bx, yb0 + 200)
# IO8, IO2 підтяжки
for i, (net, rr) in enumerate((("IO8", "R9"), ("IO2", "R10"))):
    px = 565 + i * 60
    pwr(px, yb0 + 20, "+3V3"); wire((px, yb0 + 20), (px, yb0 + 30)); res_v(px, yb0 + 30, rr, "10k")
    wire((px, yb0 + 110), (px, yb0 + 150)); label(px, yb0 + 150, net, "left") if False else None
    text(px, yb0 + 166, net, 12, "middle", "#604000", True)
# UART J3
J3 = ic(770, yb0 + 40, 50, "J3", "UART 4P", left=[(1, "+3V3"), (2, "TX"), (3, "RX"), (4, "GND")], sp=26)
for nm, net in (("+3V3", "+3V3"), ("TX", "TXD0"), ("RX", "RXD0")):
    x, y = J3[nm]; wire((x, y), (x - 10, y)); label(x - 10, y, net, "left")
x, y = J3["GND"]; wire((x, y), (x - 10, y), (x - 10, yb0 + 200)); gnd(x - 10, yb0 + 200)
text(45, 1315, "IO8, IO2 — strapping-піни (підтягнуті до 3.3 В). BOOT (IO9) також кнопка зміни режиму. Прошивка через USB-C (USB Serial/JTAG).", 11, "start", "#444")

# ================= 5. Датчики =================
block(850, 500, 250, 830, "5. Датчики")
sx = 930
text(860, 545, "Освітленість", 12, "start", "#555", True)
pwr(sx, 580, "+3V3"); wire((sx, 580), (sx, 590)); res_v(sx, 590, "R11", "10k")
wire((sx, 670), (sx, 690)); dot(sx, 690); wire((sx, 690), (1000, 690)); label(1000, 690, "LDR_ADC") if False else None
wire((1000, 690), (1010, 690)); label(1010, 690, "LDR", "right") if False else None
ldr_v(sx, 690, "LDR1", "GL5528")
wire((sx, 770), (sx, 800)); gnd(sx, 800)
dot(1000, 690); cap_v(1000, 700, "C8", "100nF"); wire((1000, 690), (1000, 700)); wire((1000, 760), (1000, 800)); gnd(1000, 800)
text(1000, 680, "LDR_ADC", 12, "middle", "#604000", True)
text(860, 840, "Темно → R(LDR)↑ → U↑", 11, "start", "#444")

text(860, 900, "Напруга акумулятора", 12, "start", "#555", True)
label(sx, 940, "VBAT", "left") if False else None
pwr(sx, 940, "VBAT"); wire((sx, 940), (sx, 950)); res_v(sx, 950, "R12", "100k")
wire((sx, 1030), (sx, 1050)); dot(sx, 1050); res_v(sx, 1050, "R13", "100k"); wire((sx, 1130), (sx, 1160)); gnd(sx, 1160)
wire((sx, 1050), (1000, 1050)); cap_v(1000, 1060, "C9", "100nF"); wire((1000, 1050), (1000, 1060)); wire((1000, 1120), (1000, 1160)); gnd(1000, 1160)
dot(1000, 1050); text(1000, 1040, "VBAT_ADC", 12, "middle", "#604000", True)
text(860, 1200, "U_ADC = VBAT / 2", 11, "start", "#444")
text(860, 1218, "(4.2 В → 2.1 В)", 11, "start", "#444")

# ================= 6. Світлодіоди =================
block(1120, 500, 850, 830, "6. Гірлянда: 6 ШІМ-каналів × 2 світлодіоди (12 LED)")
colors = [("черв.", "#ff8080", "150"), ("зел.", "#80ff80", "100"), ("жовт.", "#ffff80", "150"),
          ("син.", "#8080ff", "100"), ("біл.", "#f0f0f0", "100"), ("помар.", "#ffc080", "150")]
rn = 14; dn = 4; qn = 2
for ch in range(6):
    col_i, row_i = ch % 3, ch // 3
    cx = 1130 + col_i * 280
    y0 = 520 + row_i * 400
    name, fill, rv = colors[ch]
    xa, xb = cx + 160, cx + 225
    pwr((xa + xb) // 2, y0 + 35, "VSW"); wire(((xa + xb) // 2, y0 + 35), ((xa + xb) // 2, y0 + 45))
    wire((xa, y0 + 45), (xb, y0 + 45)); dot((xa + xb) // 2, y0 + 45)
    for xx in (xa, xb):
        res_v(xx, y0 + 45, f"R{rn}", f"{rv}Ω"); rn += 1
        led_v(xx, y0 + 125, f"D{dn}", name, fill); dn += 1
        wire((xx, y0 + 205), (xx, y0 + 220))
    wire((xa, y0 + 220), (xb, y0 + 220))
    qx = (xa + xb) // 2 + 0
    dot(qx, y0 + 220)
    g, dtop, sbot = mosfet(qx, y0 + 270, f"Q{qn}", "AO3400 (N)"); qn += 1
    wire((qx, y0 + 220), dtop)
    wire(sbot, (qx, y0 + 330)); gnd(qx, y0 + 330)
    gx, gy = g
    wire(g, (gx - 10, gy)); dot(gx - 10, gy)
    res_v(gx - 10, gy, f"R{rn+1}", "100k"); wire((gx - 10, gy + 80), (gx - 10, gy + 90)); gnd(gx - 10, gy + 90)
    res_h(gx - 90, gy, f"R{rn}", "100Ω"); rn += 2
    wire((gx - 90, gy), (gx - 100, gy)); label(gx - 100, gy, f"LED{ch+1}", "left")
text(1130, 1318, "Аноди LED від VSW (3.0–4.7 В). Струм ≈ 10–15 мА на світлодіод. Ключі AO3400 керуються ШІМ 5 кГц від ESP32-C3.", 11, "start", "#444")

# ================= штамп =================
tx, ty = 1300, 1345
add(f'<rect x="{tx}" y="{ty}" width="670" height="135" fill="#f8f8ff" stroke="#000" stroke-width="2"/>')
line(tx, ty + 45, tx + 670, ty + 45, "#000", 1.5); line(tx, ty + 90, tx + 670, ty + 90, "#000", 1.5)
line(tx + 420, ty + 45, tx + 420, ty + 135, "#000", 1.5)
text(tx + 10, ty + 30, TITLE, 18, "start", "#000", True)
text(tx + 10, ty + 73, f"Автор: {AUTHOR}, {GROUP}", 14, "start", "#000")
text(tx + 10, ty + 118, "Схема електрична принципова, ред. 1.0", 13, "start", "#000")
text(tx + 430, ty + 73, f"Дата: {DATE}", 14, "start", "#000")
text(tx + 430, ty + 118, "СКБ «СКАЙ» · Аркуш 1/1", 14, "start", "#000")

# легенда мережевих міток
text(40, 1365, "Кола з однаковими мітками (VBUS, VBAT, VSW, +3V3, LED1…LED6, USB_D±, LDR_ADC, VBAT_ADC, EN, BOOT, CHRG, STDBY) з'єднані між собою.", 12, "start", "#333")
text(40, 1385, "VSYS — після автоматичного вибору джерела; VSW — після вимикача SW1.", 12, "start", "#333")

add("</svg>")

here = os.path.dirname(os.path.abspath(__file__))
dst = os.path.join(here, "..", "hardware", "schematic.svg")
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(dst, "w", encoding="utf-8") as f:
    f.write("\n".join(o for o in out if o))
print("written", dst)
