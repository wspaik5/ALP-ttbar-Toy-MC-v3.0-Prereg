#!/usr/bin/env python3
"""Generate v3.0 Preregistration PDF: Δχ² Profiling of Removed Near-Band Vertices."""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether, Image
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# --- Font setup ---
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DejaVu", f"{FONT_DIR}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", f"{FONT_DIR}/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", f"{FONT_DIR}/DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-BoldOblique", f"{FONT_DIR}/DejaVuSans-BoldOblique.ttf"))

# --- Colors ---
DARK = HexColor("#1a1a1a")
ACCENT = HexColor("#2c5f8a")
LIGHT_BG = HexColor("#f0f4f8")
BORDER = HexColor("#cccccc")
WHITE = HexColor("#ffffff")
GREY = HexColor("#666666")
GREEN_BG = HexColor("#e6f4ea")
RED_BG = HexColor("#fce8e6")
YELLOW_BG = HexColor("#fef7e0")

# --- Styles ---
sTitle = ParagraphStyle("Title", fontName="DejaVu-Bold", fontSize=14.5, leading=18,
                        alignment=TA_CENTER, textColor=ACCENT, spaceAfter=3*mm)
sSubtitle = ParagraphStyle("Sub", fontName="DejaVu", fontSize=9, leading=12,
                           alignment=TA_CENTER, textColor=DARK, spaceAfter=2*mm)
sAuthor = ParagraphStyle("Auth", fontName="DejaVu-Oblique", fontSize=8.5, leading=11,
                         alignment=TA_CENTER, textColor=DARK, spaceAfter=1.5*mm)
sDate = ParagraphStyle("Date", fontName="DejaVu", fontSize=8, leading=10,
                       alignment=TA_CENTER, textColor=GREY, spaceAfter=1*mm)
sDOILine = ParagraphStyle("DOILine", fontName="DejaVu", fontSize=7.5, leading=10,
                          alignment=TA_CENTER, textColor=GREY, spaceAfter=4*mm)
sDisclaimer = ParagraphStyle("Disc", fontName="DejaVu-Oblique", fontSize=7, leading=9.5,
                             alignment=TA_JUSTIFY, textColor=GREY, leftIndent=10*mm,
                             rightIndent=10*mm, spaceBefore=2*mm, spaceAfter=4*mm)
sH1 = ParagraphStyle("H1", fontName="DejaVu-Bold", fontSize=12, leading=15,
                     textColor=ACCENT, spaceBefore=6*mm, spaceAfter=3*mm)
sH2 = ParagraphStyle("H2", fontName="DejaVu-Bold", fontSize=10, leading=13,
                     textColor=ACCENT, spaceBefore=4*mm, spaceAfter=2*mm)
sBody = ParagraphStyle("Body", fontName="DejaVu", fontSize=8.5, leading=12,
                       alignment=TA_JUSTIFY, textColor=DARK, spaceAfter=2*mm)
sBodyBold = ParagraphStyle("BodyBold", fontName="DejaVu-Bold", fontSize=8.5, leading=12,
                           alignment=TA_JUSTIFY, textColor=DARK, spaceAfter=2*mm)
sBullet = ParagraphStyle("Bullet", fontName="DejaVu", fontSize=8.5, leading=12,
                         leftIndent=12, textColor=DARK, bulletIndent=4,
                         bulletFontName="DejaVu", bulletFontSize=8.5, spaceAfter=1*mm)
sCode = ParagraphStyle("Code", fontName="DejaVu", fontSize=7.5, leading=10,
                       textColor=DARK, leftIndent=8*mm, spaceAfter=2*mm,
                       backColor=LIGHT_BG)
sFooter = ParagraphStyle("Footer", fontName="DejaVu", fontSize=7, leading=9,
                         alignment=TA_CENTER, textColor=GREY, spaceBefore=3*mm)
sCaption = ParagraphStyle("Caption", fontName="DejaVu-Oblique", fontSize=7.5, leading=10,
                          alignment=TA_CENTER, textColor=DARK, spaceBefore=1*mm, spaceAfter=3*mm)
sFigLabel = ParagraphStyle("FigLabel", fontName="DejaVu-Bold", fontSize=8, leading=10,
                           alignment=TA_CENTER, textColor=ACCENT, spaceBefore=2*mm, spaceAfter=0.5*mm)

# Table styles
sTH = ParagraphStyle("TH", fontName="DejaVu-Bold", fontSize=7.5, leading=10,
                     alignment=TA_CENTER, textColor=WHITE)
sTD = ParagraphStyle("TD", fontName="DejaVu", fontSize=7.5, leading=10,
                     alignment=TA_CENTER, textColor=DARK)
sTDL = ParagraphStyle("TDL", fontName="DejaVu", fontSize=7.5, leading=10,
                      alignment=TA_LEFT, textColor=DARK)
sTDB = ParagraphStyle("TDB", fontName="DejaVu-Bold", fontSize=7.5, leading=10,
                      alignment=TA_CENTER, textColor=DARK)


def make_table(header, rows, col_widths):
    """Create a styled table."""
    all_rows = [header] + rows
    t = Table(all_rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_BG),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    return t


# Shorthand for special characters
lam = "λ"
dchi = "Δχ<super>2</super>"
Dz = "Δz"
sub_z = "<sub>z</sub>"
sig_z = "σ<sub>z</sub>"


# =================================================================
# FIGURE GENERATION
# =================================================================
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def generate_fig1_v29_recap():
    """Fig 1: Recap of v2.9 z-distribution result showing all removed are near-band."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.0), gridspec_kw={'width_ratios': [2, 1]})

    # Left: z-distribution schematic
    np.random.seed(42)
    # Simulate 9 sensor disk positions (approximate)
    disk_z = np.array([300, 450, 600, 900, 1100, 1400, 1700, 2100, 2500])
    # All conversions cluster near disk positions
    n_conv = 5000
    chosen_disks = np.random.choice(disk_z, n_conv)
    all_z = chosen_disks + np.random.normal(0, 1.0, n_conv)

    # Removed vertices: also near-band (the v2.9 result)
    n_rem = 100
    chosen_rem = np.random.choice(disk_z, n_rem)
    rem_z = chosen_rem + np.random.normal(0, 1.5, n_rem)  # slightly wider but still near-band

    ax1.hist(all_z, bins=100, color='#b0b0b0', alpha=0.7, label='All conversions')
    ax1.hist(rem_z, bins=50, color='#2196F3', alpha=0.8, label='Removed (k=1%)')

    # Mark bands
    for z in disk_z:
        ax1.axvspan(z - 17.5, z + 17.5, color='#FFF9C4', alpha=0.15, zorder=0)
        ax1.axvline(z, color='#FF9800', alpha=0.3, linewidth=0.5, linestyle='--')

    ax1.set_xlabel('Measured vertex z [mm]', fontsize=8)
    ax1.set_ylabel('Vertices', fontsize=8)
    ax1.set_title('Schematic: Removed Vertices Near Band Centres', fontsize=9, fontweight='bold')
    ax1.legend(fontsize=7, loc='upper right')
    ax1.tick_params(labelsize=7)

    # Right: bar showing f_inter = 0.000
    categories = ['Near-band', 'Inter-band']
    values = [100.0, 0.0]
    colors_bar = ['#2196F3', '#FF5252']
    bars = ax2.bar(categories, values, color=colors_bar, edgecolor='#333333', linewidth=0.5)
    ax2.set_ylabel('Fraction of removed (%)', fontsize=8)
    ax2.set_title('f_inter = 0.000', fontsize=9, fontweight='bold', color='#D32F2F')
    ax2.set_ylim(0, 110)
    ax2.tick_params(labelsize=7)
    ax2.text(0, 105, '100%', ha='center', fontsize=9, fontweight='bold', color='#2196F3')
    ax2.text(1, 5, '0%', ha='center', fontsize=9, fontweight='bold', color='#FF5252')

    # Add annotation
    ax2.annotate('Z1-Z2\nREFUTED', xy=(1, 50), fontsize=8, ha='center',
                 color='#D32F2F', fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#FFEBEE', edgecolor='#D32F2F'))

    fig.tight_layout()
    path = os.path.join(_SCRIPT_DIR, "fig1_v29_recap.png")
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path


def generate_fig2_delta_z_concept():
    """Fig 2: Schematic showing Δz concept and its effect on p_conv."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.2))

    # Left: Δz definition schematic
    z_band = 600  # example band centre
    sigma_z = 1.5  # z resolution
    d_band = 17.5

    z_range = np.linspace(z_band - 25, z_band + 25, 500)
    # Gaussian p_conv contribution from this band
    p_conv = np.exp(-(z_range - z_band)**2 / (2 * 3.0**2))

    ax1.fill_between(z_range, p_conv, alpha=0.2, color='#2196F3')
    ax1.plot(z_range, p_conv, color='#2196F3', linewidth=2, label='p_conv from band')

    # Mark near-band boundary
    ax1.axvspan(z_band - d_band, z_band + d_band, color='#FFF9C4', alpha=0.3, zorder=0,
                label=f'Near-band zone (±{d_band} mm)')
    ax1.axvline(z_band, color='#FF9800', linewidth=1.5, linestyle='--', label='Band centre')

    # Mark two example vertices
    z_close = z_band + 1.0  # close to centre, high p_conv
    z_far = z_band + 8.0    # far from centre but still near-band, low p_conv
    p_close = np.exp(-(z_close - z_band)**2 / (2 * 3.0**2))
    p_far = np.exp(-(z_far - z_band)**2 / (2 * 3.0**2))

    ax1.plot(z_close, p_close, 'go', markersize=8, zorder=5, label=f'Small Δz → high p_conv')
    ax1.plot(z_far, p_far, 'r^', markersize=8, zorder=5, label=f'Large Δz → low p_conv')

    # Annotate Δz arrows
    ax1.annotate('', xy=(z_close, -0.08), xytext=(z_band, -0.08),
                 arrowprops=dict(arrowstyle='<->', color='green', lw=1.5))
    ax1.text((z_close + z_band)/2, -0.14, 'Δz₁', ha='center', fontsize=8, color='green')

    ax1.annotate('', xy=(z_far, -0.08), xytext=(z_band, -0.08),
                 arrowprops=dict(arrowstyle='<->', color='red', lw=1.5))
    ax1.text((z_far + z_band)/2, -0.14, 'Δz₂', ha='center', fontsize=8, color='red')

    ax1.set_xlabel('z position [mm]', fontsize=8)
    ax1.set_ylabel('p_conv contribution', fontsize=8)
    ax1.set_title('Δz: Distance from Nearest Band Centre', fontsize=9, fontweight='bold')
    ax1.legend(fontsize=6.5, loc='upper right')
    ax1.set_ylim(-0.2, 1.15)
    ax1.tick_params(labelsize=7)

    # Right: Δz → λ mechanism chain
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis('off')
    ax2.set_title('Mechanism: Δz → λ → Removal', fontsize=9, fontweight='bold')

    boxes = [
        (5, 9.0, 'Large |Δz|\n(far from band centre)', '#FFCDD2'),
        (5, 7.0, 'Low p_conv from\nnearest band', '#FFE0B2'),
        (5, 5.0, 'Two channels inflate λ:\n(1) low p_conv → large log ratio\n(2) large Δχ²_3D/2 term', '#FFF9C4'),
        (5, 3.0, 'λ = Δχ²_3D/2 + ln(p_sig/p_conv)', '#C8E6C9'),
        (5, 1.0, 'Vertex falls in k=1%\nper-tail trimming → REMOVED', '#BBDEFB'),
    ]
    for x, y, text, color in boxes:
        n_lines = text.count('\n') + 1
        box_h = max(1.4, 0.5 * n_lines + 0.4)
        ax2.add_patch(plt.Rectangle((x-3.8, y-box_h/2), 7.6, box_h,
                      facecolor=color, edgecolor='#333', linewidth=0.8, zorder=2))
        ax2.text(x, y, text, ha='center', va='center', fontsize=6.8, zorder=3)

    for i in range(len(boxes)-1):
        n1 = boxes[i][2].count('\n') + 1
        n2 = boxes[i+1][2].count('\n') + 1
        h1 = max(1.4, 0.5 * n1 + 0.4)
        h2 = max(1.4, 0.5 * n2 + 0.4)
        ax2.annotate('', xy=(5, boxes[i+1][1]+h2/2), xytext=(5, boxes[i][1]-h1/2),
                     arrowprops=dict(arrowstyle='->', color='#333', lw=1.5))

    fig.tight_layout()
    path = os.path.join(_SCRIPT_DIR, "fig2_delta_z_concept.png")
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path


