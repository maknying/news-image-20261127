#!/usr/bin/env python3
"""The World in One Page -- Friday 27 November 2026.

Renders a one-page newspaper front page (1024x1024 PNG) summing up the
world news of 27 November 2026: 45 verified stories from seven regions,
a lead story and a by-the-numbers strip.

Pure Python 3.13 standard library only. No network access at runtime,
no external fonts or images: text is drawn with a built-in 5x7 bitmap
font and the PNG is encoded by hand (zlib + struct). The output is fully
deterministic: two runs write byte-identical files.

Usage:
    python3 main.py
    MAKEFUN_OUTPUT_DIR=/some/dir python3 main.py   # writes entry.png there
    (without the env var it writes ./out/entry.png)
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 242, 231)   # warm newsprint
INK = (18, 18, 18)
RED = (156, 22, 22)
DARKRED = (120, 16, 16)
GREY = (96, 90, 80)
RULE = (70, 66, 58)
LIGHT = (226, 219, 203)   # hairline / box fill
BLUE = (28, 52, 96)

# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph: 7 strings of 5 bits ("1" = ink). Uppercase ASCII only;
# the page is set entirely in capitals, newspaper style.
def _g(*rows):
    return rows

FONT = {
    "A": _g("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": _g("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": _g("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": _g("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": _g("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": _g("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": _g("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": _g("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": _g("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": _g("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": _g("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": _g("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": _g("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": _g("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": _g("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": _g("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": _g("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": _g("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": _g("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": _g("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": _g("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": _g("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": _g("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": _g("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": _g("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": _g("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": _g("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": _g("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": _g("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": _g("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": _g("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": _g("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": _g("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": _g("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": _g("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": _g("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": _g("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": _g("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": _g("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": _g("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": _g("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": _g("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": _g("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": _g("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": _g("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': _g("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": _g("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": _g("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": _g("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": _g("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": _g("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": _g("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": _g("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": _g("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": _g("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": _g("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "_": _g("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# Fallbacks for characters outside the table (should not occur: all page
# text is plain ASCII capitals).
def _norm(text):
    out = []
    for ch in text.upper():
        if ch in FONT:
            out.append(ch)
        elif ch == "\u2019":
            out.append("'")
        elif ch in "\u2013\u2014":
            out.append("-")
        else:
            out.append(" ")
    return "".join(out)


# --- canvas ------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def text(self, x, y, s, scale, color, bold=False):
        s = _norm(s)
        cx = x
        for ch in s:
            glyph = FONT[ch]
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + col * scale + 1, y + row * scale,
                                      scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(_norm(s)) * 6 * scale

    def text_center(self, y, s, scale, color, bold=False, cx_mid=None):
        mid = self.w // 2 if cx_mid is None else cx_mid
        x = mid - self.text_w(s, scale) // 2
        return self.text(x, y, s, scale, color, bold)


def wrap(text, max_chars):
    """Greedy word wrap; returns list of lines, each <= max_chars chars."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --- the news ------------------------------------------------------------------
