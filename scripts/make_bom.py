import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Antenna Tracker BOM"

# ---- styling helpers ----
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
CAT_FILL  = PatternFill("solid", fgColor="D6E4F0")
HEAD_FONT = Font(bold=True, color="FFFFFF", size=11)
CAT_FONT  = Font(bold=True, color="1F4E78", size=11)
LINK_FONT = Font(color="0563C1", underline="single")
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
CTR  = Alignment(horizontal="center", vertical="top")

headers = ["#", "Part", "Spec / Recommended Model", "Qty", "Est. Unit $",
           "Amazon Link", "Notes / Purpose"]

# Each row: (part, spec, qty, unit_price, amazon_search, notes)
def az(q):
    return "https://www.amazon.com/s?k=" + q.replace(" ", "+")

data = [
 ("GROUND STATION  — Gimbal / Tracker", None),
 ("ESP32 dev board", "ESP32-WROOM-32 DevKit (38-pin), USB-C", 1, 8,
  az("ESP32 WROOM 32 development board"),
  "Brain of the ground station. Reads GPS+compass, computes azimuth/elevation, drives the 2 servos."),
 ("MG996R servo motor", "MG996R metal-gear, 180° (pan + tilt)", 2, 5,
  az("MG996R servo metal gear"),
  "Pan and tilt actuators. The MakerWorld frame is designed around MG996R. Buy a 4-pack for spares."),
 ("GPS module (ground)", "u-blox NEO-M8N w/ active antenna", 1, 15,
  az("NEO-M8N GPS module"),
  "Gives the tracker its own lat/lon so it can compute the bearing to the drone. M8N > 6M for accuracy."),
 ("Magnetometer / compass", "GY-271 QMC5883L (or HMC5883L)", 1, 6,
  az("GY-271 QMC5883L compass module"),
  "Tells the tracker which way it is physically pointing (true heading). Required to aim correctly."),
 ("Telemetry radio — ground SiK (OWNED)", "Your existing ground SiK radio (the one you use with Mission Planner/QGC)", 1, 0,
  az("SiK telemetry radio 915MHz"),
  "ALREADY OWNED — confirmed: you fly with a live wireless map, so you have the SiK pair. Just move the GROUND half off your laptop USB and onto the ESP32 UART (TX->GPIO16). Drone needs zero changes. Only buy a spare/2nd ground unit if you still want laptop telemetry at the same time."),
 ("Bare-pin SiK module (OPTIONAL)", "Pin-header version of your ground SiK, SAME band (433/915)", 1, 18,
  az("SiK telemetry radio module 915MHz"),
  "OPTIONAL — only if your current ground SiK is a USB stick. The bare-pin board (GND/5V/TX/RX header) plugs straight onto the ESP32. Skip if your ground radio already exposes TX/RX pins. MUST match your air radio's band."),
 ("Buck converter (DC-DC)", "5V–6V 5A step-down (LM2596 5A or XL4015)", 1, 7,
  az("DC DC buck converter 5A 6V"),
  "Drops battery voltage to ~6V/5A to power the two MG996R servos cleanly (servos draw big stall current)."),
 ("Power source", "2S/3S LiPo OR 6V 5A wall adapter / power bank", 1, 18,
  az("6V 5A power supply adapter"),
  "Powers servos + electronics. Wall adapter is easiest for a fixed ground station."),
 ("PCA9685 servo driver", "16-ch PWM I2C driver (optional)", 1, 7,
  az("PCA9685 16 channel servo driver"),
  "OPTIONAL: gives jitter-free servo PWM off the ESP32's I2C bus. ESP32 can drive servos directly too."),
 ("Directional antenna (OWNED)", "TrueRC Gatling 2.4GHz RHCP (CP directional)", 1, 0,
  "https://www.truerc.ca/products/gatling-2-4ghz",
  "YOUR antenna. Carries the 2.4GHz DATA link to the drone -> this is the connection the tracker is aiming to keep strong. RHCP directional. Mount on tilt arm. NOTE: it's biggish/has some weight; balance it near the tilt axis so the MG996R isn't fighting a moment arm."),
 ("RF cable / pigtail", "Low-loss RP-SMA(M) <-> data-radio connector, ~30cm (verify gender!)", 1, 10,
  az("RP-SMA male extension cable low loss 2.4GHz"),
  "Connects the Gatling to your GROUND 2.4GHz DATA radio (the receiver/transceiver for the data link) and lets the antenna rotate freely. CONFIRM connector gender on your Gatling + data radio before buying (TrueRC ships RP-SMA male by default)."),
 ("Antenna mount bracket", "Adapter to fit Gatling to the tilt arm", 1, 6,
  az("antenna mount bracket RP-SMA"),
  "Adapts the Gatling's mounting to the MakerWorld tilt arm. May need a small 3D-printed adapter."),
 ("OLED display", "0.96\" SSD1306 I2C 128x64 (optional)", 1, 6,
  az("0.96 inch OLED SSD1306 I2C"),
  "OPTIONAL: shows sat lock, heading, distance, target angles for field debugging."),
 ("M3 hardware + bearings", "M3 screw/nut kit + 2x ball bearings if frame needs", 1, 12,
  az("M3 screw nut assortment kit"),
  "Fasteners to assemble the printed pan-tilt frame. Check the MakerWorld model's listed hardware."),
 ("Jumper wires + perfboard", "Dupont M-M/M-F + 1 perfboard or breadboard", 1, 9,
  az("dupont jumper wires kit perfboard"),
  "Wiring between ESP32, GPS, compass, SiK radio, servo driver."),
 ("3D printed frame", "Pan-Tilt Servo Antenna Tracker (MakerWorld #973248)", 1, 0,
  "https://makerworld.com/en/models/973248-pan-tilt-servo-antenna-tracker-mg996r",
  "Print yourself (PLA/PETG) or order via a print service. Filament ~ a few $ if you own a printer."),
 ("Logic level shifter", "3.3V<->5V 4-ch (only if your SiK radio UART is 5V)", 1, 4,
  az("3.3V 5V logic level shifter 4 channel"),
  "ESP32 UART is 3.3V. Most SiK radios are 3.3V (safe direct). If yours is 5V TTL, add this on the radio's TX line into the ESP32 RX."),

 ("DRONE  — Air Unit (ALREADY DONE — nothing to buy)", None),
 ("Drone GPS + FC + air radio", "Your existing Pixhawk/iNav + GPS + SiK air radio", 0, 0,
  "https://makerworld.com/en/models/973248-pan-tilt-servo-antenna-tracker-mg996r",
  "ALREADY ON YOUR DRONE — do not buy. Your FC already streams GPS over MAVLink through the air SiK radio; the ground SiK radio above receives it. No changes to the drone needed."),

 ("TOOLS / CONSUMABLES (likely already owned)", None),
 ("Soldering iron + solder", "Any basic kit", 1, 20,
  az("soldering iron kit"),
  "For headers, JST/Dupont connectors, antenna pigtails."),
 ("USB cable", "USB-C or Micro-USB for ESP32 flashing", 1, 5,
  az("USB-C data cable"),
  "Program/flash the ESP32 from your computer."),
 ("Heat shrink + zip ties", "Assortment", 1, 8,
  az("heat shrink tubing zip ties kit"),
  "Cable management and strain relief."),
]