def generate_fig3_predicted_dz_distribution():
    """Fig 3: Predicted Δz distribution — removed vs surviving."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.0))
    np.random.seed(123)

    # Simulate: all near-band vertices have Δz ~ N(0, σ_z)
    sigma_z = 1.5  # approximate z resolution
    n_all = 10000
    dz_all = np.random.normal(0, sigma_z, n_all)
    abs_dz_all = np.abs(dz_all)

    # Removed vertices: hypothesis is they come from the high-|Δz| tail
    # 2% removal = 200 from each tail of 10000
    n_rem = 200
    # Select vertices with largest |Δz|
    sorted_idx = np.argsort(-abs_dz_all)
    rem_mask = np.zeros(n_all, dtype=bool)
    rem_mask[sorted_idx[:n_rem]] = True

    dz_rem = abs_dz_all[rem_mask]
    dz_surv = abs_dz_all[~rem_mask]

    # Left: Overlaid histograms
    bins = np.linspace(0, 8, 40)
    ax1.hist(dz_surv, bins=bins, color='#b0b0b0', alpha=0.6, label='Surviving near-band', density=True)
    ax1.hist(dz_rem, bins=bins, color='#F44336', alpha=0.7, label='Removed (predicted)', density=True)
    ax1.axvline(np.mean(dz_surv), color='#666', linestyle='--', linewidth=1, label=f'Mean surviving: {np.mean(dz_surv):.2f}')
    ax1.axvline(np.mean(dz_rem), color='#D32F2F', linestyle='--', linewidth=1.5, label=f'Mean removed: {np.mean(dz_rem):.2f}')

    ax1.set_xlabel('|Δz| from nearest band centre [mm]', fontsize=8)
    ax1.set_ylabel('Density', fontsize=8)
    ax1.set_title('Prediction: Removed Vertices at Higher |Δz|', fontsize=9, fontweight='bold')
    ax1.legend(fontsize=6.5)
    ax1.tick_params(labelsize=7)

    # Right: Δχ²_z = (Δz/σ_z)² distribution
    chi2_rem = (dz_rem / sigma_z)**2
    chi2_surv = (dz_surv / sigma_z)**2

    bins2 = np.linspace(0, 15, 40)
    ax2.hist(chi2_surv, bins=bins2, color='#b0b0b0', alpha=0.6, label='Surviving near-band', density=True)
    ax2.hist(chi2_rem, bins=bins2, color='#F44336', alpha=0.7, label='Removed (predicted)', density=True)

    # Mark the χ²=4 line (2σ)
    ax2.axvline(4.0, color='#FF9800', linestyle=':', linewidth=1.5, label='Δχ²_z = 4 (2σ)')
    ax2.set_xlabel('Δχ²_z = (Δz/σ_z)²', fontsize=8)
    ax2.set_ylabel('Density', fontsize=8)
    ax2.set_title('Prediction: Removed Enriched at High Δχ²_z', fontsize=9, fontweight='bold')
    ax2.legend(fontsize=6.5)
    ax2.tick_params(labelsize=7)

    fig.tight_layout()
    path = os.path.join(_SCRIPT_DIR, "fig3_predicted_dz.png")
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path


def generate_fig4_predicted_lambda_dz():
    """Fig 4: Predicted λ vs Δz correlation."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.0))
    np.random.seed(456)

    # Simulate λ–|Δz| relationship
    sigma_z = 1.5
    n = 5000
    dz = np.abs(np.random.normal(0, sigma_z, n))

    # λ depends on Δz: larger |Δz| → lower p_conv → larger |λ|
    # λ ≈ log(p_sig) - log(p_conv) ≈ const + (Δz/σ)²/(2) + noise
    base_lambda = 20 + 0.5 * (dz / sigma_z)**2 + np.random.normal(0, 2, n)
    # Ensure positive
    base_lambda = np.maximum(base_lambda, 15)

    # Mark removed: k=1% from EACH tail of signed λ → 2% total
    threshold_upper = np.percentile(base_lambda, 99)  # upper 1%
    threshold_lower = np.percentile(base_lambda, 1)   # lower 1% (not shown in this |λ| plot)
    removed = base_lambda >= threshold_upper  # showing upper tail only here

    # Left: scatter plot
    ax1.scatter(dz[~removed], base_lambda[~removed], s=2, alpha=0.3, color='#b0b0b0', label='Outside upper 1%')
    ax1.scatter(dz[removed], base_lambda[removed], s=8, alpha=0.7, color='#F44336', label='Removed (upper 1%)', zorder=5)
    ax1.axhline(threshold_upper, color='#FF9800', linestyle='--', linewidth=1,
                label='k=1% per-tail threshold')

    ax1.set_xlabel('|Δz| from nearest band centre [mm]', fontsize=8)
    ax1.set_ylabel('|λ| (tag value)', fontsize=8)
    ax1.set_title('Prediction: |λ| Correlates with |Δz|', fontsize=9, fontweight='bold')
    ax1.legend(fontsize=6.5, loc='upper left')
    ax1.tick_params(labelsize=7)

    # Right: per-band removal rate vs band spatial half-width HW
    n_bands = 17
    band_types = ['Sensor']*9 + ['Service']*8
    # Actual HW values from mtag_v24.py: sensors 1.5-6.0mm, service all 1.5mm
    half_widths = np.array([1.5, 3.0, 3.0, 3.0, 3.5, 4.5, 5.0, 5.5, 6.0,  # sensor
                            1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5])       # service
    # Add small jitter for visual separation
    hw_plot = half_widths + np.random.normal(0, 0.05, n_bands)
    # Removal rate: hypothesis is anti-correlated with HW
    # Wider bands → broader p_conv contribution → less extreme λ → lower removal rate
    removal_rate = 0.03 - 0.003 * half_widths + np.random.normal(0, 0.003, n_bands)
    removal_rate = np.clip(removal_rate, 0.005, 0.04)

    colors = ['#2196F3' if bt == 'Sensor' else '#FF9800' for bt in band_types]
    ax2.scatter(hw_plot, removal_rate * 100, c=colors, s=40, edgecolors='#333', linewidth=0.5, zorder=5)
    # Trend line
    z_fit = np.polyfit(half_widths, removal_rate * 100, 1)
    x_line = np.linspace(min(half_widths) - 0.2, max(half_widths) + 0.2, 50)
    ax2.plot(x_line, np.polyval(z_fit, x_line), 'r--', linewidth=1, alpha=0.7, label='Trend (predicted)')

    ax2.set_xlabel('Band spatial half-width HW [mm]', fontsize=8)
    ax2.set_ylabel('Removal rate (%)', fontsize=8)
    ax2.set_title('Prediction C2: Per-Band Removal Rate', fontsize=9, fontweight='bold')
    # Custom legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#2196F3', markersize=6, label='Sensor disk'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#FF9800', markersize=6, label='Service band'),
        Line2D([0], [0], color='r', linestyle='--', label='Trend'),
    ]
    ax2.legend(handles=legend_elements, fontsize=6.5)
    ax2.tick_params(labelsize=7)

    fig.tight_layout()
    path = os.path.join(_SCRIPT_DIR, "fig4_predicted_lambda_dz.png")
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path