# (region, headline) -- headlines carry the key fact; kept short enough to
# fit two lines in a 320px column at scale 2 (~26 chars per line).
REGIONS = [
    ("UNITED STATES", [
        "TRUMP TO PUTIN: PULL BACK ALL AGGRESSION IN EUROPE",
        "TRUMP CRIES 'FAKE' AS Q3 GDP REVISED UP TO 4.3%",
        "US PLANS NEW TARIFFS OF UP TO 20% ON 14 PARTNERS",
        "MACY'S 100TH THANKSGIVING PARADE POSTPONED BY STORM",
        "ARMY DETONATES LEAD-AZIDE STOCKPILE IN IOWA",
        "CDC: 9 MEASLES DEATHS, 6,039 CASES IN US THIS YEAR",
        "HUAWEI CONVICTED ON 10 COUNTS IN US TRIAL",
        "NVIDIA: HUANG BACK AS CEO; S&P PUTS RATING ON WATCH",
        "FCC CLEARS SPACEX TO DEPLOY 1 MILLION SATELLITES",
    ]),
    ("RUSSIA & UKRAINE", [
        "TRUMP AND NATO CHIEF: RUSSIA MUST NOT WIDEN WAR",
        "BLACKOUT PLUNGES RUSSIAN-HELD CRIMEA INTO DARKNESS",
        "UKRAINE HITS AIRBASE, DAMAGES FIVE RUSSIAN JETS",
        "ZELENSKY WARNS OF IMMINENT STRIKE ON POWER GRID",
        "BOEHLY-LED GROUP TO BUY LUKOIL'S GLOBAL ASSETS",
        "34 NATIONS: RUSSIA MUST STOP TEAR GAS IN UKRAINE",
    ]),
    ("CHINA", [
        "CHINA REJECTS US PLAN FOR EXTRA 20% TARIFF",
        "TIANGONG WELCOMES FIRST FOREIGN ASTRONAUT",
        "CHINA SETS 2030 TARGETS FOR 6G NETWORKS",
        "BEIJING, SHANGHAI, NANJING TOP SCIENCE CITIES",
        "CHINA UNVEILS 2026-2030 SERVICES TRADE PLAN",
        "CHINA PROTESTS JAPAN SHIPS NEAR DIAOYU DAO",
    ]),
    ("INDONESIA", [
        "WEST JAVA MINE FLOOD: 9 DEAD, 17 STILL MISSING",
        "BMKG WARNS BALI OF EXTREME WEATHER TO 30 NOV",
        "INDONESIA'S ECONOMY GREW 5.47% IN Q3 2026",
        "PRABOWO ORDERS GARUDA REVAMP INTO WORLD-CLASS",
        "1,502 DEPARTURES HELD; 21 FEARED MERCENARIES",
        "MPR SETS 11 DEC VOTE FOR VACANT VICE PRESIDENCY",
    ]),
    ("EUROPE", [
        "EU LEADERS OPEN 2028-2034 BUDGET SUMMIT",
        "UK NET MIGRATION LOWEST SINCE 1997",
        "DEPARDIEU TO STAND TRIAL OVER ALLEGED 2018 RAPE",
        "TANKER CAPSIZES OFF IBIZA; ONE DEAD, OIL FEARED",
        "GERMANY ARRESTS TWO OVER SYNAGOGUE PLOT",
        "BELGIUM OPENS EUROPE'S BIGGEST SATELLITE FACTORY",
    ]),
    ("MIDDLE EAST", [
        "IRANIAN DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS",
        "ISRAELI STRIKES KILL 10 IN GAZA; HAMAS WEIGHS REPLY",
        "ISRAEL KILLS HAMAS DEPUTY EDUCATION MINISTER",
        "HOUTHIS CLAIM STRIKES ON RIYADH AND RAS TANURA",
        "IRAN DENIES KUWAIT STRIKE, CRIES 'FALSE FLAG'",
    ]),
    ("ASIA-PACIFIC & THE WORLD", [
        "CONGO EBOLA OUTBREAK PASSES 12,000 CASES",
        "NZ FINAL COUNT: COALITION HOLDS 67 OF 131 SEATS",
        "KIM VOWS MORE NUCLEAR WEAPONS, SNUBS TRUMP",
        "GUKESH AND SINDAROV DRAW GAME 3 OF CHESS FINAL",
        "SINNER OUT OF AUSTRALIAN OPEN 2027 WITH KNEE INJURY",
        "GUINEA-BISSAU JUNTA POSTPONES VOTE TO 2028",
        "FIRE AT BANGKOK REFINERY INJURES SEVERAL",
    ]),
]

NUMBERS = [
    ("4.3%", "US Q3 GDP"),
    ("6,039", "MEASLES CASES"),
    ("12,021", "EBOLA IN CONGO"),
    ("67/131", "NZ SEATS"),
    ("1M", "SATELLITES"),
]

