# -*- coding: utf-8 -*-
"""Premium Journal 2027 (Thai, A5) — printable PDF planner/journal."""
import os, datetime, calendar as cal
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---------------------------------------------------------------- fonts
# ฟอนต์ไทยล้วนจากชุด TLWG — มีครบทั้งพยัญชนะ สระ วรรณยุกต์ และตัวเลขไทยในไฟล์เดียว
FD = "/usr/share/fonts/truetype/tlwg"
def reg(name, file): pdfmetrics.registerFont(TTFont(name, os.path.join(FD, file)))
reg("Serif",    "Norasi.ttf")
reg("Serif-B",  "Norasi-Bold.ttf")
reg("Serif-SB", "Norasi-Bold.ttf")
reg("Sans",     "Garuda.ttf")
reg("Sans-L",   "Garuda.ttf")
reg("Sans-M",   "Garuda.ttf")
reg("Sans-B",   "Garuda-Bold.ttf")
reg("Loop",     "Purisa-Bold.ttf")
reg("Loop-R",   "Purisa.ttf")

# ---------------------------------------------------------------- palette
NAVY    = HexColor("#2B3038")
NAVY2   = HexColor("#363D47")
CREAM   = HexColor("#F8F2E7")
CREAM_D = HexColor("#E9DFCC")
PAPER   = HexColor("#FDFBF5")
INK     = HexColor("#332E28")
MUTED   = HexColor("#8C8070")
GOLD    = HexColor("#A6844F")
GOLD_LT = HexColor("#C9B083")
LINE    = HexColor("#DCD2BE")
TINT    = HexColor("#F3EAD8")
WHITE   = HexColor("#FFFFFF")

# ---------------------------------------------------------------- page
W, H = 148*mm, 210*mm
ML, MR = 16*mm, 16*mm
RX = W - MR
MT, MB = 18*mm, 16*mm
CW = W - ML - MR

def bg(c, color=PAPER):
    c.setFillColor(color); c.rect(0, 0, W, H, stroke=0, fill=1)

def is_thai(ch): return "\u0e00" <= ch <= "\u0e7f"

def td(s):
    # แสดงตัวเลขอารบิก (ฟอนต์ไทยรองรับ glyph ตัวเลขอยู่แล้ว)
    return str(s)

def mw(s, tf, lf, size):
    s = td(s)
    return sum(pdfmetrics.stringWidth(ch, tf, size) for ch in s)

def draw_m(c, s, x, y, tf, lf, size, color, align="left", cspace=0):
    s = td(s)
    total = mw(s, tf, lf, size)
    if align == "center": x = x - total / 2
    elif align == "right": x = x - total
    c.setFillColor(color)
    for ch in s:
        c.setFont(tf, size); c.drawString(x, y, ch)
        x += pdfmetrics.stringWidth(ch, tf, size) + cspace
    return total

def wrap(s, tf, lf, size, maxw):
    lines, cur = [], ""
    for ch in s:
        if mw(cur + ch, tf, lf, size) <= maxw: cur += ch
        else: lines.append(cur); cur = ch
    if cur: lines.append(cur)
    return lines

def ornament(c, y, cx=None, w=64*mm, color=GOLD):
    cx = cx or W/2
    c.setStrokeColor(color); c.setLineWidth(0.55)
    c.line(cx - w/2, y, cx - 7*mm, y); c.line(cx + 7*mm, y, cx + w/2, y)
    c.setFillColor(color)
    c.saveState(); c.translate(cx, y + 0.7*mm); c.rotate(45)
    c.rect(-1.5*mm, -1.5*mm, 3*mm, 3*mm, stroke=0, fill=1); c.restoreState()

PAGE = [0]
def footer(c, tag=""):
    c.setStrokeColor(LINE); c.setLineWidth(0.5)
    c.line(ML, 10.2*mm, RX, 10.2*mm)
    c.setFont("Sans-L", 7); c.setFillColor(MUTED)
    c.drawString(ML, 7.4*mm, td("สมุดบันทึก 2570"))
    draw_m(c, tag, RX, 7.4*mm, "Sans-L", "Sans-L", 7, MUTED, align="right")
    c.setFont("Sans-B", 8.5); c.setFillColor(GOLD)
    c.drawCentredString(W/2, 7.4*mm, td(PAGE[0]))

def end_page(c, tag="", show_footer=True):
    if show_footer:
        PAGE[0] += 1; footer(c, tag)
    c.showPage()