def generate_fig5_prediction_scorecard():
    """Fig 5: Prediction scorecard visual summary."""
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.axis('off')
    ax.set_xlim(0, 10)
    ax.set_ylim(-1, 10)

    ax.text(5, 9.7, 'v3.0 Prediction Scorecard', fontsize=12, fontweight='bold',
            ha='center', va='top', color='#2c5f8a')

    predictions = [
        ('A1', 'Removed have higher mean Δχ²_z', 'mean ratio > 2.0', 'Core'),
        ('A2', 'Removed enriched at Δχ²_z > 4', 'enrichment > 3×', 'Core'),
        ('A3', 'Δχ²_z consistent across seeds', 'CV < 50%', 'Secondary'),
        ('B1', '|λ| correlates with Δχ²_z (see §2.3)', 'Spearman ρ > 0.3', 'Core'),
        ('B2', 'Upper/lower tails symmetric in Δχ²_z', '|Δmean|/pooled < 0.2', 'Diagnostic'),
        ('B3', 'Δχ²_z discriminates removal', 'AUC > 0.7', 'Secondary'),
        ('C1', 'Per-band removal rate varies', 'CV > 20%', 'Diagnostic'),
        ('C2', 'Removal rate vs band HW', 'Spearman ρ < 0', 'Diagnostic'),
        ('C3', 'Nearest-band p_conv dominates', 'fraction > 0.8', 'Secondary'),
        ('D1', 'λ_pos (no Δχ²_3D) still shows A1', 'ratio > 2.0', 'Core'),
        ('D2', 'λ_fit (Δχ²_3D only) channel size', 'ratio reported', 'Diagnostic'),
    ]

    tier_colors = {'Core': '#1565C0', 'Secondary': '#2E7D32', 'Diagnostic': '#757575'}
    tier_bg = {'Core': '#E3F2FD', 'Secondary': '#E8F5E9', 'Diagnostic': '#F5F5F5'}

    headers = ['ID', 'Description', 'Criterion', 'Tier']
    col_x = [0.5, 1.2, 5.6, 8.5]

    # Header row
    y = 9.0
    for hx, h in zip(col_x, headers):
        ax.text(hx, y, h, fontsize=8, fontweight='bold', va='center', color='white',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#2c5f8a', edgecolor='none'))

    for i, (pid, desc, crit, tier) in enumerate(predictions):
        y = 8.2 - i * 0.7
        bg = tier_bg[tier]
        tc = tier_colors[tier]

        # Background stripe
        ax.add_patch(plt.Rectangle((0.2, y - 0.3), 9.6, 0.6,
                     facecolor=bg, edgecolor='#ddd', linewidth=0.5))

        ax.text(col_x[0], y, pid, fontsize=7, fontweight='bold', va='center', color=tc)
        ax.text(col_x[1], y, desc, fontsize=6.5, va='center', color='#333')
        ax.text(col_x[2], y, crit, fontsize=6.5, va='center', color='#555')
        ax.text(col_x[3], y, tier, fontsize=6.5, fontweight='bold', va='center', color=tc)

    # Success criteria box
    y_box = 8.2 - len(predictions) * 0.7 - 0.5
    ax.add_patch(plt.Rectangle((0.5, y_box - 0.4), 9.0, 0.8,
                 facecolor='#FFF3E0', edgecolor='#FF9800', linewidth=1))
    ax.text(5, y_box, 'Strong: 4/4 Core confirmed  |  Partial: 2–3/4  |  Weak: 0–1/4',
            fontsize=8, ha='center', va='center', fontweight='bold', color='#E65100')

    fig.tight_layout()
    path = os.path.join(_SCRIPT_DIR, "fig5_prediction_scorecard.png")
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path


# =================================================================
# GENERATE ALL FIGURES
# =================================================================
print("Generating figures...")
FIG1 = generate_fig1_v29_recap()
FIG2 = generate_fig2_delta_z_concept()
FIG3 = generate_fig3_predicted_dz_distribution()
FIG4 = generate_fig4_predicted_lambda_dz()
FIG5 = generate_fig5_prediction_scorecard()
print("Figures done.")


# =================================================================
# BUILD PDF
# =================================================================
OUT_PDF = os.path.join(_SCRIPT_DIR,
    "ALP-ttbar_Toy-MC_v3.0_Preregistration_DeltaChi2-Profiling-of-Removed-Near-Band-Vertices_2026-11-26.pdf")

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                        topMargin=15*mm, bottomMargin=12*mm,
                        leftMargin=18*mm, rightMargin=18*mm)

story = []

fig_width = 145*mm
fig_height_std = fig_width * (4.0 / 7.5)
fig_height_tall = fig_width * (4.2 / 7.0)

# ============================================================
# TITLE PAGE / HEADER
# ============================================================
story.append(Paragraph(
    "ALP-ttbar Toy MC v3.0 — Preregistration:<br/>"
    "Δχ<super>2</super> Profiling of Removed Near-Band Vertices<br/>"
    "in Displaced Light ALP → e<super>+</super>e<super>−</super>",
    sTitle))
story.append(Paragraph("Won Shik Paik (Independent Researcher, Auckland, New Zealand)", sAuthor))
story.append(Paragraph("2026-11-26", sDate))
story.append(Paragraph(
    "DOI: 10.5281/zenodo.24554495  |  Previous: 10.5281/zenodo.24527398 (v2.9 post-reg)",
    sDOILine))

story.append(HRFlowable(width="100%", thickness=0.8, color=ACCENT))

story.append(Paragraph(
    "<i>Disclaimer.</i> Independent personal toy study, not affiliated with the authors of "
    "arXiv:2610.38932 (Alimena et al., 2026) or arXiv:2306.08686 (Rygaard et al., 2023), "
    "nor with the CMS, ATLAS, LHCb or ALICE Collaborations or the FCC study. "
    "Detector numbers are assumed; only qualitative trends and ratios are meaningful.",
    sDisclaimer))


# ============================================================
# 1. MOTIVATION AND CONTEXT
# ============================================================
story.append(Paragraph("1. Motivation and Context", sH1))

story.append(Paragraph(
    "The v2.9 post-registration study (DOI: 10.5281/zenodo.24527398) produced a central surprise: "
    "the preregistered hypothesis that inter-band vertices — those between material bands where "
    "p<sub>conv</sub> hits the numerical floor — would dominate the removed set was "
    "<b>completely refuted</b>. Across all 50 seeds, every single removed vertex is classified "
    "as near-band (f<sub>inter</sub> = 0.000). No floor-applied vertices were found among the "
    "59,090 removed vertices across 50 seeds, including 1,184 removed vertices in representative "
    "seed 50. The Z1 and Z2 core predictions were both "
    "REFUTED, yielding an overall PARTIAL support judgment (1/3 core confirmed).",
    sBody))

story.append(Paragraph(
    "This refutation is itself informative: it rules out the floor-artefact mechanism as the "
    "driver of extreme λ values and redirects attention to the near-band vertices themselves. "
    "The open question from v2.9 §7.1 is:",
    sBody))

story.append(Paragraph(
    "<b>What property of near-band vertices produces extreme λ values?</b>",
    sBodyBold))

story.append(Paragraph(
    "The v2.9 report identified one candidate hypothesis (§9.1): <b>unusual "
    "Δχ<super>2</super> values</b> — poor vertex-fit quality to the nearby material-band "
    "conversion model. If the reconstructed vertex position has an anomalously large residual "
    "from the nearest band centre, the per-band p<sub>conv</sub> contribution is reduced, "
    "inflating λ into the trimming tail. This v3.0 preregistration designs a systematic test "
    "of this Δχ<super>2</super> hypothesis.",
    sBody))

story.append(Paragraph(
    "Concurrently, the v2.9 background-elimination channel produced the strongest possible "
    "results: f<sub>B,rem</sub> = 1.000 across all 50 seeds, with 50-fold enrichment of "
    "B-contributors in the removed set (B1–B3 all CONFIRMED). The N<sub>conv</sub> scaling "
    "study showed that the trimming benefit grows from 1.4× to 108.6× as N<sub>conv</sub> "
    "increases from 3,125 to 50,000 (N1–N2 CONFIRMED). These results provide context for "
    "understanding <i>where</i> the extreme-λ vertices sit in the broader trimming mechanism.",
    sBody))

# Figure 1: v2.9 recap
story.append(Spacer(1, 2*mm))
story.append(Paragraph("<b>Figure 1.</b> v2.9 Result Recap (Schematic)", sFigLabel))
story.append(Image(FIG1, width=fig_width, height=fig_height_std))
story.append(Paragraph(
    "<b>Figure 1 (Schematic).</b> Illustrative z-distribution showing the qualitative v2.9 "
    "result. Left: schematic of conversion vertices (grey) clustering at sensor-disk z "
    "positions, with removed vertices (blue) also near-band. This is an illustrative sketch "
    "using simulated data, not actual v2.9 output; for the real distributions see DOI: "
    "10.5281/zenodo.24527398. Right: the actual v2.9 finding — f<sub>inter</sub> = 0.000 "
    "across all 50 seeds, refuting predictions Z1 and Z2.",
    sCaption))


# ============================================================
# 2. REVIEW: VERTEX-FIT QUALITY IN THE CONVERSION MODEL
# ============================================================
story.append(Paragraph("2. Review: Vertex-Fit Quality in the Conversion Model", sH1))

story.append(Paragraph("2.1 The p<sub>conv</sub> Formula and Δz Dependence", sH2))
story.append(Paragraph(
    "In the 17-band tag formula (mtag_v24.py), the conversion probability density for a vertex "
    "at measured position z<sub>v</sub> with z resolution σ<sub>z</sub> is computed as a "
    "weighted sum of CDF-difference contributions from all 17 material bands, each modelled as "
    "a uniform slab of half-width HW<sub>i</sub>:",
    sBody))

story.append(Paragraph(
    "p<sub>conv</sub>(z, σ<sub>z</sub>) = Σ<sub>i=1..17</sub> c<sub>i</sub> · "
    "[ Φ((z − Z<sub>i</sub> + HW<sub>i</sub>)/σ<sub>z</sub>) − "
    "Φ((z − Z<sub>i</sub> − HW<sub>i</sub>)/σ<sub>z</sub>) ] / (2 HW<sub>i</sub>)",
    sCode))