LEAD_HEAD = ["TRUMP TELLS PUTIN:", "PULL BACK ALL AGGRESSION"]
LEAD_DECK = ("PRESIDENT URGES PUTIN TO END 'MILITARY AGGRESSION' IN EUROPE "
             "AND HOPES FOR A QUICK UKRAINE DEAL")

# --- layout --------------------------------------------------------------------
MARGIN = 24
COL_W = 320
COL_GAP = 16
COL_X = [MARGIN, MARGIN + COL_W + COL_GAP, MARGIN + 2 * (COL_W + COL_GAP)]
BODY_TOP = 306
BODY_BOTTOM = 986
LINE_H = 16          # body headline line height at scale 2
ITEM_GAP = 7
HEADER_H = 26


def render():
    c = Canvas(W, H, PAPER)

    # ---- masthead ----
    c.text_center(26, "THE WORLD IN ONE PAGE", 5, INK, bold=True)
    c.hline(MARGIN, 76, W - 2 * MARGIN, INK, 4)
    c.hline(MARGIN, 83, W - 2 * MARGIN, INK, 1)
    c.text_center(92, "FRIDAY, 27 NOVEMBER 2026  -  45 STORIES FROM SEVEN REGIONS",
                  2, GREY, bold=True)
    c.hline(MARGIN, 112, W - 2 * MARGIN, RED, 3)

    # ---- lead story ----
    c.rect(MARGIN, 124, 140, 20, RED)
    c.text(MARGIN + 10, 128, "LEAD STORY", 2, PAPER, bold=True)
    y = 150
    for line in LEAD_HEAD:
        c.text_center(y, line, 3, INK, bold=True)
        y += 25
    for line in wrap(LEAD_DECK, 78):
        c.text_center(y + 2, line, 2, GREY, bold=True)
        y += 15
    c.hline(MARGIN, 236, W - 2 * MARGIN, RULE, 1)

    # ---- by-the-numbers strip ----
    strip_y, strip_h = 246, 50
    box_w = (W - 2 * MARGIN) // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        x0 = MARGIN + i * box_w
        if i:
            c.vline(x0, strip_y + 4, strip_h - 8, LIGHT, 2)
        c.text_center(strip_y, num, 3, DARKRED, bold=True,
                      cx_mid=x0 + box_w // 2)
        c.text_center(strip_y + 26, label, 2, GREY, bold=False,
                      cx_mid=x0 + box_w // 2)
    c.hline(MARGIN, 300, W - 2 * MARGIN, INK, 2)

    # ---- body: three columns, flowing ----
    col, y = 0, BODY_TOP
    max_chars = COL_W // 12  # scale-2 char advance is 12px

    def need(lines):
        """Move to the next column if `lines` body lines do not fit."""
        nonlocal col, y
        h = lines * LINE_H + ITEM_GAP
        if y + h > BODY_BOTTOM and col < 2:
            col += 1
            y = BODY_TOP
        return y

    for region, items in REGIONS:
        # region header (keep with at least the first item)
        hy = need(2)
        c.rect(COL_X[col], hy + 2, 10, 10, RED)
        c.text(COL_X[col] + 16, hy, region, 2, DARKRED, bold=True)
        c.hline(COL_X[col], hy + 18, COL_W, LIGHT, 2)
        y = hy + HEADER_H
        for headline in items:
            lines = wrap(headline, max_chars)
            iy = need(len(lines))
            ly = iy
            for line in lines:
                c.text(COL_X[col], ly, line, 2, INK, bold=True)
                ly += LINE_H
            y = ly + ITEM_GAP

    # ---- footer ----
    c.hline(MARGIN, 994, W - 2 * MARGIN, INK, 2)
    c.text_center(1004, "SOURCES: REUTERS, BBC, NYT, CAIXIN, ANTARA AND OTHERS - 27 NOV 2026",
                  1, GREY)
    return c


# --- PNG encoding (deterministic) -----------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(canvas.h):
        raw.append(0)  # filter: none
        start = yy * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(".", "out")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} ({len(png)} bytes)")


if __name__ == "__main__":
    main()