def page_header(c, kicker, title, tag_right=""):
    c.setStrokeColor(GOLD_LT); c.setLineWidth(0.6)
    c.line(ML, H - MT + 7*mm, ML + 20*mm, H - MT + 7*mm)
    draw_m(c, kicker, ML, H - MT + 12*mm, "Sans-M", "Sans-M", 8, GOLD)
    draw_m(c, tag_right, RX, H - MT + 12*mm, "Sans-L", "Sans-L", 8, MUTED, align="right")
    draw_m(c, title, ML, H - MT - 2*mm, "Serif-SB", "Serif-SB", 15.5, INK)
    c.setStrokeColor(LINE); c.setLineWidth(0.5)
    c.line(ML, H - MT - 7*mm, RX, H - MT - 7*mm)

# ---------------------------------------------------------------- data
TH_MONTH = ["มกราคม","กุมภาพันธ์","มีนาคม","เมษายน","พฤษภาคม","มิถุนายน",
            "กรกฎาคม","สิงหาคม","กันยายน","ตุลาคม","พฤศจิกายน","ธันวาคม"]
TH_AB = ["ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.","ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."]
WD_AB = ["จ.","อ.","พ.","พฤ.","ศ.","ส.","อา."]
QUOTES = [
    "เริ่มต้นทุกวันด้วยความตั้งใจเล็ก ๆ ที่วางแผนไว้",
    "ความมั่นคงเกิดจากการทำซ้ำในสิ่งดี ๆ อย่างสม่ำเสมอ",
    "ดูแลตัวเองให้ดี เหมือนตัวเองเป็นคนสำคัญที่สุดในชีวิต",
    "วางแผนดีไว้ แต่ก็ยืดหยุ่นได้เมื่อชีวิตมีการเปลี่ยนแปลง",
    "ความก้าวหน้าทีละน้อย ยังดีกว่าการหยุดนิ่งอยู่กับที่",
    "ทบทวนเพื่อปรับตัว อย่าเพิ่งตัดสินตัวเองเร็วเกินไป",
    "พักผ่อนให้พอ เพื่อเดินหน้าต่อได้ยาว ๆ ในปีนี้",
    "ลงมือทำสิ่งที่กลัว ทีละขั้น ทีละวัน แล้วมันจะเล็กลง",
    "ขอบคุณสิ่งเล็ก ๆ ที่ทำให้วันนี้ยังมีค่าเสมอ",
    "เก็บเกี่ยวผลดีจากความตั้งใจที่วางไว้ตั้งแต่ต้นปี",
    "คนรอบข้างคือกำลังใจ จดจำและขอบคุณพวกเขาไว้เสมอ",
    "ปีนี้ผ่านพ้นไปด้วยดี ปีหน้าพร้อมเริ่มต้นสิ่งใหม่ ๆ",
]
TONES = ["#8A9A8B","#A9B6C9","#C9A98A","#B9A8C4","#C49A9A","#9DB8A0",
         "#D0B37E","#A79BC8","#8FA6B8","#C08E7A","#9FA88A","#7E8B9E"]
HABITS_ANNUAL = ["ออกกำลังกาย","อ่านหนังสือ/บทเรียน","นอนหลับพักผ่อนเพียงพอ",
                 "ดื่มน้ำสะอาด","จดสิ่งดี ๆ ทุกวัน","จัดระเบียบสิ่งของ",
                 "ใช้จ่ายอย่างมีแผน","สนทนากับคนที่รัก"]