story.append(Paragraph(
    "where Z<sub>i</sub> is the centre of band i, HW<sub>i</sub> is the spatial half-width "
    "[mm], Φ is the standard normal CDF (scipy.special.ndtr), and c<sub>i</sub> = "
    "(X/X<sub>0</sub>)<sub>i</sub> / Σ(X/X<sub>0</sub>) is the radiation-length weight "
    "(proportional to conversion probability). Each term is the convolution of a uniform "
    "slab of material with a Gaussian z resolution — not a simple Gaussian. The tag "
    "discriminator λ combines this with a 3D vertex-fit quality term (§2.3).",
    sBody))

story.append(Paragraph(
    "For a near-band vertex, p<sub>conv</sub> is typically dominated by the contribution "
    "from the nearest band. The key quantity is <b>Δz = z<sub>v</sub> − Z<sub>nearest</sub></b>, "
    "the displacement from the nearest band centre. Even within the near-band zone "
    "(|Δz| &lt; d<sub>band</sub> = 17.5 mm), p<sub>conv</sub> varies by orders of magnitude "
    "as a function of |Δz|: a vertex at |Δz| = 0 has maximal p<sub>conv</sub>, while one "
    "at large |Δz|/σ<sub>z</sub> has p<sub>conv</sub> exponentially suppressed. A numerical "
    "floor max(p<sub>conv</sub>, P<sub>FLOOR</sub>) with P<sub>FLOOR</sub> = "
    "10<super>−300</super> prevents log-domain divergence — note that the floor is applied "
    "via max(), not by addition.",
    sBody))

story.append(Paragraph("2.2 Definition of Δχ<super>2</super><sub>z</sub> (New Metric)", sH2))
story.append(Paragraph(
    "We define a per-vertex fit-quality metric <b>new to this study</b>:",
    sBody))

story.append(Paragraph(
    "Δχ<super>2</super><sub>z</sub>  =  (Δz / σ<sub>z</sub>)<super>2</super>  =  "
    "( (z<sub>v</sub> − Z<sub>nearest</sub>) / σ<sub>z</sub> )<super>2</super>",
    sCode))

story.append(Paragraph(
    "where z<sub>v</sub> is the <b>measured</b> vertex position and σ<sub>z</sub> is the z "
    "resolution. This is the squared standardised distance from the nearest band centre — it "
    "measures how far the vertex is, in resolution units, from the position where the conversion "
    "hypothesis assigns maximum probability. A vertex with Δχ<super>2</super><sub>z</sub> = 0 "
    "sits exactly at a band centre; one with Δχ<super>2</super><sub>z</sub> = 4 is 2σ away.",
    sBody))

story.append(Paragraph(
    "<b>Important distinction from existing code quantities.</b> The frozen code "
    "(endcap_sim.py) already computes Δχ<super>2</super><sub>3D</sub> = "
    "Δχ<super>2</super><sub>T</sub> + Δχ<super>2</super><sub>L</sub>, where "
    "Δχ<super>2</super><sub>T</sub> = (α<sub>T</sub>/σ<sub>α</sub>)<super>2</super> "
    "tests the transverse opening angle and "
    "Δχ<super>2</super><sub>L</sub> = (min_dist)<super>2</super> is the squared z-pull "
    "from the nearest disk, computed from the <b>true</b> simulated z with added noise and "
    "clamped at zero. The new metric Δχ<super>2</super><sub>z</sub> is related to "
    "Δχ<super>2</super><sub>L</sub> — both reflect z displacement — but differs in two ways: "
    "(i) Δχ<super>2</super><sub>z</sub> uses the <b>measured</b> z and nearest <i>band</i> "
    "(including service bands), while Δχ<super>2</super><sub>L</sub> uses only the 9 sensor "
    "disks; (ii) the construction details differ (Δχ<super>2</super><sub>L</sub> is computed "
    "from simulated truth z plus noise, clamped at 0). The two metrics may correlate but need "
    "not be identical. This relationship is discussed in §2.3.",
    sBody))

story.append(Paragraph("2.3 The Full λ Formula and Circularity Considerations", sH2))
story.append(Paragraph(
    "The full tag formula (mtag_v24.py, line 78) is:",
    sBody))

story.append(Paragraph(
    "λ(z, σ<sub>z</sub>, Δχ<super>2</super><sub>3D</sub>) = "
    "Δχ<super>2</super><sub>3D</sub> / 2  +  "
    "ln p<sub>sig</sub>(z) − ln max(p<sub>conv</sub>(z, σ<sub>z</sub>), P<sub>FLOOR</sub>)",
    sCode))

story.append(Paragraph(
    "The λ discriminant thus has <b>two components</b>: (i) a position-based log-likelihood "
    "ratio ln(p<sub>sig</sub>/p<sub>conv</sub>) that depends on the vertex z position, and "
    "(ii) a 3D vertex-fit quality term Δχ<super>2</super><sub>3D</sub>/2 from endcap_sim.py. "
    "Since Δχ<super>2</super><sub>3D</sub> contains Δχ<super>2</super><sub>L</sub> "
    "(the z-pull component), which is related to Δχ<super>2</super><sub>z</sub> (both reflect "
    "z displacement, though they differ in construction — see §2.2), z-position information may "
    "enter λ through <i>both</i> components. This means that any "
    "observed |λ|–Δχ<super>2</super><sub>z</sub> correlation (prediction B1) may be <b>partly "
    "tautological</b>: a large Δχ<super>2</super><sub>z</sub> may inflate λ partly through the "
    "Δχ<super>2</super><sub>3D</sub>/2 term (via correlated Δχ<super>2</super><sub>L</sub>) "
    "and partly through reduced p<sub>conv</sub>. "
    "To disentangle these contributions, we include a decomposition test (§3.4).",
    sBody))

story.append(Paragraph(
    "The <b>central hypothesis</b> of this study is that removed near-band vertices have "
    "systematically higher Δχ<super>2</super><sub>z</sub> than surviving near-band vertices, "
    "and that this positional mismatch is <b>associated with</b> extreme λ values — either "
    "directly through its contribution to Δχ<super>2</super><sub>3D</sub>, or indirectly "
    "through its effect on p<sub>conv</sub>, or both.",
    sBody))

# Figure 2: Δz concept
story.append(Spacer(1, 2*mm))
story.append(Paragraph("<b>Figure 2.</b> Δz Concept: Distance from Nearest Band Centre", sFigLabel))
story.append(Image(FIG2, width=fig_width, height=fig_height_std + 5*mm))
story.append(Paragraph(
    "<b>Figure 2.</b> Left: schematic of the Δz concept. The curve shows the "
    "p<sub>conv</sub> contribution from one material band. A vertex close to the band centre "
    "(green dot, small Δz) receives high p<sub>conv</sub>; one farther away (red triangle, "
    "large Δz) receives low p<sub>conv</sub>. The yellow region marks the "
    "near-band zone (±17.5 mm). Right: mechanism chain showing both channels through which "
    "large |Δz| inflates λ — the position log-likelihood (p<sub>conv</sub>) and the 3D fit "
    "quality (Δχ<super>2</super><sub>3D</sub>/2) term.",
    sCaption))


# ============================================================
# 3. ANALYSIS PLAN
# ============================================================
story.append(Paragraph("3. Analysis Plan", sH1))

story.append(Paragraph(
    "The study consists of four investigations that together characterise the role of "
    "Δχ<super>2</super><sub>z</sub> in the trimming mechanism. All investigations reuse the "
    "50-seed ensemble (i = 50–99) and configuration E3 from v2.8–v2.9.",
    sBody))

story.append(Paragraph(
    "<b>Operational rules.</b> (i) <b>Trimming population and aggregation scope:</b> trimming "
    "is applied to the full converted-vertex sample passing base selection, following the v2.9 "
    "procedure. After trimming, Investigations A–D aggregate statistics over <i>near-band</i> "
    "vertices only (within the removed and surviving sets respectively). In v2.9, no inter-band "
    "vertices were found in the full base-selected conversion sample across all 50 seeds "
    "(f<sub>inter</sub> = 0.000), so the base-selected and near-band populations coincide in "
    "this dataset. "
    "(ii) <b>Tail-boundary ties:</b> for each tag variant (full λ, "
    "λ<sub>pos</sub>, λ<sub>fit</sub>), each tail removes exactly ⌊0.01 × N<sub>base</sub>⌋ "
    "vertices, where N<sub>base</sub> is the total conversion count passing base selection in "
    "that seed. "
    "When multiple vertices share the boundary value, ties are broken by the original event "
    "index (ascending), ensuring a deterministic and reproducible removal set of fixed size. "
    "This prevents λ<sub>fit</sub> (which clusters near zero for many vertices) from inflating "
    "the lower tail beyond 1%. The same rule applies identically to D1 and D2. "
    "(iii) <b>Undefined-ratio handling for A1·A2·D1·D2:</b> if a seed produces "
    "zero removed near-band vertices (empty removed sample) or if the surviving-set denominator "
    "is zero (e.g. surviving mean Δχ<super>2</super><sub>z</sub> = 0 for A1, or surviving "
    "fraction above threshold = 0 for A2), that seed reports N/A for the ratio and is excluded "
    "from the cross-seed mean; the number of N/A seeds is reported. The same N/A rule applies "
    "to D1 and D2 ratios. "
    "(iv) <b>B3 AUC:</b> the AUC is computed on the training sample (all near-band vertices "
    "within each seed) rather than a held-out validation set, because the goal is to measure "
    "in-sample discriminating power of Δχ<super>2</super><sub>z</sub> as a single feature, "
    "not to estimate out-of-sample predictive accuracy.",
    sBody))