# ---- write header ----
for c, h in enumerate(headers, 1):
    cell = ws.cell(1, c, h)
    cell.fill = HEAD_FILL; cell.font = HEAD_FONT
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = BORDER

r = 2
item_no = 0
for row in data:
    if row[1] is None:  # category header
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(headers))
        cell = ws.cell(r, 1, row[0])
        cell.fill = CAT_FILL; cell.font = CAT_FONT
        cell.alignment = Alignment(horizontal="left", vertical="center")
        for c in range(1, len(headers)+1):
            ws.cell(r, c).border = BORDER
        r += 1
        continue
    item_no += 1
    part, spec, qty, unit, link, notes = row
    ws.cell(r, 1, item_no).alignment = CTR
    ws.cell(r, 2, part).alignment = WRAP
    ws.cell(r, 3, spec).alignment = WRAP
    ws.cell(r, 4, qty).alignment = CTR
    pc = ws.cell(r, 5, unit); pc.alignment = CTR; pc.number_format = '"$"#,##0'
    lc = ws.cell(r, 6, "Search Amazon")
    lc.hyperlink = link; lc.font = LINK_FONT; lc.alignment = CTR
    ws.cell(r, 7, notes).alignment = WRAP
    for c in range(1, len(headers)+1):
        ws.cell(r, c).border = BORDER
    r += 1

# ---- total row ----
ws.cell(r, 4, "TOTAL (1x each, est.)").font = Font(bold=True)
ws.cell(r, 4).alignment = Alignment(horizontal="right")
# sum of qty*unit across item rows
total = sum(row[2]*row[3] for row in data if row[1] is not None)
tc = ws.cell(r, 5, total); tc.font = Font(bold=True); tc.number_format='"$"#,##0'; tc.alignment=CTR

# ---- column widths ----
widths = [4, 24, 34, 5, 11, 16, 52]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A2"

out = "/Users/evgenyyurkevich/clp/gimbal/Antenna_Tracker_Parts_List.xlsx"
wb.save(out)
print("saved:", out, "| est total $", total)