# ---------------------------------------------------------------- cover
def cover(c):
    bg(c, NAVY)
    c.setStrokeColor(GOLD); c.setLineWidth(1.1)
    c.rect(10*mm, 10*mm, W - 20*mm, H - 20*mm, stroke=1, fill=0)
    c.setLineWidth(0.4)
    c.rect(11.5*mm, 11.5*mm, W - 23*mm, H - 23*mm, stroke=1, fill=0)
    # corner diamonds
    for (cx, cy) in [(10*mm, H-10*mm), (W-10*mm, H-10*mm), (10*mm, 10*mm), (W-10*mm, 10*mm)]:
        c.saveState(); c.translate(cx, cy); c.rotate(45)
        c.setFillColor(GOLD); c.rect(-1.4*mm, -1.4*mm, 2.8*mm, 2.8*mm, stroke=0, fill=1)
        c.restoreState()
    draw_m(c, "สมุดบันทึกและวางแผนรายปี", W/2, H - 36*mm,
           "Sans-L", "Sans-L", 9, GOLD_LT, "center")
    ornament(c, H - 42*mm, w=72*mm, color=GOLD_LT)
    c.setFont("Serif-B", 52); c.setFillColor(GOLD)
    c.drawCentredString(W/2, H - 80*mm, td("2570"))
    draw_m(c, "สมุดบันทึกประจำปี", W/2, H - 95*mm,
           "Serif-B", "Serif-B", 21, CREAM, "center")
    draw_m(c, "พุทธศักราช 2570", W/2, H - 103*mm,
           "Serif", "Serif", 10.5, GOLD_LT, "center")
    ornament(c, H - 110*mm, w=56*mm, color=GOLD_LT)
    draw_m(c, "ตั้งเป้าหมาย  บันทึกทุกวัน  เติบโตทุกเดือน", W/2,
           H - 122*mm, "Loop", "Loop", 11, CREAM_D, "center")
    c.setStrokeColor(GOLD_LT); c.setLineWidth(0.5)
    c.line(ML + 12*mm, 32*mm, W - ML - 12*mm, 32*mm)
    draw_m(c, "1 มกราคม 2570  —  31 ธันวาคม 2570", W/2, 25*mm,
           "Sans-L", "Sans-L", 9, CREAM_D, "center")
    draw_m(c, "ทำทุกวันให้มีความหมาย", W/2, 18*mm,
           "Loop-R", "Loop-R", 9.5, GOLD_LT, "center")
    end_page(c, "", show_footer=False)

# ---------------------------------------------------------------- title page
def title_page(c):
    bg(c)
    ornament(c, H - 40*mm, w=40*mm)
    draw_m(c, "สมุดบันทึกส่วนตัวประจำปี", W/2, H - 52*mm,
           "Sans-L", "Sans-L", 10.5, MUTED, "center")
    c.setFont("Serif-B", 40); c.setFillColor(INK)
    c.drawCentredString(W/2, H - 78*mm, td("2570"))
    draw_m(c, "พุทธศักราช 2570", W/2, H - 88*mm,
           "Serif", "Serif", 13, GOLD, "center")
    ornament(c, H - 96*mm)
    fields = [("จัดทำโดย", "……………………………………………………"),
              ("เป้าหมายใหญ่ที่สุดในปีนี้", "……………………………………………………"),
              ("คนสำคัญที่อยากขอบคุณในปีนี้", "……………………………………………………")]
    y = H - 118*mm
    for label, line in fields:
        draw_m(c, label, ML, y, "Sans-M", "Sans-M", 9.5, GOLD)
        c.setStrokeColor(LINE); c.setLineWidth(0.5)
        c.line(ML, y - 4.5*mm, RX, y - 4.5*mm)
        y -= 22*mm
    draw_m(c, "เขียนทุกวัน  เติมเต็มทุกสัปดาห์  ทบทวนทุกเดือน", W/2, 34*mm,
           "Loop", "Loop", 10.5, MUTED, "center")
    end_page(c, "หน้าชื่อเรื่อง")

# ---------------------------------------------------------------- how to
HOW_TIPS = [
    "เริ่มต้นเดือนด้วยการเขียนเป้าหมายและธีมประจำเดือนในหน้าปกเดือน",
    "วางแผนทุกสัปดาห์ในหน้าสัปดาห์ ตั้งเป้าหมายหลักไม่เกินสามข้อ",
    "บันทึกสั้น ๆ ทุกวัน ทั้งเรื่องงาน ความรู้สึก และสิ่งที่ขอบคุณ",
    "ทบทวนสรุปทุกสิ้นเดือน จดสิ่งที่ภาคภูมิใจและสิ่งที่จะปรับปรุง",
    "ใช้หน้าติดตามนิสัยเพื่อเช็กความสม่ำเสมอของพฤติกรรมที่เลือกทำ",
    "จดความฝันและรายการที่อยากทำไว้ในส่วนท้ายสมุด แล้วทยอยลงมือทำ",
    "ทบทวนอีกครั้งปลายปี แล้วส่งต่อพลังดี ๆ ไปยังปีถัดไป",
]
def how_to(c):
    bg(c)
    page_header(c, "คู่มือใช้งาน", "วิธีใช้สมุดเล่มนี้")
    y = H - MT - 18*mm
    for i, tip in enumerate(HOW_TIPS, 1):
        c.setStrokeColor(GOLD); c.setLineWidth(0.6)
        c.circle(ML + 4*mm, y - 1.5*mm, 3.4*mm, stroke=1, fill=0)
        c.setFont("Serif-B", 9); c.setFillColor(GOLD)
        c.drawCentredString(ML + 4*mm, y - 3*mm, td(i))
        lines = wrap(tip, "Sans", "Sans", 9.5, CW - 14*mm)
        for j, ln in enumerate(lines):
            draw_m(c, ln, ML + 11*mm, y - j*4.6*mm, "Sans", "Sans", 9.5, INK)
        y -= (len(lines) * 4.6*mm + 8.5*mm)
    ornament(c, 30*mm, w=44*mm)
    draw_m(c, "อย่าเครียดถ้าพลาดวันใดวันหนึ่ง แค่กลับมาทำต่อในวันถัดไป", W/2, 23*mm,
           "Loop-R", "Loop-R", 10, MUTED, "center")
    end_page(c, "วิธีใช้")