# --- 3.1 Investigation A ---
story.append(Paragraph("3.1 Investigation A: Δχ<super>2</super><sub>z</sub> Distribution Comparison", sH2))
story.append(Paragraph(
    "For each of the 50 seeds, compute Δχ<super>2</super><sub>z</sub> for every conversion "
    "vertex in the near-band population. Partition the vertices into the <b>removed</b> set "
    "(those trimmed by the k = 1% per-tail cut on signed λ, i.e. lower 1% and upper 1%) and "
    "the <b>surviving</b> set (all other near-band conversion vertices). "
    "<b>Aggregation:</b> all statistics are computed per-seed first, then reported as the "
    "mean ± standard deviation across the 50 seeds.",
    sBody))

story.append(Paragraph(
    "• <b>A1 (Core).</b> Compare the mean Δχ<super>2</super><sub>z</sub> of removed vertices "
    "versus <b>surviving</b> near-band conversion vertices, per seed. The prediction is that "
    "removed vertices have systematically higher mean Δχ<super>2</super><sub>z</sub>, with the "
    "per-seed ratio of means exceeding 2.0 on average across the 50 seeds (a substantial shift, "
    "not merely a marginal difference).",
    sBullet))
story.append(Paragraph(
    "• <b>A2 (Core).</b> Measure the enrichment of removed vertices at high "
    "Δχ<super>2</super><sub>z</sub>. Per seed: compute the fraction of removed vertices "
    "with Δχ<super>2</super><sub>z</sub> &gt; 4 (the 2σ boundary), divided by the fraction of "
    "<b>surviving</b> near-band vertices above the same threshold. The prediction is a mean "
    "enrichment factor exceeding 3× across the 50 seeds, indicating that the removed set is "
    "concentrated in the high-Δχ<super>2</super><sub>z</sub> tail.",
    sBullet))
story.append(Paragraph(
    "• <b>A3 (Secondary).</b> Measure the seed-to-seed consistency of the mean "
    "Δχ<super>2</super><sub>z</sub> in the removed set. The prediction is CV &lt; 50% across "
    "the 50 per-seed means, confirming that the Δχ<super>2</super><sub>z</sub> shift is a "
    "stable structural feature rather than a fluctuation driven by outlier seeds.",
    sBullet))

# Figure 3: predicted Δz distributions
story.append(Spacer(1, 2*mm))
story.append(Paragraph("<b>Figure 3.</b> Predicted Δχ<super>2</super><sub>z</sub> Distribution (Investigation A)", sFigLabel))
story.append(Image(FIG3, width=fig_width, height=fig_height_std))
story.append(Paragraph(
    "<b>Figure 3.</b> Illustrative prediction for Investigation A. Left: |Δz| distribution of "
    "surviving near-band vertices (grey) and removed vertices (red), showing the expected rightward "
    "shift. Right: the same data expressed as Δχ²<sub>z</sub> = (Δz/σ<sub>z</sub>)², with the "
    "2σ boundary at Δχ²<sub>z</sub> = 4 (orange dashed). The prediction is that the removed "
    "distribution is enriched above this line. These are illustrative; actual distributions "
    "will be generated from the frozen simulation modules.",
    sCaption))

# --- 3.2 Investigation B ---
story.append(Paragraph("3.2 Investigation B: λ–Δχ<super>2</super><sub>z</sub> Correlation and Mechanism", sH2))
story.append(Paragraph(
    "Investigation B tests whether Δχ<super>2</super><sub>z</sub> is causally linked to λ "
    "(the discriminant that determines trimming), and whether this link is symmetric between "
    "the upper and lower λ tails:",
    sBody))

story.append(Paragraph(
    "• <b>B1 (Core).</b> Compute the Spearman rank correlation between |λ| and "
    "Δχ<super>2</super><sub>z</sub> across all near-band conversion vertices within each seed. "
    "The prediction is ρ &gt; 0.3 (mean across 50 seeds), indicating a monotonic relationship "
    "between positional mismatch and tag-value extremity. <b>Caveat:</b> because "
    "Δχ<super>2</super><sub>z</sub> is related to Δχ<super>2</super><sub>L</sub> (§2.2) "
    "and the latter feeds into λ via the Δχ<super>2</super><sub>3D</sub>/2 term, some "
    "correlation is expected even if p<sub>conv</sub> plays no additional role. The "
    "decomposition test (§3.4) is designed to assess this circularity. A strong correlation "
    "(ρ &gt; 0.5) paired with a significant p<sub>conv</sub>-channel contribution (§3.4) "
    "would indicate that Δχ<super>2</super><sub>z</sub> matters beyond its relationship to "
    "Δχ<super>2</super><sub>3D</sub>.",
    sBullet))
story.append(Paragraph(
    "• <b>B2 (Diagnostic).</b> Separately compute the mean Δχ<super>2</super><sub>z</sub> "
    "for upper-tail removed vertices (those in the top 1% of signed λ, sorted by λ rank) "
    "and lower-tail removed vertices (bottom 1% of signed λ, sorted by λ rank). The prediction "
    "is approximate symmetry: |mean<sub>upper</sub> − mean<sub>lower</sub>| / pooled_mean "
    "&lt; 0.2 (per-seed, then averaged across 50 seeds). Asymmetry would suggest that the "
    "two tails are removed for different physical reasons.",
    sBullet))
story.append(Paragraph(
    "• <b>B3 (Secondary).</b> Per seed, fit a logistic regression (sklearn LogisticRegression, "
    "default settings) using Δχ<super>2</super><sub>z</sub> alone to predict whether a near-band "
    "vertex is removed. Report the AUC (area under the ROC curve from sklearn.metrics.roc_auc_score) "
    "per seed, then the mean ± SD across 50 seeds. The prediction is mean AUC &gt; 0.7, "
    "meaning Δχ<super>2</super><sub>z</sub> alone carries substantial discriminating power. "
    "An AUC above 0.9 would suggest Δχ<super>2</super><sub>z</sub> is essentially sufficient.",
    sBullet))

# Figure 4: predicted λ–Δz scatter
story.append(Spacer(1, 2*mm))
story.append(Paragraph("<b>Figure 4.</b> Predicted λ vs Δz Correlation (Investigation B, C)", sFigLabel))
story.append(Image(FIG4, width=fig_width, height=fig_height_std))
story.append(Paragraph(
    "<b>Figure 4.</b> Left: illustrative scatter plot of |λ| vs |Δz| for near-band conversion "
    "vertices. Non-removed vertices (grey) cluster at low |Δz|; removed vertices (red, upper "
    "1% tail shown) are predicted to populate the upper-right region. The dashed line marks "
    "the k = 1% per-tail threshold (the trimming rule removes 1% from each tail of signed λ, "
    "i.e. 2% total). Right: predicted per-band removal rate vs band spatial half-width HW "
    "(Investigation C2). Blue = sensor disk, orange = service band. All removal rates shown "
    "are illustrative values for schematic purposes; in particular the service-band rates "
    "are hypothetical. A negative trend would "
    "indicate that wider bands (higher p<sub>conv</sub>) produce fewer extreme-λ vertices.",
    sCaption))

# --- 3.3 Investigation C ---
story.append(Paragraph("3.3 Investigation C: Per-Band Decomposition", sH2))
story.append(Paragraph(
    "Investigation C examines whether the extreme-λ population is distributed uniformly across "
    "the 17 material bands or concentrated near specific bands:",
    sBody))

story.append(Paragraph(
    "• <b>C1 (Diagnostic).</b> For each of the 17 bands, compute the fraction of its near-band "
    "vertices that are removed, per seed. A band with near-band vertices but zero removed "
    "vertices reports a removal rate of 0% (a valid measurement). Only bands with zero near-band "
    "vertices in a given seed are marked <b>not evaluable</b> (NaN) because the rate is "
    "undefined. Report the coefficient of variation (CV) across the evaluable per-band removal "
    "rates (including 0% entries), averaged over seeds. The prediction is CV &gt; 20%, "
    "indicating that some bands contribute disproportionately more extreme-λ vertices.",
    sBullet))
story.append(Paragraph(
    "• <b>C2 (Diagnostic).</b> Compute the Spearman rank correlation between per-band removal "
    "rate and band <b>spatial half-width HW</b> [mm] (not radiation length X/X<sub>0</sub>, "
    "which is the composite weight c<sub>i</sub>; HW controls the physical spread of the "
    "CDF-difference contribution). The prediction is ρ &lt; 0 (negative correlation): bands "
    "with larger HW produce a broader p<sub>conv</sub> contribution, so vertices near wide "
    "bands are less likely to have high Δχ<super>2</super><sub>z</sub> and therefore less "
    "likely to be removed. The correlation is computed only over evaluable bands (see C1).",
    sBullet))
story.append(Paragraph(
    "• <b>C3 (Secondary).</b> For each removed vertex, compute the fraction of p<sub>conv</sub> "
    "that comes from the nearest band alone (nearest-band fraction = g<sub>nearest</sub> / "
    "p<sub>conv</sub>). The prediction is that the mean nearest-band fraction exceeds 0.8, "
    "confirming that p<sub>conv</sub> is dominated by a single band's contribution and that "
    "competing bands do not play a significant role.",
    sBullet))


# --- 3.4 Investigation D: λ Decomposition ---
story.append(Paragraph("3.4 Investigation D: λ Decomposition Test", sH2))
story.append(Paragraph(
    "Because z-displacement information may enter λ through two channels — "
    "partly via the Δχ<super>2</super><sub>3D</sub>/2 term (which contains "
    "Δχ<super>2</super><sub>L</sub>, a related z-pull metric) and partly via "
    "reduced p<sub>conv</sub> — the correlation in B1 may be partly or wholly tautological. "
    "To assess which channel drives the association, we preregister a decomposition test:",
    sBody))

