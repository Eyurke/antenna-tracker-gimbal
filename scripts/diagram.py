import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.lines import Line2D

fig, ax = plt.subplots(figsize=(16, 11), dpi=150)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

# ---- colors ----
C_UART = "#1f77b4"   # blue  - serial data
C_I2C  = "#2ca02c"   # green - i2c
C_PWM  = "#9467bd"   # purple- servo pwm
C_6V   = "#d62728"   # red   - 6V servo power
C_5V   = "#ff7f0e"   # orange- 5V
C_33   = "#e377c2"   # pink  - 3.3V
C_GND  = "#000000"   # black - ground

def box(x, y, w, h, title, sub="", fc="#eef3fb", ec="#33415c"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                 fc=fc, ec=ec, lw=2, zorder=3))
    ax.text(x+w/2, y+h-1.6, title, ha="center", va="top", fontsize=11.5,
            fontweight="bold", zorder=4)
    if sub:
        ax.text(x+w/2, y+h-4.6, sub, ha="center", va="top", fontsize=8.3,
                color="#444", zorder=4)
    return (x, y, w, h)

def wire(p1, p2, color, lw=2.4, ls="-", label="", lx=None, ly=None, z=2):
    ax.add_line(Line2D([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=lw,
                ls=ls, zorder=z, solid_capstyle="round"))
    if label:
        mx = lx if lx is not None else (p1[0]+p2[0])/2
        my = ly if ly is not None else (p1[1]+p2[1])/2
        ax.text(mx, my, label, fontsize=7.6, color=color, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=color, lw=0.8),
                zorder=6)

# ---- title ----
ax.text(50, 98, "ESP32 Antenna Tracker — Ground Station Wiring", ha="center",
        fontsize=17, fontweight="bold")
ax.text(50, 95, "Drone already sends GPS via MAVLink/SiK • this is the ground unit only",
        ha="center", fontsize=9.5, color="#555")

# ---- components ----
esp  = box(40, 42, 22, 26, "ESP32", "WROOM-32 DevKit\n(3.3 V logic)", fc="#dfe9f7")
sik  = box(4, 72, 20, 14, "Ground SiK radio", "433/915 MHz\nMAVLink in")
gps  = box(4, 44, 20, 13, "GPS  NEO-M8N", "tracker position")
comp = box(36, 82, 26, 11, "Compass  QMC5883L", "heading (I2C)")
oled = box(70, 82, 24, 11, "OLED SSD1306", "optional status (I2C)")
pan  = box(80, 60, 16, 10, "PAN servo", "MG996R")
tilt = box(80, 46, 16, 10, "TILT servo", "MG996R")
b6   = box(34, 14, 20, 12, "BUCK #1 -> 6.0V", "servo power (5A)", fc="#fdeaea")
b5   = box(58, 14, 20, 12, "BUCK #2 -> 5.0V", "ESP32 + SiK", fc="#fdf1e6")
batt = box(6, 14, 22, 12, "BATTERY / SUPPLY", "7-12 V in", fc="#eef7ee")

# ---- DATA WIRES ----
# SiK UART -> ESP32 (GPIO16/17)
wire((24, 80), (40, 64), C_UART, label="TX -> GPIO16 (RX2)", lx=33, ly=74.5)
wire((24, 77), (40, 61.5), C_UART, ls="--", lw=1.8, label="RX <- GPIO17", lx=33.5, ly=69.5)
# GPS UART -> ESP32 (GPIO25/27)
wire((24, 51), (40, 55), C_UART, label="TX -> GPIO25", lx=32.5, ly=54.5)
wire((24, 48), (40, 52), C_UART, ls="--", lw=1.8, label="RX <- GPIO27", lx=32.5, ly=49.5)
# Compass I2C
wire((49, 82), (49.5, 68), C_I2C, label="SDA 21 / SCL 22", lx=58, ly=76)
# OLED shares I2C
wire((70, 86), (62, 64), C_I2C, ls="--", lw=1.8, label="same I2C bus", lx=68, ly=73)
# Servo PWM signal
wire((62, 62), (80, 65), C_PWM, label="GPIO13 -> Pan sig", lx=71, ly=65.4)
wire((62, 58), (80, 51), C_PWM, label="GPIO14 -> Tilt sig", lx=71, ly=53.4)

# ---- POWER WIRES ----
# battery -> bucks
wire((28, 20), (34, 20), C_6V, lw=3)
wire((28, 18.5), (58, 18.5), C_5V, lw=3)
# buck6 -> servos (red 6V)
wire((54, 24), (88, 60), C_6V, lw=3, label="6V -> servo +", lx=74, ly=40)
wire((54, 22), (84, 46), C_6V, lw=3)
# buck5 -> esp32 + sik (orange 5V)
wire((68, 26), (51, 42), C_5V, lw=2.8, label="5V -> ESP32 VIN", lx=64, ly=35)
wire((68, 26), (14, 72), C_5V, lw=2.4, ls=":", label="5V -> SiK", lx=40, ly=44)
# esp32 3.3V -> gps + compass (pink)
wire((40, 47), (24, 46), C_33, lw=2, label="3V3 -> GPS", lx=32, ly=44.5)
wire((44, 68), (40, 83), C_33, lw=2, label="3V3 -> compass", lx=36, ly=78)

# ---- GROUND (single common bus) ----
gy = 8
ax.add_line(Line2D([6, 96], [gy, gy], color=C_GND, lw=4, zorder=2))
ax.text(50, 5.6, "COMMON GROUND  —  ALL grounds tie here (both bucks, ESP32, servos, GPS, compass, SiK)",
        ha="center", fontsize=9, fontweight="bold", color=C_GND)
for x in [15, 44, 51, 68, 88, 14, 49]:
    ax.add_line(Line2D([x, x], [gy, gy+3], color=C_GND, lw=1.6, ls=":", zorder=1))

# ---- note: big cap ----
ax.text(88, 73, "+ 1000µF cap\nacross 6V rail", ha="center", fontsize=7.8,
        color=C_6V, style="italic",
        bbox=dict(boxstyle="round,pad=0.3", fc="#fff5f5", ec=C_6V, lw=1))

# ---- legend ----
leg = [
    Line2D([0],[0], color=C_UART, lw=3, label="UART serial (GPS / SiK MAVLink)"),
    Line2D([0],[0], color=C_I2C,  lw=3, label="I2C (compass / OLED)"),
    Line2D([0],[0], color=C_PWM,  lw=3, label="PWM servo signal"),
    Line2D([0],[0], color=C_6V,   lw=3, label="6 V power (servos)"),
    Line2D([0],[0], color=C_5V,   lw=3, label="5 V power (ESP32 / SiK)"),
    Line2D([0],[0], color=C_33,   lw=3, label="3.3 V power (GPS / compass)"),
    Line2D([0],[0], color=C_GND,  lw=4, label="Common ground"),
    Line2D([0],[0], color="#555", lw=1.8, ls="--", label="optional / return wire"),
]
ax.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.005, 0.0),
          fontsize=8.2, framealpha=0.95, ncol=2)

plt.tight_layout()
out = "/Users/evgenyyurkevich/clp/gimbal/Wiring_Diagram.png"
plt.savefig(out, bbox_inches="tight", facecolor="white")
print("saved:", out)