# ---------------------------------------------------------------- resolutions
CATS = [("สุขภาพกายและการออกกำลังกาย", 3),
        ("จิตใจและการพักผ่อน", 3),
        ("ครอบครัวและความสัมพันธ์", 3),
        ("การงานและการเรียนรู้", 3),
        ("การเงินและการใช้จ่าย", 3),
        ("ความสุขและความสนุกส่วนตัว", 3)]
def resolutions(c):
    bg(c)
    page_header(c, "ความตั้งใจต้นปี", "ปณิธานและเป้าหมายปี 2570")
    # word of year
    c.setStrokeColor(GOLD_LT); c.setLineWidth(0.7)
    c.rect(ML, H - MT - 34*mm, CW, 15*mm, stroke=1, fill=0)
    draw_m(c, "คำแห่งปี", ML + 4*mm, H - MT - 22*mm,
           "Sans-M", "Sans-M", 9.5, GOLD)
    c.setStrokeColor(LINE); c.setLineWidth(0.5)
    c.line(ML + 4*mm, H - MT - 30*mm, RX - 4*mm, H - MT - 30*mm)
    # boxes 2 x 3
    bx_w = (CW - 6*mm) / 2
    bx_h = 34*mm
    x0, y_top = ML, H - MT - 44*mm
    for idx, (title, nlines) in enumerate(CATS):
        col, row = idx % 2, idx // 2
        x = x0 + col * (bx_w + 6*mm)
        yt = y_top - row * (bx_h + 6*mm)
        c.setStrokeColor(LINE); c.setLineWidth(0.6)
        c.rect(x, yt - bx_h, bx_w, bx_h, stroke=1, fill=0)
        draw_m(c, title, x + 3.5*mm, yt - 5*mm, "Sans-M", "Sans-M", 8.8, GOLD)
        for k in range(nlines):
            yy = yt - 11*mm - k * 7*mm
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(x + 3.5*mm, yy, x + bx_w - 3.5*mm, yy)
    end_page(c, "ปณิธานต้นปี")

# ---------------------------------------------------------------- calendars
def calendar_grid(c, x0, y_top, cw, ch, head_h, year, month, small=False):
    ncols = 7
    for i, wd in enumerate(WD_AB):
        cx = x0 + i * cw + cw / 2
        draw_m(c, wd, cx, y_top - head_h + 1.8*mm, "Sans-M", "Sans-M",
               5.8 if small else 7.5, GOLD, align="center")
    c.setStrokeColor(LINE); c.setLineWidth(0.4)
    first_wd = datetime.date(year, month, 1).weekday()
    ndays = cal.monthrange(year, month)[1]
    rows = 6
    # weekend tint cells
    for r in range(rows):
        for col in range(ncols):
            if col >= 5:
                c.setFillColor(TINT)
                c.rect(x0 + col * cw, y_top - head_h - (r + 1) * ch, cw, ch,
                       stroke=0, fill=1)
    # grid lines
    for col in range(ncols + 1):
        c.line(x0 + col * cw, y_top - head_h, x0 + col * cw, y_top - head_h - rows * ch)
    for r in range(rows + 1):
        c.line(x0, y_top - head_h - r * ch, x0 + ncols * cw,
                y_top - head_h - r * ch)
    d = 1
    for r in range(rows):
        for col in range(ncols):
            idx = r * ncols + col
            if idx >= first_wd and d <= ndays:
                cx = x0 + col * cw + 1.6*mm
                cy = y_top - head_h - r * ch - (4.6*mm if small else 5.4*mm)
                c.setFont("Sans" if small else "Serif-B", 5.8 if small else 8.5)
                c.setFillColor(INK if col < 5 else MUTED)
                c.drawString(cx, cy, td(d))
                d += 1