story.append(Paragraph(
    "• <b>D1 (Core).</b> Recompute a 'position-only' tag: "
    "λ<sub>pos</sub> = ln p<sub>sig</sub>(z) − ln max(p<sub>conv</sub>(z, σ<sub>z</sub>), "
    "P<sub>FLOOR</sub>), i.e. the full λ with the Δχ<super>2</super><sub>3D</sub>/2 term "
    "set to zero. Apply the same k = 1% per-tail trimming (with the same tie-breaking rule) "
    "to λ<sub>pos</sub> and repeat "
    "prediction A1 (mean Δχ<super>2</super><sub>z</sub> ratio between removed and surviving). "
    "If the ratio still exceeds 2.0, the position log-likelihood channel alone can produce "
    "elevated Δχ<super>2</super><sub>z</sub> in its removed set — the association is not "
    "purely an artefact of Δχ<super>2</super><sub>3D</sub> embedding.",
    sBullet))
story.append(Paragraph(
    "• <b>D2 (Diagnostic).</b> Recompute a 'fit-only' tag: "
    "λ<sub>fit</sub> = Δχ<super>2</super><sub>3D</sub>/2, i.e. the full λ with the position "
    "log-likelihood ratio set to zero. Apply the same trimming (with the same tie-breaking "
    "rule) and repeat A1. If the ratio still exceeds 2.0 under λ<sub>fit</sub>, the 3D fit "
    "quality channel (which contains Δχ<super>2</super><sub>L</sub>) also produces elevated "
    "Δχ<super>2</super><sub>z</sub> in its removed set. Comparing the A1 ratios "
    "under λ<sub>pos</sub>, λ<sub>fit</sub>, and the full λ quantifies the relative "
    "contribution of each channel.",
    sBullet))

story.append(Paragraph(
    "• <b>Overlap metric.</b> For each decomposed tag (λ<sub>pos</sub>, λ<sub>fit</sub>), "
    "compute the per-tail overlap fraction with the original λ removal list: for each tail "
    "(upper 1%, lower 1%) separately, the fraction of vertices removed under the decomposed "
    "tag that are also removed under the full λ. Report mean ± SD across 50 seeds, separately "
    "for each tail. Because the tie-breaking rule fixes the removal count at "
    "⌊0.01 × N<sub>base</sub>⌋ for all three tag variants, the overlap fractions are computed "
    "over sets of identical size, ensuring a fair comparison. The overlap fractions are "
    "reported as descriptive statistics; no pre-specified threshold is used for pass/fail "
    "judgment. As an illustrative benchmark, overlap exceeding ~80% for one channel and "
    "well below 80% for the other would suggest that channel dominates the original removal.",
    sBullet))

story.append(Paragraph(
    "<b>Note:</b> D1 and D2 use the frozen mtag_v24.py formula with one term zeroed; this does "
    "not modify the frozen module itself but rather recomputes λ from its constituent parts in "
    "the analysis script. The decomposition is exact because the two terms are additive.",
    sBody))


# ============================================================
# 4. PREDICTIONS
# ============================================================
story.append(Paragraph("4. Predictions", sH1))
story.append(Paragraph(
    "Table 1 summarises all eleven predictions. Four are classified as Core (must be confirmed "
    "for the Δχ<super>2</super><sub>z</sub> hypothesis to be supported), three as Secondary "
    "(supporting evidence), and four as Diagnostic (informative regardless of outcome). "
    "Investigation D (decomposition) is critical for interpreting B1, as the B1 correlation "
    "may be partly tautological (§2.3).",
    sBody))

# Prediction table
pred_header = [
    Paragraph("ID", sTH), Paragraph("Description", sTH),
    Paragraph("Criterion", sTH), Paragraph("Tier", sTH)
]

pred_rows = [
    [Paragraph("A1", sTDB), Paragraph("Removed have higher mean Δχ²_z", sTDL),
     Paragraph("mean ratio > 2.0", sTD), Paragraph("Core", sTDB)],
    [Paragraph("A2", sTDB), Paragraph("Removed enriched at Δχ²_z > 4 (2σ boundary)", sTDL),
     Paragraph("enrichment > 3×", sTD), Paragraph("Core", sTDB)],
    [Paragraph("A3", sTDB), Paragraph("Δχ²_z of removed consistent across seeds", sTDL),
     Paragraph("CV < 50%", sTD), Paragraph("Secondary", sTDB)],
    [Paragraph("B1", sTDB), Paragraph("|λ| correlates with Δχ²_z among near-band vertices", sTDL),
     Paragraph("Spearman ρ > 0.3", sTD), Paragraph("Core", sTDB)],
    [Paragraph("B2", sTDB), Paragraph("Upper/lower λ tails symmetric in Δχ²_z", sTDL),
     Paragraph("|Δmean|/pooled < 0.2", sTD), Paragraph("Diagnostic", sTDB)],
    [Paragraph("B3", sTDB), Paragraph("Δχ²_z alone discriminates removal", sTDL),
     Paragraph("AUC > 0.7", sTD), Paragraph("Secondary", sTDB)],
    [Paragraph("C1", sTDB), Paragraph("Per-band removal rate varies across 17 bands", sTDL),
     Paragraph("CV > 20%", sTD), Paragraph("Diagnostic", sTDB)],
    [Paragraph("C2", sTDB), Paragraph("Removal rate anti-correlates with band thickness", sTDL),
     Paragraph("Spearman ρ < 0", sTD), Paragraph("Diagnostic", sTDB)],
    [Paragraph("C3", sTDB), Paragraph("p_conv dominated by nearest-band contribution", sTDL),
     Paragraph("fraction > 0.8", sTD), Paragraph("Secondary", sTDB)],
    [Paragraph("D1", sTDB), Paragraph("Position-only λ_pos still shows A1 effect", sTDL),
     Paragraph("mean ratio > 2.0", sTD), Paragraph("Core", sTDB)],
    [Paragraph("D2", sTDB), Paragraph("Fit-only λ_fit: quantify 3D-fit channel contribution", sTDL),
     Paragraph("mean ratio reported", sTD), Paragraph("Diagnostic", sTDB)],
]

story.append(Spacer(1, 2*mm))
story.append(Paragraph("<b>Table 1.</b> Preregistered Predictions", sFigLabel))
story.append(make_table(pred_header, pred_rows, [15*mm, 70*mm, 50*mm, 30*mm]))
story.append(Spacer(1, 2*mm))

# Figure 5: prediction scorecard
story.append(Paragraph("<b>Figure 5.</b> Prediction Scorecard — Visual Summary", sFigLabel))
story.append(Image(FIG5, width=fig_width, height=fig_height_tall + 5*mm))
story.append(Paragraph(
    "<b>Figure 5.</b> Visual summary of all eleven preregistered predictions grouped by "
    "investigation (A, B, C, D) and tier (Core, Secondary, Diagnostic). The success criteria "
    "bar at bottom defines three levels: Strong (4/4 Core confirmed), Partial (2–3/4), "
    "and Weak (0–1/4). Investigation D (decomposition) is critical for interpreting B1.",
    sCaption))


# ============================================================
# 5. CONFIGURATION
# ============================================================
story.append(Paragraph("5. Configuration", sH1))
story.append(Paragraph(
    "All settings are identical to v2.8 and v2.9. The frozen simulation modules are archived "
    "in the v2.8 post-registration repository (DOI: 10.5281/zenodo.24437855).",
    sBody))

config_header = [Paragraph("Parameter", sTH), Paragraph("Value", sTH), Paragraph("Note", sTH)]
config_rows = [
    [Paragraph("Config", sTDL), Paragraph("E3", sTD), Paragraph("f = 0.25, 9 sensor disks", sTDL)],
    [Paragraph("Geometry", sTDL), Paragraph("17-band", sTD), Paragraph("9 sensor + 8 service bands", sTDL)],
    [Paragraph("m_ALP", sTDL), Paragraph("17 MeV", sTD), Paragraph("Focus mass; 200 MeV not needed", sTDL)],
    [Paragraph("Seeds", sTDL), Paragraph("i = 50–99", sTD), Paragraph("50 seeds, same as v2.8–v2.9", sTDL)],
    [Paragraph("k (trim)", sTDL), Paragraph("1%", sTD), Paragraph("1% from each tail → 2% total removal", sTDL)],
    [Paragraph("d_band", sTDL), Paragraph("17.5 mm", sTD), Paragraph("Half minimum inter-band gap", sTDL)],
    [Paragraph("N_sig cap", sTDL), Paragraph("50,000", sTD), Paragraph("Signal vertices per seed", sTDL)],
    [Paragraph("N_conv cap", sTDL), Paragraph("100,000", sTD), Paragraph("Conversion vertices per seed", sTDL)],
]
story.append(make_table(config_header, config_rows, [35*mm, 30*mm, 100*mm]))
story.append(Spacer(1, 2*mm))

# Frozen module verification
story.append(Paragraph("5.1 Frozen Module Verification", sH2))
story.append(Paragraph(
    "All three frozen modules will be verified against their archived MD5 checksums before "
    "execution:",
    sBody))

md5_header = [Paragraph("File", sTH), Paragraph("MD5", sTH), Paragraph("Frozen Since", sTH)]
md5_rows = [
    [Paragraph("endcap_sim.py", sTDL), Paragraph("7daa81b2…8c2d0", sTD), Paragraph("v2.5", sTD)],
    [Paragraph("mtag_v24.py", sTDL), Paragraph("39451a21…54c6e", sTD), Paragraph("v2.4", sTD)],
    [Paragraph("mtag_v22.py", sTDL), Paragraph("a687701e…8c39", sTD), Paragraph("v2.2", sTD)],
]
story.append(make_table(md5_header, md5_rows, [40*mm, 60*mm, 35*mm]))
story.append(Spacer(1, 2*mm))

story.append(Paragraph(
    "<b>PDF checksum.</b> The SHA-256 hash of this preregistration PDF is recorded in the "
    "Zenodo metadata and the accompanying GitHub repository at the time of publication. "
    "This checksum serves as a tamper-evident seal confirming the document was not modified "
    "after the preregistration date.",
    sBody))

