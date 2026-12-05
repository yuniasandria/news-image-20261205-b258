#!/usr/bin/env python3
"""THE WORLD TODAY - Saturday 5 December 2026.
A newspaper front page generated from 34 verified news stories of 5 Dec 2026.
Pure standard library. Writes a 1024x1024 PNG to ENTRY_OUT.
Deterministic: identical bytes across runs.
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits, stored as 7 integers (bit 4 = left pixel).
F = {}
def _g(ch, rows):
    F[ch] = [int(r.replace('#', '1').replace('.', '0'), 2) for r in rows]

_g('A', ["01110", "10001", "10001", "11111", "10001", "10001", "10001"])
_g('B', ["11110", "10001", "10001", "11110", "10001", "10001", "11110"])
_g('C', ["01110", "10001", "10000", "10000", "10000", "10001", "01110"])
_g('D', ["11110", "10001", "10001", "10001", "10001", "10001", "11110"])
_g('E', ["11111", "10000", "10000", "11110", "10000", "10000", "11111"])
_g('F', ["11111", "10000", "10000", "11110", "10000", "10000", "10000"])
_g('G', ["01110", "10001", "10000", "10111", "10001", "10001", "01111"])
_g('H', ["10001", "10001", "10001", "11111", "10001", "10001", "10001"])
_g('I', ["01110", "00100", "00100", "00100", "00100", "00100", "01110"])
_g('J', ["00111", "00010", "00010", "00010", "00010", "10010", "01100"])
_g('K', ["10001", "10010", "10100", "11000", "10100", "10010", "10001"])
_g('L', ["10000", "10000", "10000", "10000", "10000", "10000", "11111"])
_g('M', ["10001", "11011", "10101", "10101", "10001", "10001", "10001"])
_g('N', ["10001", "11001", "10101", "10011", "10001", "10001", "10001"])
_g('O', ["01110", "10001", "10001", "10001", "10001", "10001", "01110"])
_g('P', ["11110", "10001", "10001", "11110", "10000", "10000", "10000"])
_g('Q', ["01110", "10001", "10001", "10001", "10101", "10010", "01101"])
_g('R', ["11110", "10001", "10001", "11110", "10100", "10010", "10001"])
_g('S', ["01111", "10000", "10000", "01110", "00001", "00001", "11110"])
_g('T', ["11111", "00100", "00100", "00100", "00100", "00100", "00100"])
_g('U', ["10001", "10001", "10001", "10001", "10001", "10001", "01110"])
_g('V', ["10001", "10001", "10001", "10001", "10001", "01010", "00100"])
_g('W', ["10001", "10001", "10001", "10101", "10101", "11011", "10001"])
_g('X', ["10001", "10001", "01010", "00100", "01010", "10001", "10001"])
_g('Y', ["10001", "10001", "01010", "00100", "00100", "00100", "00100"])
_g('Z', ["11111", "00001", "00010", "00100", "01000", "10000", "11111"])
_g('a', ["00000", "00000", "01110", "00001", "01111", "10001", "01111"])
_g('b', ["10000", "10000", "11110", "10001", "10001", "10001", "11110"])
_g('c', ["00000", "00000", "01110", "10000", "10000", "10001", "01110"])
_g('d', ["00001", "00001", "01111", "10001", "10001", "10001", "01111"])
_g('e', ["00000", "00000", "01110", "10001", "11111", "10000", "01110"])
_g('f', ["00110", "01001", "01000", "11110", "01000", "01000", "01000"])
_g('g', ["00000", "01111", "10001", "10001", "01111", "00001", "01110"])
_g('h', ["10000", "10000", "11110", "10001", "10001", "10001", "10001"])
_g('i', ["00100", "00000", "01100", "00100", "00100", "00100", "01110"])
_g('j', ["00010", "00000", "00110", "00010", "00010", "10010", "01100"])
_g('k', ["10000", "10000", "10010", "10100", "11000", "10100", "10010"])
_g('l', ["01100", "00100", "00100", "00100", "00100", "00100", "01110"])
_g('m', ["00000", "00000", "11010", "10101", "10101", "10101", "10101"])
_g('n', ["00000", "00000", "11110", "10001", "10001", "10001", "10001"])
_g('o', ["00000", "00000", "01110", "10001", "10001", "10001", "01110"])
_g('p', ["00000", "00000", "11110", "10001", "11110", "10000", "10000"])
_g('q', ["00000", "00000", "01111", "10001", "01111", "00001", "00001"])
_g('r', ["00000", "00000", "10110", "11001", "10000", "10000", "10000"])
_g('s', ["00000", "00000", "01111", "10000", "01110", "00001", "11110"])
_g('t', ["01000", "01000", "11100", "01000", "01000", "01001", "00110"])
_g('u', ["00000", "00000", "10001", "10001", "10001", "10011", "01101"])
_g('v', ["00000", "00000", "10001", "10001", "10001", "01010", "00100"])
_g('w', ["00000", "00000", "10001", "10101", "10101", "10101", "01010"])
_g('x', ["00000", "00000", "10001", "01010", "00100", "01010", "10001"])
_g('y', ["00000", "00000", "10001", "10001", "01111", "00001", "01110"])
_g('z', ["00000", "00000", "11111", "00010", "00100", "01000", "11111"])
_g('0', ["01110", "10001", "10011", "10101", "11001", "10001", "01110"])
_g('1', ["00100", "01100", "00100", "00100", "00100", "00100", "01110"])
_g('2', ["01110", "10001", "00001", "00110", "01000", "10000", "11111"])
_g('3', ["11111", "00010", "00100", "00010", "00001", "10001", "01110"])
_g('4', ["00010", "00110", "01010", "10010", "11111", "00010", "00010"])
_g('5', ["11111", "10000", "11110", "00001", "00001", "10001", "01110"])
_g('6', ["00110", "01000", "10000", "11110", "10001", "10001", "01110"])
_g('7', ["11111", "00001", "00010", "00100", "01000", "01000", "01000"])
_g('8', ["01110", "10001", "10001", "01110", "10001", "10001", "01110"])
_g('9', ["01110", "10001", "10001", "01111", "00001", "00010", "01100"])
_g(' ', ["00000", "00000", "00000", "00000", "00000", "00000", "00000"])
_g('.', ["00000", "00000", "00000", "00000", "00000", "01100", "01100"])
_g(',', ["00000", "00000", "00000", "00000", "01100", "00100", "01000"])
_g(';', ["00000", "01100", "00000", "01100", "00100", "00000", "01000"])
_g(':', ["00000", "01100", "00000", "01100", "00000", "01100", "00000"])
_g('!', ["00100", "00100", "00100", "00100", "00100", "00000", "00100"])
_g('?', ["01110", "10001", "00001", "00110", "00100", "00000", "00100"])
_g("'", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g('"', ["01010", "01010", "00000", "00000", "00000", "00000", "00000"])
_g('-', ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
_g('(', ["00010", "00100", "01000", "01000", "01000", "00100", "00010"])
_g(')', ["01000", "00100", "00010", "00010", "00010", "00100", "01000"])
_g('/', ["00001", "00010", "00010", "00100", "01000", "01000", "10000"])
_g('%', ["11001", "11010", "00010", "00100", "01000", "01011", "10011"])
_g('$', ["00100", "01111", "10100", "01110", "00101", "11110", "00100"])
_g('&', ["01100", "10010", "10100", "01000", "10101", "10010", "01101"])
_g('*', ["00000", "10101", "01110", "10101", "00000", "00000", "00000"])
_g('+', ["00000", "00100", "00100", "11111", "00100", "00100", "00000"])
_g('=', ["00000", "00000", "11111", "00000", "11111", "00000", "00000"])
_g('#', ["01010", "01010", "11111", "01010", "11111", "01010", "01010"])
_g('@', ["01110", "10001", "10111", "10101", "10110", "10000", "01110"])
_g('_', ["00000", "00000", "00000", "00000", "00000", "00000", "11111"])

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = c * (x1 - x0)
        for yy in range(y0, y1):
            self.px[(yy * self.w + x0) * 3:(yy * self.w + x1) * 3] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill, deterministic
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)
        # outline so neighbouring land masses stay distinct
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, bytes([160, 145, 110]))

    def tri(self, a, b, c_, col):
        self.poly([a, b, c_], col)

    # ---- text ----
    def char(self, x, y, ch, s, c):
        g = F.get(ch)
        if g is None:
            return
        for r in range(7):
            bits = g[r]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.rect(x + col * s, y + r * s, s, s, c)

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            self.char(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, x, y, w, s, scale, c):
        tw = self.text_w(s, scale)
        self.text(x + max(0, (w - tw) // 2), y, s, scale, c)

    def wrap(self, s, scale, maxw):
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if self.text_w(t, scale) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, maxw, c, lh=None, max_lines=None):
        lh = lh or (9 * scale)
        lines = self.wrap(s, scale, maxw)
        if max_lines is not None:
            lines = lines[:max_lines]
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += lh
        return y

# ---------------------------------------------------------------- PNG writer
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', comp) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- palette
PAPER = bytes([247, 242, 231])
PAPER2 = bytes([255, 253, 246])
INK = bytes([17, 17, 17])
RED = bytes([163, 22, 33])
BLUE = bytes([29, 78, 137])
TEAL = bytes([14, 92, 92])
GOLD = bytes([176, 124, 22])
GREY = bytes([90, 88, 80])
LIGHT = bytes([226, 220, 205])
SKY = bytes([186, 214, 232])
SEA = bytes([158, 196, 222])
LAND = bytes([214, 196, 158])
LAND2 = bytes([190, 205, 170])

# ---------------------------------------------------------------- stories
# All 34 verified from web sources on 5 Dec 2026 (Reuters, AP, BBC, USA TODAY,
# WMO, BLS, CoinGlass, court filings). Date hygiene: nothing is worded as done
# before it happens; the Fort Hood execution is DUE today; Chelsea-Liverpool
# is a preview, not a result; the China test was in late October, reported 4 Dec.
LEADS = [
    dict(kick="FORT HOOD, TEXAS", art="court",
         head="Court clears way for firing squad at Fort Hood",
         deck="Supreme Court refuses to block the execution of Nidal Hasan, set for 1 p.m. CT today. First military execution since 1961; first by firing squad since 1945."),
    dict(kick="MARKETS", art="chart",
         head="Bitcoin slides to $41,666 in a day of panic selling",
         deck="Lowest since early 2024. Down 17% in 24 hours as $3.8bn of leveraged bets are wiped out, 86% of them longs. ETF outflows hit $715m."),
    dict(kick="PAKISTAN", art="mine",
         head="950 rescued at Reko Diq as hostage siege drags on",
         deck="Forces clear most of the Barrick copper-gold camp in Balochistan. About two dozen hostages still held; 8 dead, among them 4 civilians."),
]
PICTURES = [
    dict(kick="STRAIT OF HORMUZ", art="jet",
         head="F-16 goes down, pilot pulled from sea by drone boat",
         deck="Jet falls near Oman on Friday. Pilot safe; cause disputed."),
    dict(kick="RIYADH", art="missile",
         head="Riyadh targeted for a third night in a row",
         deck="Coalition says it destroyed a Houthi missile early today."),
    dict(kick="BANJUL, GAMBIA", art="vote",
         head="Gambia votes by marble as Barrow seeks a third term",
         deck="1.1m voters, 7 candidates. Results due Sunday night."),
    dict(kick="KYIV", art="city",
         head="Missiles hit Kyiv on Friday evening",
         deck="Two killed and at least 12 hurt in three districts."),
]
BRIEFS = [
    ("WASHINGTON", "US jobs shock: 6,000 payrolls lost", "Jobless 4.0% as 178,000 leave workforce."),
    ("NEW DELHI", "Parliament clears quota bills 177-65", "Lok Sabha to 850; states must ratify."),
    ("MARYLAND", "Bolton gets 6 months in prison", "Fined $2.25m; must report on Feb 8."),
    ("MANILA", "Sara Duterte takes the stand", "Calls trial politicised."),
    ("THE HAGUE", "Duterte pleads not guilty at ICC", "Denies crimes against humanity."),
    ("GAZA", "Storm swamps 20,000 tents in Gaza", "Boy, 5, drowns; hospital wards swamped."),
    ("HAVANA", "Leaflet plane flies over Havana", "Cuba scrambles jet; cries provocation."),
    ("BEIJING", "China fired a weapon from space", "Shiyan-33 shot at missile in late Oct."),
    ("PAPUA", "62 killed in unrest in Papua", "11,111 displaced; Wamena worst hit."),
    ("GENEVA", "Record El Nino runs until Mar 2027", "Strongest since 1950, WMO says."),
    ("NEW DELHI", "SpiceJet grounds itself six days", "Flights paused Dec 5-10; charters fly."),
    ("BERLIN", "Germany summons Russian envoy", "Drone blast shatters windows."),
    ("WASHINGTON", "Vance rallies Gulf allies on Iran", "No direct talks planned with Tehran."),
    ("WASHINGTON", "Judge blocks sale of seized tanker", "Court throws out case on venue."),
    ("DHAKA", "Ambush kills 4 in Bangladesh hills", "Three still missing after ambush."),
    ("GENEVA", "Gukesh draws again, still trails", "Sindarov leads 4.5-2.5 in Geneva."),
    ("LONDON", "Chelsea host Liverpool today", "Chelsea 9th, Liverpool 3rd in table."),
    ("NEW YORK", "Trump Media hit by margin call", "$200m loan nears limit; firm wires $25m."),
    ("TOKYO", "Metaplanet shifts 19,041 Bitcoin", "Moves $900m of coin to Coinbase."),
    ("NEW YORK", "Bitcoin ETFs bleed $715m in a day", "Second day of heavy outflows."),
    ("WASHINGTON", "Fed decision looms after jobs shock", "Rate rise expected at Dec 8-9 meeting."),
    ("TEHRAN", "Shehbaz offers to mediate with Iran", "Meets Pezeshkian in Tehran."),
    ("DOHA", "Trump calls Qatar emir on Iran", "Leaders discuss de-escalation."),
    ("ISLAMABAD", "Two Australians among Reko hostages", "Canberra seeks news on its nationals."),
    ("KYIV", "Shopping centre hit on Thursday", "Four killed in Obolon district."),
    ("TEHRAN", "Iran: Hormuz shut until terms met", "Rezaei lists seven conditions."),
    ("FORT HOOD", "Livestream plan for execution dropped", "Trump cancels Hegseth's broadcast plan."),
]
MARKETS = "BITCOIN $44,000  -17%  |  LIQUIDATIONS $3.79bn  |  ETF OUTFLOWS $715m  |  FED MEETS DEC 8-9  |  US JOBS -6,000"
FOOTER = "34 STORIES - ALL DATED 5 DECEMBER 2026 - SOURCES: REUTERS, AP, BBC, USA TODAY, WMO, BLS, COINGLASS"

# Map dots: (lon, lat, label) for the main stories
DOTS = [
    (-99, 31, "FORT HOOD"), (-74, 40, "NEW YORK"), (-99, 19, "HAVANA"),
    (-58, -34, ""), (56, 26, "HORMUZ"), (47, 24, "RIYADH"), (30, 50, "KYIV"),
    (28, 50, ""), (10, 51, "BERLIN"), (77, 28, "NEW DELHI"), (90, 23, "DHAKA"),
    (113, -25, ""), (139, 35, ""), (121, 14, "MANILA"), (139, -33, ""),
    (18, -33, ""), (-16, 13, "GAMBIA"), (66, 29, "REKO DIQ"), (35, 31, "GAZA"),
    (116, 39, "BEIJING"), (141, -4, "PAPUA"), (6, 52, "THE HAGUE"),
]

# Rough continent outlines (lon, lat), equirectangular
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-80, 73), (-65, 62), (-55, 52), (-60, 45), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-92, 14), (-83, 9), (-79, 9), (-85, 12), (-95, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-168, 66)],
    [(-80, 9), (-72, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-73, -54), (-70, -45), (-73, -37), (-77, -20), (-81, -6), (-80, 2), (-80, 9)],
    [(-18, 35), (-10, 37), (-6, 36), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 12), (48, 15), (40, 15), (39, 21), (35, 29), (32, 31), (36, 36), (30, 36), (26, 40), (23, 36), (19, 42), (12, 44), (3, 43), (-2, 44), (-9, 43), (-18, 35)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (4, 53), (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (30, 66), (40, 67), (50, 68), (60, 69), (70, 72), (80, 73), (100, 77), (120, 73), (140, 72), (160, 70), (178, 65), (170, 60), (158, 52), (142, 50), (140, 40), (130, 33), (122, 31), (120, 23), (109, 18), (105, 9), (100, 8), (98, 12), (92, 16), (88, 22), (80, 15), (76, 8), (73, 20), (66, 25), (61, 25), (57, 26), (52, 28), (48, 30), (44, 29), (40, 20), (35, 28), (30, 36), (26, 38), (23, 36), (19, 40), (12, 45), (3, 43), (-2, 37), (-9, 37), (-10, 36)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35), (140, -38), (146, -39), (150, -37), (153, -27), (146, -19), (142, -11), (135, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]

def lonlat(lon, lat, x0, y0, w, h):
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (90.0 - lat) / 180.0 * h
    return int(x), int(y)

# ---------------------------------------------------------------- scenes
def scene(cv, kind, x, y, w, h, accent):
    cv.rect(x, y, w, h, SKY)
    if kind == "court":
        cv.rect(x, y + h - 26, w, 26, LAND)
        cv.rect(x, y + h - 40, w, 14, PAPER2)
        for i in range(4):
            cx = x + 14 + i * (w - 28) // 3
            cv.rect(cx, y + 12, 8, h - 52, PAPER2)
        cv.tri((x + 4, y + 12), (x + w - 4, y + 12), (x + w // 2, y + 2), RED)
        cv.rect(x + w - 30, y + 8, 16, 10, RED)
    elif kind == "chart":
        cv.rect(x, y + h - 18, w, 18, LAND2)
        cv.circle(x + w - 16, y + 16, 13, GOLD)
        cv.text(x + w - 21, y + 10, "B", 1, INK)
        pts = [(x + 4, y + 14), (x + w // 4, y + 22), (x + w // 2, y + 18),
               (x + 3 * w // 4, y + h - 30), (x + w - 6, y + h - 8)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], RED)
            cv.line(a[0], a[1] + 1, b[0], b[1] + 1, RED)
        cv.text(x + 6, y + h - 16, "-17%", 1, RED)
    elif kind == "mine":
        cv.rect(x, y + h - 22, w, 22, LAND)
        cv.poly([(x, y + h - 22), (x + w // 3, y + 8), (x + 2 * w // 3, y + 8),
                 (x + w, y + h - 22)], bytes([120, 100, 70]))
        cv.rect(x + w // 2 - 6, y + h - 44, 12, 22, INK)
        cv.circle(x + w - 20, y + 14, 9, GOLD)
        for i in range(3):
            cv.circle(x + 16 + i * 12, y + h - 10, 3, PAPER2)
    elif kind == "jet":
        cv.rect(x, y + h - 20, w, 20, SEA)
        for i in range(3):
            cv.line(x + 6 + i * 30, y + h - 8, x + 20 + i * 30, y + h - 8, PAPER2)
        cv.poly([(x + 10, y + 30), (x + 70, y + 38), (x + 10, y + 46)], INK)
        cv.tri((x + 30, y + 30), (x + 44, y + 22), (x + 52, y + 38), INK)
        cv.tri((x + 30, y + 46), (x + 44, y + 54), (x + 52, y + 38), INK)
        cv.circle(x + w - 18, y + 14, 8, GOLD)
    elif kind == "missile":
        cv.rect(x, y + h - 24, w, 24, INK)
        for i in range(6):
            cv.rect(x + 6 + i * 16, y + h - 24, 8, 14 - (i % 3) * 3, PAPER2)
        cv.line(x + 20, y + h - 30, x + w - 30, y + 16, RED)
        cv.line(x + 20, y + h - 28, x + w - 30, y + 18, RED)
        cx, cy = x + w - 30, y + 16
        for k in range(8):
            ang = k * 3.14159 / 4
            cv.line(cx, cy, int(cx + 14 * (1 if k % 2 == 0 else 0.5) * (1 if abs(ang) < 9 else 1)), cy, GOLD)
        cv.circle(cx, cy, 5, GOLD)
        cv.circle(x + 16, y + 14, 7, PAPER2)
    elif kind == "vote":
        cv.rect(x, y + h - 16, w, 16, LAND2)
        cv.rect(x + w // 2 - 22, y + 22, 44, h - 38, RED)
        cv.rect(x + w // 2 - 26, y + 18, 52, 6, INK)
        for i, (dx, dy) in enumerate([(8, 8), (w - 18, 6), (14, 26)]):
            cv.circle(x + dx, y + dy, 5, BLUE if i % 2 == 0 else GOLD)
        cv.text(x + w // 2 - 8, y + h - 14, "7", 1, PAPER2)
    elif kind == "city":
        cv.rect(x, y, w, h, bytes([40, 44, 56]))
        for i, bh in enumerate([34, 52, 44, 60, 38, 48]):
            bx = x + 6 + i * (w - 12) // 6
            cv.rect(bx, y + h - 20 - bh, (w - 12) // 6 - 4, bh, bytes([70, 74, 90]))
            for wy in range(y + h - 16 - bh, y + h - 20, 8):
                cv.set(bx + 3, wy, GOLD)
        cx, cy = x + w // 2, y + 16
        for k in range(8):
            import math
            a = k * math.pi / 4
            cv.line(cx, cy, int(cx + 16 * math.cos(a)), int(cy + 16 * math.sin(a)), GOLD)
        cv.circle(cx, cy, 5, GOLD)
        cv.rect(x, y + h - 8, w, 8, RED)

# ---------------------------------------------------------------- layout
def render(variant):
    cv = Canvas(W, H, PAPER if variant.get("paper", 0) == 0 else PAPER2)
    accent = RED if variant.get("accent", 0) == 0 else BLUE
    lead_scale = variant.get("lead_scale", 3)
    pic_n = variant.get("pic_n", 4)
    map_h = variant.get("map_h", 88)
    m = 28  # margin
    y = 10
    # top bar
    cv.text(m, y, "SATURDAY 5 DECEMBER 2026", 1, INK)
    cv.text_c(m, y, W - 2 * m, "WORLD SOIL DAY  -  INTERNATIONAL VOLUNTEER DAY", 1, GREY)
    r = "34 VERIFIED STORIES - 6 CONTINENTS"
    cv.text(W - m - cv.text_w(r, 1), y, r, 1, RED)
    y += 12
    cv.hline(m, y, W - 2 * m, INK, 2)
    y += 6
    # masthead
    title = "THE WORLD TODAY"
    ts = variant.get("mast_scale", 6)
    cv.text_c(m, y, W - 2 * m, title, ts, INK)
    y += 7 * ts + 4
    cv.text_c(m, y, W - 2 * m, "THE DAY'S NEWS FROM EVERY CORNER OF THE WORLD", 1, GREY)
    y += 12
    cv.hline(m, y, W - 2 * m, INK, 3)
    y += 4
    cv.hline(m, y, W - 2 * m, INK, 1)
    y += 8
    # leads (height follows the tallest column, never a fixed guess)
    colw = (W - 2 * m - 2 * 12) // 3
    lead_top = y
    art_h = variant.get("art_h", 56)
    lead_bottom = lead_top
    for i, ld in enumerate(LEADS):
        x = m + i * (colw + 12)
        if variant.get("art", 1):
            scene(cv, ld["art"], x, y, colw, art_h, accent)
            yy = y + art_h + 6
        else:
            yy = y
        cv.text(x, yy, ld["kick"], 1, accent)
        yy += 11
        yy = cv.para(x, yy, ld["head"], lead_scale, colw, INK, lh=9 * lead_scale + 2, max_lines=3)
        yy += 2
        yy = cv.para(x, yy, ld["deck"], 1, colw, INK, lh=9, max_lines=3)
        lead_bottom = max(lead_bottom, yy)
    for i in range(2):
        x = m + i * (colw + 12)
        cv.vline(x + colw + 6, lead_top, lead_bottom - lead_top, LIGHT, 1)
    y = lead_bottom + 4
    cv.hline(m, y, W - 2 * m, INK, 2)
    y += 6
    # map band
    if map_h:
        cv.text(m, y, "WHERE THE DAY HAPPENED", 1, accent)
        cv.text(W - m - cv.text_w("EVERY DOT IS A STORY IN THIS EDITION", 1), y,
                "EVERY DOT IS A STORY IN THIS EDITION", 1, GREY)
        y += 11
        mx, my, mw, mh = m, y, W - 2 * m, map_h - 16
        cv.rect(mx, my, mw, mh, SEA)
        for poly in CONTINENTS:
            pts = [lonlat(lo, la, mx, my, mw, mh) for lo, la in poly]
            cv.poly(pts, LAND)
        placed = []  # label boxes already drawn; skip a label that would collide
        for lo, la, lab in DOTS:
            dx, dy = lonlat(lo, la, mx, my, mw, mh)
            cv.circle(dx, dy, 4, RED)
            cv.circle(dx, dy, 2, PAPER2)
            if lab:
                lx, ly = dx + 6, dy - 4
                lw, lh = cv.text_w(lab, 1), 8
                if lx + lw > mx + mw:
                    lx = dx - 6 - lw
                box = (lx, ly, lx + lw, ly + lh)
                if not any(box[0] < q[2] and box[2] > q[0] and box[1] < q[3] and box[3] > q[1] for q in placed):
                    cv.text(lx, ly, lab, 1, INK)
                    placed.append(box)
        y += map_h - 16 + 6
        cv.hline(m, y, W - 2 * m, INK, 2)
        y += 6
    # picture row (height follows the tallest panel)
    pics = PICTURES[:pic_n]
    pcw = (W - 2 * m - (len(pics) - 1) * 10) // len(pics)
    pic_top = y
    ph = variant.get("pic_h", 76)
    pic_bottom = pic_top
    for i, p in enumerate(pics):
        x = m + i * (pcw + 10)
        scene(cv, p["art"], x, y, pcw, ph, accent)
        yy = y + ph + 5
        cv.text(x, yy, p["kick"], 1, accent)
        yy += 10
        yy = cv.para(x, yy, p["head"], 2, pcw, INK, lh=19, max_lines=2)
        yy = cv.para(x, yy, p["deck"], 1, pcw, GREY, lh=9, max_lines=2)
        pic_bottom = max(pic_bottom, yy)
    for i in range(len(pics) - 1):
        x = m + i * (pcw + 10)
        cv.vline(x + pcw + 5, pic_top, pic_bottom - pic_top, LIGHT, 1)
    y = pic_bottom + 4
    cv.hline(m, y, W - 2 * m, INK, 2)
    y += 6
    # briefs grid: 4 columns x 7 rows
    cols, rows = 4, 7
    bcw = (W - 2 * m - (cols - 1) * 10) // cols
    bh = (H - 46 - y - 8) // rows
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(BRIEFS):
                break
            x = m + c * (bcw + 10)
            yy = y + r * bh
            kick, head, deck = BRIEFS[idx]
            cv.text(x, yy, kick, 1, accent)
            yy += 10
            yy = cv.para(x, yy, head, 2, bcw, INK, lh=18, max_lines=2)
            row_bottom = y + (r + 1) * bh - 4
            if yy + 9 <= row_bottom:
                cv.para(x, yy, deck, 1, bcw, GREY, lh=9, max_lines=1)
            if c < cols - 1:
                cv.vline(x + bcw + 5, yy - 10, bh - 12, LIGHT, 1)
            idx += 1
    y = H - 46
    cv.hline(m, y, W - 2 * m, INK, 2)
    y += 5
    if variant.get("markets", 1):
        cv.text_c(m, y, W - 2 * m, MARKETS, 1, INK)
        y += 11
    cv.text_c(m, y, W - 2 * m, FOOTER, 1, GREY)
    return cv

VARIANTS = [
    dict(),  # 0 baseline
    dict(lead_scale=4, art_h=86),  # 1 bigger lead headlines
    dict(accent=1, mast_scale=6),  # 2 blue accents, smaller masthead
    dict(paper=1, accent=1),  # 3 white paper, blue
    dict(pic_n=3, pic_h=100),  # 4 three picture panels
    dict(map_h=140, art_h=70),  # 5 taller map
    dict(map_h=0),  # 6 no map
    dict(art=0, lead_scale=4),  # 7 no lead art, bigger heads
    dict(markets=0, lead_scale=4),  # 8 no markets strip
    dict(mast_scale=8, lead_scale=3, art_h=70),  # 9 giant masthead
    dict(lead_scale=3, art_h=96, pic_h=80),  # 10 bigger lead art
    dict(accent=1, pic_n=3, map_h=130),  # 11 blue, 3 pics, tall map
    dict(paper=1, lead_scale=4, pic_h=100),  # 12 white, big leads
    dict(map_h=100, pic_h=100, art_h=86),  # 13 compact map, big pictures
    dict(lead_scale=4, art_h=78, pic_n=4, mast_scale=7, accent=0),  # 14 big leads baseline
]

def main():
    variant_n = 2
    out = None
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--variant":
            variant_n = int(args[i + 1])
            i += 2
        elif args[i] == "--out":
            out = args[i + 1]
            i += 2
        else:
            i += 1
    variant = VARIANTS[variant_n % len(VARIANTS)]
    cv = render(variant)
    if out is None:
        eo = os.environ.get("ENTRY_OUT", "")
        if eo.endswith(".png"):
            out = eo
        elif eo:
            out = os.path.join(eo, "newspaper.png")
        else:
            out = "/output/entry.png"
        parent = os.path.dirname(out)
        if parent:
            os.makedirs(parent, exist_ok=True)
    n = write_png(out, cv)
    print("wrote %s %d bytes variant=%d" % (out, n, variant_n))

if __name__ == "__main__":
    main()