def year_calendar_page(c, months, page_no):
    bg(c)
    page_header(c, "ภาพรวมทั้งปี", "ภาพรวมปฏิทินปี 2570")
    bw = (CW - 8*mm) / 2
    bh = 38*mm
    x0, y0 = ML, H - MT - 16*mm
    for k, m in enumerate(months):
        col, row = k % 2, k // 2
        x = x0 + col * (bw + 8*mm)
        yt = y0 - row * (bh + 7*mm)
        draw_m(c, f"{TH_MONTH[m-1]}  2570", x, yt - 3*mm,
               "Sans-M", "Sans-M", 8.5, INK)
        calendar_grid(c, x, yt - 5*mm, bw / 7, 4.6*mm, 4.6*mm, 2027, m, small=True)
    end_page(c, f"ปฏิทินรายปี {page_no}")

# ---------------------------------------------------------------- annual habits
def annual_tracker(c):
    bg(c)
    page_header(c, "ติดตามนิสัยรายปี", "ติดตามนิสัยทั้งปี 2570")
    x0, y_top = ML, H - MT - 18*mm
    label_w = 44*mm
    col_w = (CW - label_w) / 12
    row_h = 9.2*mm
    # month header
    c.setFont("Sans", 6.2); c.setFillColor(MUTED)
    for j, ab in enumerate(TH_AB):
        draw_m(c, ab, x0 + label_w + j * col_w + col_w/2, y_top - 3*mm,
               "Sans-L", "Sans-L", 6.2, GOLD, align="center")
    c.setStrokeColor(LINE); c.setLineWidth(0.4)
    c.line(x0, y_top - 5*mm, RX, y_top - 5*mm)
    for i, habit in enumerate(HABITS_ANNUAL):
        yt = y_top - 5*mm - i * row_h
        draw_m(c, habit, x0 + 1*mm, yt - 5.5*mm, "Sans", "Sans", 8.3, INK)
        for j in range(12):
            cx = x0 + label_w + j * col_w + col_w / 2
            cy = yt - row_h / 2
            c.setStrokeColor(GOLD_LT); c.setLineWidth(0.5)
            c.circle(cx, cy, 1.7*mm, stroke=1, fill=0)
        c.line(x0, yt - row_h, RX, yt - row_h)
    draw_m(c, "เขียนเครื่องหมายในวงกลมทุกครั้งที่ทำได้  บันทึกความสม่ำเสมอไว้เป็นของขวัญกับตัวเอง",
           ML, 30*mm, "Loop-R", "Loop-R", 9.5, MUTED)
    end_page(c, "ติดตามนิสัยรายปี")

# ---------------------------------------------------------------- monthly pages
def monthly_cover(c, m):
    bg(c)
    tone = HexColor(TONES[m-1])
    c.setFillColor(tone); c.rect(0, 0, 5*mm, H, stroke=0, fill=1)
    draw_m(c, TH_MONTH[m-1], W/2, H - 58*mm, "Serif-B", "Serif-B", 27, INK, "center")
    draw_m(c, "พุทธศักราช 2570", W/2, H - 67*mm, "Sans-L", "Sans-L", 10, MUTED, "center")
    ornament(c, H - 75*mm)
    qlines = wrap(QUOTES[m-1], "Loop", "Loop", 11, CW - 26*mm)
    for j, q in enumerate(qlines):
        draw_m(c, q, W/2, H - 92*mm - j * 6*mm, "Loop", "Loop", 11, tone, "center")
    # theme & goal fields
    y = H - 132*mm
    for label in ["ธีมประจำเดือน",
                  "เป้าหมายสำคัญข้อแรกของเดือน"]:
        draw_m(c, label, ML + 6*mm, y, "Sans-M", "Sans-M", 9, GOLD)
        c.setStrokeColor(LINE); c.setLineWidth(0.5)
        c.line(ML + 6*mm, y - 4.5*mm, RX, y - 4.5*mm)
        y -= 19*mm
    # tone dots
    for k in range(3):
        c.setFillColor(tone); c.circle(W/2 - 12*mm + k * 12*mm, 28*mm, 1.8*mm, stroke=0, fill=1)
    end_page(c, TH_AB[m-1])