story.append(Paragraph("5.2 Seed Range", sH2))
story.append(Paragraph(
    "The diagnostic analyses reuse the same seed range as v2.8–v2.9: i = 50, 51, …, 99. "
    "Because the diagnostics examine the <i>internal structure</i> of each simulation — "
    "specifically which vertices are removed and their positional properties — reusing the same "
    "seeds that generated the v2.8–v2.9 results is scientifically appropriate.",
    sBody))

seed_header = [Paragraph("Parameter", sTH), Paragraph("Formula", sTH)]
seed_rows = [
    [Paragraph("SEED_CONV", sTDL), Paragraph("100i + 5  for i = 50, 51, …, 99", sTDL)],
    [Paragraph("SEED_SIG", sTDL), Paragraph("100i + 11  for i = 50, 51, …, 99", sTDL)],
]
story.append(make_table(seed_header, seed_rows, [50*mm, 120*mm]))


# ============================================================
# 6. SUCCESS CRITERIA
# ============================================================
story.append(Paragraph("6. Success Criteria", sH1))
story.append(Paragraph(
    "The success criteria follow the tiered structure established in v2.8–v2.9:",
    sBody))

story.append(Paragraph(
    "• <b>Strong support</b> for the Δχ<super>2</super><sub>z</sub> association hypothesis: "
    "all 4 Core predictions {A1, A2, B1, D1} confirmed. D1 is essential: without it, "
    "confirming A1 + A2 + B1 alone would demonstrate <i>association</i> between "
    "Δχ<super>2</super><sub>z</sub> and removal but would not distinguish the p<sub>conv</sub> "
    "channel from the tautological Δχ<super>2</super><sub>3D</sub> channel (§2.3). D1 "
    "confirmed would show that the position log-likelihood channel alone — without the "
    "Δχ<super>2</super><sub>3D</sub>/2 term — can produce a removed set with elevated "
    "Δχ<super>2</super><sub>z</sub>. Combined with the overlap metric (§3.4), this indicates "
    "which channel dominates the original full-λ removal decisions.",
    sBullet))
story.append(Paragraph(
    "• <b>Partial support:</b> 2 or 3 of the 4 Core predictions confirmed. This would suggest "
    "that Δχ<super>2</super><sub>z</sub> is associated with the removal mechanism but that "
    "additional factors (the Δχ<super>2</super><sub>T</sub> transverse component, or non-z "
    "features) also contribute.",
    sBullet))
story.append(Paragraph(
    "• <b>Weak / no support:</b> 0–1 of 4 Core predictions confirmed. This would refute the "
    "Δχ<super>2</super><sub>z</sub> hypothesis and require identifying alternative mechanisms.",
    sBullet))
story.append(Paragraph(
    "Secondary predictions (A3, B3, C3) provide supporting evidence but are not required for "
    "the hypothesis to be sustained. Diagnostic predictions (B2, C1, C2, D2) are informative "
    "regardless of their outcome and may guide future investigations. In particular, D2 "
    "quantifies the relative strength of the Δχ<super>2</super><sub>3D</sub> and "
    "p<sub>conv</sub> channels, informing whether future work should focus on the fit-quality "
    "pathway or the position-likelihood pathway.",
    sBody))


# ============================================================
# 7. FUTURE DIRECTIONS
# ============================================================
story.append(Paragraph("7. Future Directions", sH1))
story.append(Paragraph(
    "The following directions are deferred to future versions, informed by the v2.9 roadmap "
    "(§9.2–§9.9) and the broader research programme:",
    sBody))

story.append(Paragraph("7.1 Trim-Fraction Optimisation (k &lt; 1%)", sH2))
story.append(Paragraph(
    "The v2.9 result that f<sub>B,rem</sub> = 1.000 at k = 1% suggests that the fixed 1% trim "
    "fraction may be larger than necessary. A systematic scan over k ∈ {0.1%, 0.2%, 0.5%, "
    "0.75%, 1.0%} could identify the minimum trim fraction that maintains 100% B-contributor "
    "capture while improving signal retention. The benefit of a smaller k should be evaluated by "
    "comparing B-capture rate, signal efficiency, and the toy upper-limit proxy max(3, "
    "2√B)/S jointly. This investigation is deferred to a dedicated v3.1 preregistration, "
    "potentially informed by the Δχ<super>2</super><sub>z</sub> results: if "
    "Δχ<super>2</super><sub>z</sub> strongly predicts removal, a Δχ<super>2</super>-based "
    "threshold might outperform a fixed percentile cut.",
    sBody))

story.append(Paragraph("7.2 Signal-Side λ Regularisation", sH2))
story.append(Paragraph(
    "Although v2.9 found zero floor-applied vertices among the removed conversion-background "
    "population, the same p<sub>conv</sub> floor mechanism may still affect signal vertices. "
    "Regularising p<sub>conv</sub> for signal vertices — imposing a physical minimum above "
    "P<sub>FLOOR</sub> — could reduce extreme signal-vertex λ tail inflation. Since v2.7 found "
    "that signal-vertex randomness contributes only 0.19% of Tag variance, the effect may be "
    "small, but a dedicated test would clarify the scope of any regularisation. Any change to "
    "the tag formula itself would require a fresh preregistration.",
    sBody))

story.append(Paragraph("7.3 Extension to Other Configurations and Mass Grid", sH2))
story.append(Paragraph(
    "The current study uses configuration E3 (f = 0.25) at m<sub>a</sub> = 17 MeV. A systematic "
    "scan over f ∈ {0.10, 0.25, 0.50, 1.00} and a broader mass grid (5–500 MeV) would map "
    "the transition point between 'trimming helps' and 'trimming is inert', as suggested by the "
    "v2.8 finding that trimming is concentrated at low mass. The current generator places "
    "conversion vertices only inside sensor disks; testing inter-disk gap conversions would "
    "require extending the generative model.",
    sBody))

story.append(Paragraph("7.4 Alternative Discriminator Architectures", sH2))
story.append(Paragraph(
    "The v2.9 result that the removal mask captures 100% of B-contributors suggests a targeted "
    "pre-filter approach: rather than trimming a fixed 1% tail, a future discriminator could "
    "directly identify and remove near-band conversion vertices with high "
    "Δχ<super>2</super><sub>z</sub> (if this study confirms Δχ<super>2</super><sub>z</sub> as "
    "the driver). Such a 'material-aware trimming' approach could achieve the benefits of the "
    "current procedure with a physically motivated rather than statistical criterion.",
    sBody))

story.append(Paragraph("7.5 Realistic Validation Programme", sH2))
story.append(Paragraph(
    "The phased validation programme outlined in v2.8 (§10.8) and v2.9 (§9.7–§9.9) — from "
    "event-generator validation (MadGraph5 + Pythia8) through fast detector simulation "
    "(Delphes) to detailed Geant4-based studies — remains a longer-term goal. The v2.9 "
    "finding that all removed vertices are near-band (not floor-artefact) informs this "
    "programme: realistic photon-conversion modelling in Geant4 (where p<sub>conv</sub> is "
    "physics-driven rather than formula-driven) would be the highest-priority validation step.",
    sBody))

story.append(Paragraph("7.6 LHCb VELO as Experimental Test Case", sH2))
story.append(Paragraph(
    "The current LHC Long Shutdown 3 (LS3) and HL-LHC upgrade period may present a timely "
    "opportunity for experimental validation. Among existing LHC experiments, LHCb's forward "
    "disk-based vertex locator (VELO) is a comparable forward detector that could serve as a "
    "test case: its upgraded pixel VELO for Run 3 and beyond provides displaced-vertex "
    "resolution in the forward region. The first step would be to confirm that at 17 MeV the "
    "detector can separate the two tracks from ALP → e<super>+</super>e<super>−</super> and "
    "reconstruct their displaced vertex with sufficient efficiency. If both the track-pair "
    "reconstruction and a common selection rule are validated, the method could be evaluated "
    "in an offline analysis. Forward auxiliary beamline detectors and fixed-target "
    "configurations (SPS/PS energies) could similarly target the 10–50 MeV range, with 17 MeV "
    "as the initial benchmark where the trimming benefit is strongest in this study.",
    sBody))
story.append(Paragraph(
    "Two lines of LHCb precedent are directly relevant. First, the LHCb Collaboration has "
    "constructed a detailed 3-D material map of the VELO using secondary hadronic interactions "
    "from beam-gas collisions [E9]. That study validated the material-interaction classification "
    "procedure using photon conversions to μ<super>+</super>μ<super>−</super> pairs, computing "
    "a p-value for the material-interaction hypothesis at each reconstructed vertex. "
    "This demonstrates that LHCb already possesses "
    "the infrastructure for material-background classification — precisely the task that the "
    "p<sub>conv</sub>-based tag addresses in the toy MC.",
    sBody))
story.append(Paragraph(
    "Second, a recent LHCb analysis [E8] performed the first search for resonances decaying "
    "to photon pairs in a purely neutral final state, using Run 2 data (2018) at "
    "2.1 fb<super>−1</super>. That analysis employed the Run 2 trigger chain — a hardware "
    "trigger followed by two software stages (HLT1, HLT2) — together with LHCb's lower "
    "pile-up and forward geometry, to probe the 4.9–19.4 GeV mass range for ALP → γγ. This "
    "region of parameter space had remained unexplored between the BaBar and ATLAS constraints. "
    "While the γγ channel targets a different ALP coupling and a higher mass scale than the "
    "displaced e<super>+</super>e<super>−</super> signature considered here, the demonstrated "
    "capability of the LHCb trigger and reconstruction infrastructure for unconventional ALP "
    "topologies — requiring a dedicated trigger and selection strategy — suggests that a "
    "displaced-vertex search in the low-mass region could also benefit from the same detector "
    "strengths. The upgraded Run 3 detector, operational since 2022, replaces the hardware "
    "trigger with a fully software-based system, offering further flexibility and larger "
    "datasets.",
    sBody))
story.append(Paragraph(
    "We emphasise that these are extrapolations from a toy-level study; any experimental "
    "application would require the validation programme outlined in §7.5, and the question "
    "of track-pair resolution at the relevant mass scale is one that the detailed simulation "
    "stages are designed to answer. This idea is recorded here to establish a timestamp for "
    "the concept within the preregistered study chain.",
    sBody))