def monthly_planner(c, m):
    bg(c)
    page_header(c, "วางแผนรายเดือน", f"{TH_MONTH[m-1]} พ.ศ. 2570")
    grid_top = H - MT - 14*mm
    cw = CW / 7
    calendar_grid(c, ML, grid_top, cw, 9.6*mm, 5.5*mm, 2027, m)
    box_top = grid_top - 5.5*mm - 6 * 9.6*mm - 8*mm
    gap = 3*mm
    boxes = [("เป้าหมายหลัก 3 ข้อ", 3, 0.40),
             ("สิ่งสำคัญที่ต้องทำ", 4, 0.33),
             ("คำคมประจำเดือน", 3, 0.27)]
    x = ML
    avail = CW - 2 * gap
    for title, nlines, frac in boxes:
        bw = avail * frac
        bh = 40*mm
        c.setStrokeColor(LINE); c.setLineWidth(0.6)
        c.rect(x, box_top - bh, bw, bh, stroke=1, fill=0)
        draw_m(c, title, x + 3*mm, box_top - 4.8*mm, "Sans-M", "Sans-M", 8.5, GOLD)
        for k in range(nlines):
            yy = box_top - 11*mm - k * 7.5*mm
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(x + 3*mm, yy, x + bw - 3*mm, yy)
        x += bw + gap
    end_page(c, f"{TH_AB[m-1]} วางแผน")

def monthly_review(c, m):
    bg(c)
    page_header(c, "ทบทวนรายเดือน", f"ทบทวนประจำเดือน{TH_MONTH[m-1]}")
    # habit checklist
    draw_m(c, "นิสัยที่อยากทำในเดือนนี้", ML, H - MT - 15*mm, "Sans-M", "Sans-M", 9.5, GOLD)
    y = H - MT - 23*mm
    for habit in HABITS_ANNUAL:
        c.setStrokeColor(GOLD_LT); c.setLineWidth(0.5)
        c.circle(RX - 3*mm, y - 1.2*mm, 1.9*mm, stroke=1, fill=0)
        draw_m(c, habit, ML, y, "Sans", "Sans", 9, INK)
        c.setStrokeColor(LINE); c.setLineWidth(0.35)
        c.line(ML, y - 3.5*mm, RX, y - 3.5*mm)
        y -= 6.8*mm
    # review boxes
    yb = y - 3*mm
    bw = (CW - 6*mm) / 2
    specs = [("สิ่งที่ภาคภูมิใจในเดือนนี้", 4, bw),
             ("สิ่งที่จะปรับปรุงในเดือนหน้า", 4, bw)]
    for k, (title, nlines, bwidth) in enumerate(specs):
        x = ML + k * (bw + 6*mm)
        bh = 30*mm
        c.setStrokeColor(LINE); c.setLineWidth(0.6)
        c.rect(x, yb - bh, bwidth, bh, stroke=1, fill=0)
        draw_m(c, title, x + 3*mm, yb - 5*mm, "Sans-M", "Sans-M", 8.5, GOLD)
        for i in range(nlines):
            yy = yb - 10.5*mm - i * 5.5*mm
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(x + 3*mm, yy, x + bwidth - 3*mm, yy)
    yb2 = yb - 30*mm - 5*mm
    c.setStrokeColor(LINE); c.setLineWidth(0.6)
    c.rect(ML, yb2 - 22*mm, CW, 22*mm, stroke=1, fill=0)
    draw_m(c, "เป้าหมายสำคัญของเดือนถัดไป", ML + 3*mm, yb2 - 5*mm,
           "Sans-M", "Sans-M", 8.5, GOLD)
    for i in range(3):
        yy = yb2 - 10*mm - i * 5*mm
        c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(ML + 3*mm, yy, RX - 3*mm, yy)
    end_page(c, f"{TH_AB[m-1]} ทบทวน")

# ---------------------------------------------------------------- weekly
def week_label(d1, d2):
    s = f"{d1.day} {TH_AB[d1.month-1]} – {d2.day} {TH_AB[d2.month-1]}"
    if d2.year != 2027:
        s += f" {d2.year+543}"
    return s

def weekly_page(c, idx, d1, d2):
    bg(c)
    # header
    draw_m(c, f"สัปดาห์ที่ {idx}", ML, H - MT + 2*mm, "Serif-SB", "Serif-SB", 13.5, INK)
    draw_m(c, week_label(d1, d2), RX, H - MT + 2*mm, "Sans-L", "Sans-L", 8.5, MUTED, align="right")
    c.setStrokeColor(GOLD_LT); c.setLineWidth(0.6)
    c.line(ML, H - MT - 2*mm, RX, H - MT - 2*mm)
    draw_m(c, "เป้าหมายสัปดาห์นี้", ML, H - MT - 9*mm, "Sans-M", "Sans-M", 8.8, GOLD)
    c.setStrokeColor(LINE); c.setLineWidth(0.5)
    c.line(ML + 30*mm, H - MT - 9*mm, RX, H - MT - 9*mm)
    # rows
    top = H - MT - 15*mm
    row_h = 14.6*mm
    for i in range(7):
        d = d1 + datetime.timedelta(days=i)
        yt = top - i * row_h
        if i >= 5:
            c.setFillColor(TINT)
            c.rect(ML, yt - row_h, CW, row_h, stroke=0, fill=1)
        in_year = d.year == 2027
        col = INK if in_year else MUTED
        draw_m(c, WD_AB[i], ML + 1*mm, yt - 5*mm, "Sans-M", "Sans-M", 8, GOLD if in_year else MUTED)
        if not in_year:
            c.setFont("Sans", 5.5); c.setFillColor(MUTED)
            c.drawString(ML + 9*mm, yt - 5.2*mm, td(d.year + 543))
        c.setFont("Serif-B", 13); c.setFillColor(col)
        c.drawString(ML + 1*mm, yt - 11.5*mm, td(d.day))
        c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(ML + 27*mm, yt - 5*mm, RX, yt - 5*mm)
        c.line(ML + 27*mm, yt - 11.5*mm, RX, yt - 11.5*mm)
        c.setStrokeColor(LINE); c.setLineWidth(0.3)
        c.line(ML, yt - row_h, RX, yt - row_h)
    # bottom boxes
    yb = top - 7 * row_h - 4*mm
    bw = (CW - 6*mm) / 2
    left = [("สิ่งที่ขอบคุณ 3 อย่าง", 3)]
    right = [("เรื่องที่ประทับใจ / สิ่งที่เรียนรู้", 2)]
    for k, (title, nlines) in enumerate(left + right):
        x = ML + k * (bw + 6*mm)
        bh = 24*mm
        c.setStrokeColor(LINE); c.setLineWidth(0.6)
        c.rect(x, yb - bh, bw, bh, stroke=1, fill=0)
        draw_m(c, title, x + 3*mm, yb - 5*mm, "Sans-M", "Sans-M", 8.2, GOLD)
        for i in range(nlines):
            yy = yb - 10.5*mm - i * 5.5*mm
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(x + 3*mm, yy, x + bw - 3*mm, yy)
    end_page(c, f"สัปดาห์ {idx}")

# ---------------------------------------------------------------- back matter
def lined_note_page(c, title, kicker, rows, tag, two_col=False):
    bg(c)
    page_header(c, kicker, title)
    top = H - MT - 14*mm
    gap = 8.4*mm
    if not two_col:
        for i in range(rows):
            yy = top - i * gap
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(ML, yy, RX, yy)
    else:
        col_w = (CW - 8*mm) / 2
        for i in range(rows):
            yy = top - i * gap
            c.line(ML, yy, ML + col_w, yy)
            c.line(ML + col_w + 8*mm, yy, RX, yy)
    end_page(c, tag)

def bucket_list(c):
    bg(c)
    page_header(c, "รายการความฝัน", "รายการสิ่งที่อยากทำในปีนี้")
    top = H - MT - 14*mm
    rh = 8.6*mm
    for i in range(16):
        yy = top - i * rh
        c.setStrokeColor(GOLD_LT); c.setLineWidth(0.5)
        c.rect(ML, yy - 1.6*mm, 2.6*mm, 2.6*mm, stroke=1, fill=0)
        c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(ML + 6*mm, yy, RX, yy)
    end_page(c, "รายการความฝัน")

def books_places(c, books=True):
    bg(c)
    if books:
        page_header(c, "หนังสือน่าอ่าน", "หนังสือที่อยากอ่านในปีนี้")
    else:
        page_header(c, "สถานที่อยากไป", "สถานที่ที่อยากไปเยือนสักครั้ง")
    top = H - MT - 14*mm
    rh = 9.5*mm
    col_w = (CW - 8*mm) / 2
    for i in range(10):
        row, col = i % 5, i // 5
        yy = top - row * rh
        x = ML + col * (col_w + 8*mm)
        c.setFillColor(GOLD_LT)
        c.circle(x + 1.2*mm, yy + 1.2*mm, 1.4*mm, stroke=0, fill=1)
        c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(x + 5*mm, yy, x + col_w, yy)
    end_page(c, "หนังสือ" if books else "สถานที่")