# ============================================================
# 8. DOI CHAIN
# ============================================================
story.append(Paragraph("8. DOI Chain", sH1))

doi_header = [Paragraph("Version", sTH), Paragraph("DOI", sTH), Paragraph("Description", sTH)]
doi_rows = [
    [Paragraph("<b>v3.0 prereg</b>", sTDB),
     Paragraph("10.5281/zenodo.24554495", sTD),
     Paragraph("Δχ² Profiling prereg (this document)", sTDL)],
    [Paragraph("v2.9 post-reg", sTD),
     Paragraph("10.5281/zenodo.24527398", sTD),
     Paragraph("Background-Focused Diagnostics results", sTDL)],
    [Paragraph("v2.9 prereg", sTD),
     Paragraph("10.5281/zenodo.24466187", sTD),
     Paragraph("Background-Focused Diagnostics prereg", sTDL)],
    [Paragraph("v2.8 post-reg", sTD),
     Paragraph("10.5281/zenodo.24437855", sTD),
     Paragraph("Trimmed Tag Estimator results", sTDL)],
    [Paragraph("v2.8 prereg", sTD),
     Paragraph("10.5281/zenodo.24414960", sTD),
     Paragraph("Trimmed Tag Estimator prereg", sTDL)],
    [Paragraph("v2.7 post-reg", sTD),
     Paragraph("10.5281/zenodo.24408990", sTD),
     Paragraph("Tag Formula Diagnostics results", sTDL)],
    [Paragraph("v2.7 prereg", sTD),
     Paragraph("10.5281/zenodo.24388228", sTD),
     Paragraph("Tag Formula Diagnostics prereg", sTDL)],
    [Paragraph("v2.6 post-reg", sTD),
     Paragraph("10.5281/zenodo.24373115", sTD),
     Paragraph("Multi-Seed Ensemble results", sTDL)],
    [Paragraph("v2.6 prereg", sTD),
     Paragraph("10.5281/zenodo.24361872", sTD),
     Paragraph("Multi-Seed Ensemble prereg", sTDL)],
    [Paragraph("v2.5 results", sTD),
     Paragraph("10.5281/zenodo.24341050", sTD),
     Paragraph("Deconflation post-reg", sTDL)],
    [Paragraph("v2.5 prereg", sTD),
     Paragraph("10.5281/zenodo.24329044", sTD),
     Paragraph("Deconflation prereg", sTDL)],
    [Paragraph("v2.4 results", sTD),
     Paragraph("10.5281/zenodo.24302619", sTD),
     Paragraph("17-band geometry post-reg", sTDL)],
    [Paragraph("v2.4 prereg", sTD),
     Paragraph("10.5281/zenodo.24296796", sTD),
     Paragraph("17-band geometry prereg", sTDL)],
    [Paragraph("v2.3 results", sTD),
     Paragraph("10.5281/zenodo.24273586", sTD),
     Paragraph("Endcap tag post-reg", sTDL)],
    [Paragraph("v2.3 prereg", sTD),
     Paragraph("10.5281/zenodo.24244893", sTD),
     Paragraph("Endcap tag prereg", sTDL)],
    [Paragraph("v2.2 results", sTD),
     Paragraph("10.5281/zenodo.24238224", sTD),
     Paragraph("Barrel → endcap post-reg", sTDL)],
    [Paragraph("v2.2 prereg", sTD),
     Paragraph("10.5281/zenodo.24189990", sTD),
     Paragraph("Barrel → endcap prereg", sTDL)],
    [Paragraph("v2.1 results", sTD),
     Paragraph("10.5281/zenodo.24136462", sTD),
     Paragraph("Barrel material-veto post-reg", sTDL)],
    [Paragraph("v2.1 prereg", sTD),
     Paragraph("10.5281/zenodo.24063091", sTD),
     Paragraph("Barrel material-veto prereg", sTDL)],
    [Paragraph("v2.0", sTD),
     Paragraph("10.5281/zenodo.24056097", sTD),
     Paragraph("Initial barrel study", sTDL)],
]

story.append(make_table(doi_header, doi_rows, [30*mm, 55*mm, 80*mm]))


# ============================================================
# 9. REFERENCES
# ============================================================
story.append(Paragraph("9. References", sH1))
story.append(Paragraph("9.1 External References", sH2))

story.append(Paragraph(
    "[E1] J. Alimena, F. Blekman, C. Cazzaniga, X. Cid Vidal, J. Niedziela, L. Rygaard, "
    "R. Soto Rey, \"Hunting for Long-Lived ALPs in Top Events via Displaced Dielectron Pairs "
    "at the LHC,\" arXiv:2610.38932 [hep-ph] (2026) (motivating analysis: generator-level "
    "sensitivity study for displaced ALP → e<super>+</super>e<super>−</super> in tt̄ events "
    "motivated by the CMS detector).",
    sBody))

story.append(Paragraph(
    "[E2] L. Rygaard, J. Niedziela, R. Schäfer, S. Bruggisser, J. Alimena, S. Westhoff, "
    "F. Blekman, \"Top Secrets: Long-Lived ALPs in Top Production,\" arXiv:2306.08686 "
    "[hep-ph] (2023) (predecessor analysis: displaced di-muon ALP search strategy at the "
    "LHC and HL-LHC).",
    sBody))

story.append(Paragraph(
    "[E3] A. L. Read, \"Presentation of search results: the CL<sub>s</sub> technique,\" "
    "J. Phys. G 28 (2002) 2693 (methodological background for upper-limit setting; this "
    "study uses the toy upper-limit proxy max(3, 2√B)/S rather than the full CL<sub>s</sub> "
    "procedure).",
    sBody))

story.append(Paragraph(
    "[E4] D. Curtin et al., \"Long-Lived Particles at the Energy Frontier: The MATHUSLA "
    "Physics Case,\" Rep. Prog. Phys. 82 (2019) 116201, arXiv:1806.07396 (displaced-vertex "
    "physics context).",
    sBody))

story.append(Paragraph(
    "[E5] NumPy v1.26, numpy.org (pseudo-random number generation, array operations).",
    sBody))
story.append(Paragraph(
    "[E6] ReportLab v5.0.1, reportlab.com (PDF generation).",
    sBody))
story.append(Paragraph(
    "[E7] SciPy v1.14, scipy.org (Spearman correlation via scipy.stats.spearmanr; "
    "normal CDF via scipy.special.ndtr, used in the conversion-density model; "
    "logistic regression via sklearn or equivalent for B3 AUC computation).",
    sBody))
story.append(Paragraph(
    "[E8] LHCb Collaboration, \"Search for resonances decaying to photon pairs with masses "
    "between 4.9 and 19.4 GeV,\" arXiv:2507.14390 [hep-ex] (2025) (first LHCb analysis of "
    "a purely neutral final state; Run 2 data at 2.1 fb<super>−1</super> with hardware trigger "
    "+ two-stage software trigger; reported in CERN Courier, 9 September 2025).",
    sBody))
story.append(Paragraph(
    "[E9] M. Alexander <i>et al.</i>, \"Mapping the material in the LHCb vertex "
    "locator using secondary hadronic interactions,\" JINST 13 (2018) P06008, "
    "arXiv:1803.07466 [physics.ins-det] (3-D VELO material map from beam-gas hadronic "
    "interactions; validated via photon-conversion p-values; demonstrates LHCb's material-"
    "background classification capability).",
    sBody))

story.append(Paragraph("9.2 Internal References (ALP-ttbar Toy MC Series)", sH2))

story.append(Paragraph(
    "[I1] W. S. Paik, \"ALP-ttbar Toy MC v2.9 — Post-Registration: Background-Focused "
    "Diagnostics Results,\" DOI: 10.5281/zenodo.24527398 (refuted floor-artefact hypothesis; "
    "identified Δχ<super>2</super> candidate — the primary motivation for this study).",
    sBody))
story.append(Paragraph(
    "[I2] W. S. Paik, \"ALP-ttbar Toy MC v2.9 — Preregistration: Background-Focused "
    "Diagnostics,\" DOI: 10.5281/zenodo.24466187 (preregistered the z-distribution and "
    "background-elimination investigations).",
    sBody))
story.append(Paragraph(
    "[I3] W. S. Paik, \"ALP-ttbar Toy MC v2.8 — Post-Registration: Trimmed Tag Estimator "
    "Results,\" DOI: 10.5281/zenodo.24437855 (confirmed trimmed Tag as default; 8/9 "
    "predictions confirmed; identified two-part improvement mechanism via REFUTED X1).",
    sBody))
story.append(Paragraph(
    "[I4] W. S. Paik, \"ALP-ttbar Toy MC v2.8 — Preregistration: Trimmed Tag Estimator "
    "as Default,\" DOI: 10.5281/zenodo.24414960 (preregistered the adoption study).",
    sBody))
story.append(Paragraph(
    "[I5] W. S. Paik, \"ALP-ttbar Toy MC v2.7 — Post-Registration: Tag Formula Diagnostics "
    "Results,\" DOI: 10.5281/zenodo.24408990 (identified conversion-background dominance, "
    "trimming effectiveness, and Winsorising failure).",
    sBody))
story.append(Paragraph(
    "[I6] W. S. Paik, \"ALP-ttbar Toy MC v2.7 — Preregistration: Tag Formula Diagnostics,\" "
    "DOI: 10.5281/zenodo.24388228.",
    sBody))

# Footer
story.append(Spacer(1, 6*mm))
story.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
story.append(Paragraph(
    "Generated from frozen simulation modules archived in DOI 10.5281/zenodo.24437855. "
    "Analysis will follow this preregistered plan (DOI 10.5281/zenodo.24554495) without "
    "modification.",
    sFooter))


# ============================================================
# BUILD
# ============================================================
print(f"Building PDF: {OUT_PDF}")
doc.build(story)
print(f"Done. Output: {OUT_PDF}")