def gratitude_pages(c, n=4):
    for p in range(n):
        bg(c)
        page_header(c, "บันทึกขอบคุณ", "บันทึกความขอบคุณ")
        top = H - MT - 14*mm
        rh = 11.5*mm
        for i in range(9):
            yy = top - i * rh
            draw_m(c, "วันที่ …………", ML, yy, "Sans-L", "Sans-L", 8, MUTED)
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(ML + 22*mm, yy, RX, yy)
            draw_m(c, "ขอบคุณสำหรับ", ML + 1*mm, yy - 5.5*mm, "Loop-R", "Loop-R", 8.5, MUTED)
            c.line(ML + 22*mm, yy - 5.5*mm, RX, yy - 5.5*mm)
        end_page(c, f"ความขอบคุณ {p+1}/{n}")

def year_review(c):
    bg(c)
    page_header(c, "สรุปปลายปี", "สรุปทบทวนปลายปี 2570")
    specs = [("สิ่งที่ภูมิใจที่สุด 3 อย่าง", 3),
             ("บทเรียนสำคัญที่ได้เรียนรู้", 3),
             ("ความสัมพันธ์ที่งอกเงยขึ้น", 2),
             ("สุขภาพและนิสัยที่ดีขึ้น", 2),
             ("เป้าหมายที่บรรลุตามตั้งใจ", 3),
             ("สิ่งที่อยากนำติดตัวไปปีหน้า", 3)]
    bw = (CW - 6*mm) / 2
    bh = 30*mm
    x0, y_top = ML, H - MT - 16*mm
    for idx, (title, nlines) in enumerate(specs):
        col, row = idx % 2, idx // 2
        x = x0 + col * (bw + 6*mm)
        yt = y_top - row * (bh + 5*mm)
        c.setStrokeColor(LINE); c.setLineWidth(0.6)
        c.rect(x, yt - bh, bw, bh, stroke=1, fill=0)
        draw_m(c, title, x + 3*mm, yt - 5*mm, "Sans-M", "Sans-M", 8.5, GOLD)
        for i in range(nlines):
            yy = yt - 10.5*mm - i * 6*mm
            c.setStrokeColor(LINE); c.setLineWidth(0.4)
            c.line(x + 3*mm, yy, x + bw - 3*mm, yy)
    # closing message box
    yb = y_top - 3 * (bh + 5*mm) - 2*mm
    c.setStrokeColor(GOLD_LT); c.setLineWidth(0.8)
    c.rect(ML, yb - 26*mm, CW, 26*mm, stroke=1, fill=0)
    draw_m(c, "ข้อความถึงตัวเองในปี 2571", ML + 3*mm, yb - 5*mm,
           "Sans-M", "Sans-M", 9, GOLD)
    for i in range(3):
        yy = yb - 10.5*mm - i * 5.5*mm
        c.setStrokeColor(LINE); c.setLineWidth(0.4)
        c.line(ML + 3*mm, yy, RX - 3*mm, yy)
    end_page(c, "ทบทวนปลายปี")

# ---------------------------------------------------------------- build
def build(path):
    c = canvas.Canvas(path, pagesize=(W, H))
    c.setTitle("สมุดบันทึกพรีเมียม พ.ศ. 2570")
    c.setAuthor("Personal Journal")
    c.setSubject("สมุดบันทึกรายปีแบบพรีเมียม ฉบับภาษาไทย")

    cover(c)
    title_page(c)
    how_to(c)
    resolutions(c)
    year_calendar_page(c, list(range(1, 7)), 1)
    year_calendar_page(c, list(range(7, 13)), 2)
    annual_tracker(c)

    for m in range(1, 13):
        monthly_cover(c, m)
        monthly_planner(c, m)
        monthly_review(c, m)

    # weeks Monday-start covering the year
    jan1 = datetime.date(2027, 1, 1)
    monday = jan1 - datetime.timedelta(days=jan1.weekday())
    idx = 1
    while True:
        d1 = monday
        d2 = d1 + datetime.timedelta(days=6)
        if d1 > datetime.date(2027, 12, 31):
            break
        weekly_page(c, idx, d1, d2)
        idx += 1
        monday += datetime.timedelta(days=7)

    bucket_list(c)
    books_places(c, books=True)
    books_places(c, books=False)
    gratitude_pages(c, 4)
    year_review(c)
    for p in range(5):
        lined_note_page(c, "บันทึกอิสระ", "บันทึกเปล่า", 18, f"บันทึก {p+1}/5")

    c.save()
    return path, PAGE[0] + 1

if __name__ == "__main__":
    out = "/home/user/Dola/chats/38418531427025937/Premium-Journal-2027.pdf"
    path, pages = build(out)
    print("saved:", path, "pages:", pages)
