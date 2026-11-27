#!/usr/bin/env python3
"""
Builds and renders the 1024x1024 editorial news broadsheet for
Thursday, 26 November 2026 (make.fun news-image-20261126).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_DIR = Path(__file__).resolve().parent
HTML_PATH = REPO_DIR / "broadsheet.html"
RAW_PNG_PATH = REPO_DIR / "_raw_render.png"
ENTRY_PNG_PATH = REPO_DIR / "entry.png"
PREVIEW_300_PATH = REPO_DIR / "_preview_300.png"

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

# Region color palette (9 full-name regions summing to 38 unique stories)
REGIONS = [
    ("Europe", 8, "#1D4ED8"),
    ("Sub-Saharan Africa", 5, "#15803D"),
    ("Middle East & N. Africa", 4, "#B91C1C"),
    ("North America", 4, "#B45309"),
    ("Latin America", 4, "#0F766E"),
    ("East Asia", 4, "#6D28D9"),
    ("Southeast Asia", 3, "#C2410C"),
    ("South & Central Asia", 3, "#0369A1"),
    ("Oceania & Global", 3, "#334155"),
]

# Epistemic badges
BADGE_STYLES = {
    "O": ("OFFICIAL", "#1E3A8A", "#FFFFFF"),
    "C": ("CONFIRMED", "#14532D", "#FFFFFF"),
    "R": ("REPORTED", "#92400E", "#FFFFFF"),
    "CL": ("CLAIM", "#991B1B", "#FFFFFF"),
}


def build_world_map_svg() -> str:
    """
    Build a crisp dark dot-matrix world map (#334155 dots on warm parchment)
    with 11 color-coded numbered pins synced to the 11 illustrated cards.
    Map viewBox: 0 0 330 148
    """
    # Simplified accurate continent polygons in lon [-170, 180], lat [-55, 75]
    # Converted to x in [8, 322], y in [8, 138]
    def proj(lon: float, lat: float) -> tuple[float, float]:
        x = 8.0 + (lon + 170.0) / 350.0 * 314.0
        y = 10.0 + (75.0 - lat) / 132.0 * 126.0
        return x, y

    # Bounding ellipses / polygons for clean crisp dot-matrix land masses
    land_polys = [
        # North America
        [(-165, 65), (-140, 70), (-110, 68), (-82, 62), (-60, 48), (-72, 41), (-80, 26), (-95, 29), (-105, 19), (-84, 9), (-88, 15), (-115, 32), (-125, 48), (-145, 60)],
        # Greenland
        [(-52, 60), (-42, 61), (-20, 72), (-32, 76), (-56, 72)],
        # South America
        [(-78, 9), (-62, 11), (-48, 0), (-35, -8), (-42, -23), (-55, -35), (-68, -54), (-74, -46), (-72, -18), (-81, -4)],
        # Europe
        [(-9, 37), (4, 43), (15, 45), (26, 41), (38, 46), (52, 54), (58, 68), (28, 70), (14, 68), (5, 60), (2, 51), (-8, 43)],
        # UK / Ireland
        [(-8, 52), (-1, 51), (1, 58), (-6, 58)],
        # Africa
        [(-17, 15), (-10, 34), (10, 37), (32, 31), (43, 12), (51, 11), (41, -3), (38, -20), (28, -33), (18, -34), (12, -18), (9, 4), (-8, 5)],
        # Madagascar
        [(44, -25), (49, -14), (50, -16), (47, -25)],
        # Middle East & Asia
        [(35, 36), (48, 30), (58, 22), (52, 13), (44, 13), (35, 28)],
        [(52, 54), (60, 68), (110, 72), (168, 65), (158, 54), (138, 48), (128, 35), (120, 23), (108, 11), (101, 2), (96, 16), (88, 22), (78, 8), (68, 24), (58, 26), (46, 38), (42, 43)],
        # Japan
        [(130, 31), (136, 35), (142, 43), (145, 44), (140, 36), (132, 32)],
        # Maritime SE Asia (Sumatra, Java, Borneo, Philippines)
        [(96, 5), (105, -6), (116, -8), (115, -5), (103, 0)],
        [(109, 2), (118, 6), (118, -3), (110, -3)],
        [(120, 18), (125, 13), (126, 7), (122, 11)],
        # Australia
        [(114, -22), (130, -12), (143, -11), (153, -27), (148, -38), (135, -34), (115, -34)],
        # New Zealand
        [(167, -46), (173, -41), (178, -37), (175, -36), (169, -43)],
    ]

    def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
        inside = False
        n = len(poly)
        j = n - 1
        for i in range(n):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
                inside = not inside
            j = i
        return inside

    # Generate crisp dark dot grid (step 5px) for high-contrast map legibility at 300px
    dots = []
    for gx in range(10, 322, 5):
        for gy in range(10, 136, 5):
            lon = (gx - 8.0) / 314.0 * 350.0 - 170.0
            lat = 75.0 - (gy - 10.0) / 124.0 * 132.0
            if any(point_in_poly(lon, lat, poly) for poly in land_polys):
                dots.append(f'<circle cx="{gx}" cy="{gy}" r="1.6" fill="#1E293B"/>')

    # 11 story pins synced to Cards 1..11
    pins = [
        (1, 4.3, 50.8, "#1D4ED8"),     # 1 Brussels EU/ECB
        (2, 47.9, 29.3, "#B91C1C"),    # 2 Kuwait / Jazan Gulf
        (3, -74.0, 40.7, "#B45309"),   # 3 US East Coast Storm
        (4, 34.4, 31.3, "#B91C1C"),    # 4 Gaza Deir al-Balah
        (5, -74.1, 4.7, "#0F766E"),    # 5 Colombia / Brazil
        (6, 106.8, -6.2, "#C2410C"),   # 6 Indonesia Rupiah
        (7, 38.7, 9.0, "#15803D"),     # 7 Ethiopia / Badme
        (8, -3.2, 55.9, "#1D4ED8"),    # 8 Scotland Fossil
        (9, 77.2, 28.6, "#0369A1"),    # 9 India World Bank
        (10, 149.1, -35.3, "#334155"), # 10 Australia / NZ
        (11, -87.6, 41.9, "#B45309"),  # 11 US NFL Thanksgiving
    ]

    # Small visual nudges to prevent pin collisions
    nudges = {
        1: (6, 4),
        8: (-7, -5),
        2: (8, 5),
        4: (-7, -4),
        3: (6, 2),
        11: (-9, -5),
    }

    pin_svg = []
    for num, lon, lat, color in pins:
        px, py = proj(lon, lat)
        dx, dy = nudges.get(num, (0, 0))
        px += dx
        py += dy
        pin_svg.append(
            f'<g>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7.0" fill="{color}" stroke="#FBF8F0" stroke-width="1.5"/>'
            f'<text x="{px:.1f}" y="{py + 2.8:.1f}" text-anchor="middle" font-family="Arial,sans-serif" '
            f'font-size="7.8" font-weight="900" fill="#FFFFFF">{num}</text>'
            f'</g>'
        )

    return f"""
    <svg viewBox="0 0 330 144" width="330" height="142" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;height:142px;background:#E5DEC9;border:1px solid #B6AC99;border-radius:3px;">
      <g stroke="#CFC5B0" stroke-width="0.65" stroke-dasharray="2,2">
        <line x1="0" y1="40" x2="330" y2="40"/>
        <line x1="0" y1="78" x2="330" y2="78"/>
        <line x1="0" y1="112" x2="330" y2="112"/>
        <line x1="82" y1="0" x2="82" y2="144"/>
        <line x1="165" y1="0" x2="165" y2="144"/>
        <line x1="248" y1="0" x2="248" y2="144"/>
      </g>
      <g>{''.join(dots)}</g>
      <g>{''.join(pin_svg)}</g>
      <rect x="4" y="128" width="136" height="12" rx="2" fill="#0F172A" fill-opacity="0.86"/>
      <text x="8" y="136.8" font-family="Arial,sans-serif" font-size="7.2" font-weight="800" fill="#FFFFFF">PINS 1–11 MATCH ILLUSTRATED CARDS</text>
    </svg>
    """


def lead_art_ecb() -> str:
    """Editorial vector illustration for Lead #1: Brussels ECB Presidency & €1.58T Budget Summit."""
    stars = []
    import math
    for i in range(12):
        ang = i * (2 * math.pi / 12) - math.pi / 2
        sx = 78 + 27 * math.cos(ang)
        sy = 50 + 27 * math.sin(ang)
        stars.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="2.1" fill="#FACC15"/>')

    return f"""
    <svg viewBox="0 0 306 108" width="306" height="108" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;height:106px;border-radius:3px;">
      <defs>
        <linearGradient id="euBg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#0F2557"/>
          <stop offset="100%" stop-color="#1E3A8A"/>
        </linearGradient>
      </defs>
      <rect width="306" height="108" fill="url(#euBg)"/>
      <g stroke="#3B82F6" stroke-opacity="0.18" stroke-width="0.7">
        <line x1="0" y1="27" x2="306" y2="27"/><line x1="0" y1="54" x2="306" y2="54"/><line x1="0" y1="81" x2="306" y2="81"/>
        <line x1="154" y1="0" x2="154" y2="108"/>
      </g>
      <circle cx="78" cy="50" r="36" fill="#172554" stroke="#60A5FA" stroke-width="1.4" stroke-dasharray="3,2"/>
      {''.join(stars)}
      <text x="78" y="61" text-anchor="middle" font-family="Georgia,serif" font-size="33" font-weight="900" fill="#FFFFFF">€</text>
      <rect x="14" y="90" width="128" height="14" rx="2" fill="#FACC15"/>
      <text x="78" y="99.8" text-anchor="middle" font-family="Arial,sans-serif" font-size="8.0" font-weight="900" fill="#0F172A">ECB: HERNÁNDEZ DE COS</text>

      <text x="164" y="16" font-family="Arial,sans-serif" font-size="8.4" font-weight="900" fill="#BFDBFE" letter-spacing="0.2">2028–34 MFF (€1.58T)</text>
      <text x="164" y="30" font-family="Arial,sans-serif" font-size="7.6" font-weight="700" fill="#E2E8F0">Defense &amp; Ukraine</text>
      <rect x="164" y="33.5" width="132" height="10.5" rx="2" fill="#1E293B"/>
      <rect x="164" y="33.5" width="78" height="10.5" rx="2" fill="#38BDF8"/>
      <text x="246" y="41.5" font-family="Arial,sans-serif" font-size="7.2" font-weight="800" fill="#FFFFFF">FR/DE RIFT</text>

      <text x="164" y="56" font-family="Arial,sans-serif" font-size="7.6" font-weight="700" fill="#E2E8F0">Cohesion &amp; Farm Aid</text>
      <rect x="164" y="59.5" width="132" height="10.5" rx="2" fill="#1E293B"/>
      <rect x="164" y="59.5" width="70" height="10.5" rx="2" fill="#F59E0B"/>
      <text x="238" y="67.5" font-family="Arial,sans-serif" font-size="7.2" font-weight="800" fill="#FDE68A">ES/IT PUSH</text>

      <rect x="164" y="79" width="132" height="23" rx="2.5" fill="#991B1B" stroke="#FCA5A5" stroke-width="1"/>
      <text x="230" y="89.5" text-anchor="middle" font-family="Arial,sans-serif" font-size="8.4" font-weight="900" fill="#FFFFFF">SUMMIT DEADLOCKED</text>
      <text x="230" y="98.5" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.0" font-weight="700" fill="#FECACA">DEFERRED TO MID-DECEMBER</text>
    </svg>
    """


def lead_art_gulf() -> str:
    """Editorial vector illustration for Lead #2: Gulf Drone Strikes in Kuwait & Saudi Jazan."""
    return """
    <svg viewBox="0 0 306 108" width="306" height="108" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;height:106px;border-radius:3px;">
      <defs>
        <linearGradient id="gulfSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#271216"/>
          <stop offset="100%" stop-color="#451A1A"/>
        </linearGradient>
      </defs>
      <rect width="306" height="108" fill="url(#gulfSky)"/>
      <path d="M16,20 L114,14 L152,39 L194,35 L218,58 L178,94 L110,99 L44,78 Z" fill="#6B3A2A" fill-opacity="0.65" stroke="#D97706" stroke-width="1.2"/>
      <path d="M122,16 Q162,20 198,35 L188,43 Q154,34 118,26 Z" fill="#1E3A5F" stroke="#60A5FA" stroke-width="0.8"/>
      <path d="M38,24 L74,88 L60,96 L24,32 Z" fill="#1E3A5F" stroke="#60A5FA" stroke-width="0.8"/>

      <circle cx="128" cy="26" r="15" fill="none" stroke="#EF4444" stroke-width="1.1" stroke-dasharray="3,2"/>
      <circle cx="128" cy="26" r="8" fill="#EF4444" fill-opacity="0.35"/>
      <circle cx="128" cy="26" r="3.8" fill="#FEF08A" stroke="#DC2626" stroke-width="1.5"/>
      <rect x="146" y="7" width="152" height="33" rx="2.5" fill="#0F172A" fill-opacity="0.9" stroke="#EF4444" stroke-width="1"/>
      <text x="152" y="18" font-family="Arial,sans-serif" font-size="8.2" font-weight="900" fill="#FCA5A5">KUWAIT AIR-DEFENSE SITE</text>
      <text x="152" y="28" font-family="Arial,sans-serif" font-size="7.5" font-weight="700" fill="#FFFFFF">2 Italian technicians killed</text>
      <text x="152" y="36.5" font-family="Arial,sans-serif" font-size="6.8" fill="#FDE68A">Kuwait/Italy blame Iran · Iran denies</text>

      <circle cx="70" cy="77" r="13" fill="none" stroke="#F97316" stroke-width="1.1" stroke-dasharray="2,2"/>
      <circle cx="70" cy="77" r="4" fill="#FEF08A" stroke="#EA580C" stroke-width="1.5"/>
      <path d="M76,79 Q96,88 114,86" fill="none" stroke="#FACC15" stroke-width="1.8" stroke-dasharray="3,2"/>
      <polygon points="114,86 108,82 109,90" fill="#FACC15"/>

      <rect x="146" y="47" width="152" height="34" rx="2.5" fill="#0F172A" fill-opacity="0.9" stroke="#F97316" stroke-width="1"/>
      <text x="152" y="58.5" font-family="Arial,sans-serif" font-size="8.2" font-weight="900" fill="#FDBA74">JAZAN REFINERY (SAUDI)</text>
      <text x="152" y="68.5" font-family="Arial,sans-serif" font-size="7.5" font-weight="700" fill="#FFFFFF">1 killed · partial shutdown</text>
      <text x="152" y="77" font-family="Arial,sans-serif" font-size="6.8" fill="#FED7AA">Saudi-led strikes hit Houthi Yemen</text>

      <rect x="8" y="89" width="290" height="14" rx="2" fill="#991B1B"/>
      <text x="153" y="98.8" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.7" font-weight="900" fill="#FFFFFF" letter-spacing="0.3">DUAL GULF ESCALATION · DEFENSE &amp; OIL TARGETED</text>
    </svg>
    """


def lead_art_storm() -> str:
    """Editorial vector illustration for Lead #3: US 70 mph Thanksgiving Storm."""
    return """
    <svg viewBox="0 0 306 108" width="306" height="108" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;height:106px;border-radius:3px;">
      <defs>
        <linearGradient id="stormSky" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#0F172A"/>
          <stop offset="55%" stop-color="#1E293B"/>
          <stop offset="100%" stop-color="#334155"/>
        </linearGradient>
      </defs>
      <rect width="306" height="108" fill="url(#stormSky)"/>
      <g fill="none" stroke="#38BDF8" stroke-opacity="0.55">
        <ellipse cx="76" cy="49" rx="50" ry="34" stroke-width="1.1" stroke-dasharray="4,3"/>
        <ellipse cx="76" cy="49" rx="34" ry="22" stroke-width="1.5"/>
        <ellipse cx="76" cy="49" rx="19" ry="12" stroke-width="2" stroke="#F59E0B"/>
      </g>
      <g stroke="#93C5FD" stroke-width="1.3" stroke-linecap="round" stroke-opacity="0.7">
        <line x1="18" y1="16" x2="40" y2="30"/><line x1="110" y1="14" x2="134" y2="28"/>
        <line x1="22" y1="72" x2="48" y2="82"/><line x1="106" y1="68" x2="132" y2="80"/>
      </g>
      <text x="76" y="52" text-anchor="middle" font-family="Arial,sans-serif" font-size="11.5" font-weight="900" fill="#FDE047">70 MPH</text>
      <text x="76" y="63" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.2" font-weight="800" fill="#E0F2FE">EAST COAST GALES</text>

      <g fill="#020617" stroke="#475569" stroke-width="0.7">
        <rect x="152" y="46" width="18" height="40"/>
        <rect x="172" y="34" width="20" height="52"/>
        <rect x="194" y="52" width="16" height="34"/>
        <rect x="212" y="26" width="22" height="60"/>
        <rect x="236" y="42" width="18" height="44"/>
        <rect x="256" y="54" width="22" height="32"/>
        <rect x="280" y="40" width="16" height="46"/>
      </g>
      <polygon points="222,7 210,27 220,27 212,44 232,21 221,21" fill="#FACC15"/>
      <rect x="152" y="8" width="144" height="33" rx="2.5" fill="#B45309" fill-opacity="0.95" stroke="#FDE68A" stroke-width="1"/>
      <text x="224" y="21.5" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" font-weight="900" fill="#FFFFFF">~1,000,000 OUT</text>
      <text x="224" y="33" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.2" font-weight="800" fill="#FEF3C7">PA · NJ · NY · MD · VA OUTAGES</text>

      <rect x="8" y="89" width="290" height="14" rx="2" fill="#0369A1"/>
      <text x="153" y="98.8" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.5" font-weight="900" fill="#FFFFFF" letter-spacing="0.25">MACY'S PARADE POSTPONED · HOLIDAY FLIGHTS DISRUPTED</text>
    </svg>
    """


def mini_svg(kind: str, color: str) -> str:
    """Compact crisp 42x34 editorial vignette SVGs for the 8 mini-cards."""
    icons = {
        "gaza": f"""
            <rect width="42" height="34" rx="3" fill="#FEF2F2" stroke="{color}" stroke-width="1"/>
            <path d="M6,27 L12,17 L18,27 M18,27 L24,13 L30,27 M28,27 L34,19 L38,27" fill="none" stroke="{color}" stroke-width="1.6"/>
            <circle cx="29" cy="9" r="3.5" fill="{color}" fill-opacity="0.25" stroke="{color}" stroke-width="1.2"/>
            <line x1="29" y1="4" x2="29" y2="14" stroke="{color}" stroke-width="1"/>
            <line x1="24" y1="9" x2="34" y2="9" stroke="{color}" stroke-width="1"/>
        """,
        "latam": f"""
            <rect width="42" height="34" rx="3" fill="#F0FDFA" stroke="{color}" stroke-width="1"/>
            <rect x="6" y="7" width="14" height="20" rx="2" fill="{color}"/>
            <text x="13" y="20" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.5" font-weight="900" fill="#FFF">PIX</text>
            <path d="M23,12 L36,12 M23,17 L33,17 M23,22 L36,22" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>
            <line x1="25" y1="7" x2="35" y2="27" stroke="#DC2626" stroke-width="1.7"/>
        """,
        "rupiah": f"""
            <rect width="42" height="34" rx="3" fill="#FFF7ED" stroke="{color}" stroke-width="1"/>
            <polyline points="5,10 13,13 20,17 28,20 36,27" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round"/>
            <polygon points="36,27 30,26 35,21" fill="{color}"/>
            <text x="6" y="29" font-family="Arial,sans-serif" font-size="7.5" font-weight="900" fill="#7C2D12">18.4K</text>
        """,
        "horn": f"""
            <rect width="42" height="34" rx="3" fill="#F0FDF4" stroke="{color}" stroke-width="1"/>
            <path d="M10,7 L28,11 L35,21 L22,29 L11,24 Z" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="1.4"/>
            <line x1="15" y1="12" x2="27" y2="14" stroke="#DC2626" stroke-width="1.8" stroke-dasharray="2,1.5"/>
            <circle cx="21" cy="13" r="2.2" fill="#DC2626"/>
        """,
        "fossil": f"""
            <rect width="42" height="34" rx="3" fill="#EFF6FF" stroke="{color}" stroke-width="1"/>
            <path d="M7,20 Q16,9 28,15 Q34,18 37,15" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>
            <line x1="13" y1="14" x2="11" y2="23" stroke="{color}" stroke-width="1.2"/>
            <line x1="18" y1="12" x2="17" y2="22" stroke="{color}" stroke-width="1.2"/>
            <line x1="23" y1="13" x2="23" y2="22" stroke="{color}" stroke-width="1.2"/>
            <circle cx="33" cy="14" r="2.2" fill="{color}"/>
            <path d="M6,27 Q14,24 22,27 Q30,30 37,27" fill="none" stroke="#0284C7" stroke-width="1.4"/>
        """,
        "india": f"""
            <rect width="42" height="34" rx="3" fill="#F0F9FF" stroke="{color}" stroke-width="1"/>
            <rect x="6" y="21" width="6" height="8" fill="{color}"/>
            <rect x="14" y="15" width="6" height="14" fill="{color}"/>
            <rect x="22" y="10" width="6" height="19" fill="{color}"/>
            <rect x="30" y="6" width="6" height="23" fill="#0284C7"/>
        """,
        "oceania": f"""
            <rect width="42" height="34" rx="3" fill="#F8FAFC" stroke="{color}" stroke-width="1"/>
            <path d="M7,19 L14,12 L24,13 L28,22 L20,27 L10,25 Z" fill="{color}" fill-opacity="0.24" stroke="{color}" stroke-width="1.4"/>
            <path d="M31,26 L36,21 L37,24 L33,28 Z" fill="{color}"/>
            <text x="6" y="10" font-family="Arial,sans-serif" font-size="6.8" font-weight="900" fill="{color}">BILL '26</text>
        """,
        "nfl": f"""
            <rect width="42" height="34" rx="3" fill="#FFFBEB" stroke="{color}" stroke-width="1"/>
            <ellipse cx="21" cy="15" rx="14" ry="8.5" fill="{color}"/>
            <line x1="15" y1="15" x2="27" y2="15" stroke="#FFF" stroke-width="1.5"/>
            <line x1="18" y1="12.5" x2="18" y2="17.5" stroke="#FFF" stroke-width="1.2"/>
            <line x1="21" y1="12.5" x2="21" y2="17.5" stroke="#FFF" stroke-width="1.2"/>
            <line x1="24" y1="12.5" x2="24" y2="17.5" stroke="#FFF" stroke-width="1.2"/>
            <text x="21" y="31" text-anchor="middle" font-family="Arial,sans-serif" font-size="7.5" font-weight="900" fill="#78350F">0:03 LEFT</text>
        """,
    }
    return f'<svg viewBox="0 0 42 34" width="42" height="34" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;display:block;">{icons[kind]}</svg>'


def badge_html(code: str, full: bool = False) -> str:
    label, bg, fg = BADGE_STYLES[code]
    text = label if full else code
    pad = "1px 4px" if full else "0.5px 3.2px"
    fs = "7.2px" if full else "7.0px"
    return (
        f'<span style="display:inline-block;background:{bg};color:{fg};'
        f'font-family:Arial,sans-serif;font-size:{fs};font-weight:800;'
        f'padding:{pad};border-radius:2px;letter-spacing:0.25px;line-height:1.15;vertical-align:middle;">'
        f'{text}</span>'
    )


def build_html() -> str:
    region_strip = "".join(
        f'<span class="reg-item"><span class="reg-dot" style="background:{c};"></span>'
        f'<b>{name}</b> <span class="reg-num">{cnt}</span></span>'
        for name, cnt, c in REGIONS
    )

    leads = [
        {
            "num": 1,
            "color": "#1D4ED8",
            "region": "EUROPE · MACRO & EU",
            "badges": ["O"],
            "art": lead_art_ecb(),
            "headline": "Eurozone Picks Hernández de Cos for ECB; €1.58T Budget Talks Stall",
            "stat": "1ST SPANISH ECB CHIEF · €1.58T MFF DEFERRED TO DEC",
            "body": (
                "At a special Brussels summit, eurozone leaders backed Spain's Pablo Hernández de Cos "
                "(BIS chief) to succeed Christine Lagarde in Feb 2027, with France's Laurence Boone and "
                "Germany's Markus Brunnermeier for board seats. Parallel 2028–34 budget talks deadlocked "
                "between fiscal hawks and cohesion advocates. <i>(EU Council · Guardian)</i>"
            ),
            "why": "Reshapes euro leadership while exposing EU budget rifts.",
        },
        {
            "num": 2,
            "color": "#B91C1C",
            "region": "MIDDLE EAST · SECURITY",
            "badges": ["C", "CL"],
            "art": lead_art_gulf(),
            "headline": "Gulf Drone Strikes Kill 2 Italians in Kuwait, Hit Saudi Jazan Refinery",
            "stat": "3 DEAD AT 2 GULF SITES · IRAN DENIES · YEMEN STRUCK",
            "body": (
                "Drones hit a Kuwaiti air-defense site, killing two Italian Rheinmetall technicians; "
                "Kuwait and Italy blamed Iran, which FM Abbas Araghchi denied. Separately, a projectile "
                "struck Saudi Arabia's Jazan refinery, killing a Nepalese worker and triggering "
                "Saudi-led retaliatory airstrikes across Houthi-held Yemen. <i>(CNN · Xinhua)</i>"
            ),
            "why": "Dual military and oil strikes widen Gulf risks beyond Gaza.",
        },
        {
            "num": 3,
            "color": "#B45309",
            "region": "NORTH AMERICA · WEATHER",
            "badges": ["C"],
            "art": lead_art_storm(),
            "headline": "70 mph Thanksgiving Storm Cuts Power to ~1M, Delays Macy's Parade",
            "stat": "~1M CUSTOMERS DARK · HISTORIC NYC PARADE POSTPONED",
            "body": (
                "A destructive East Coast and Midwest wind-and-rain system knocked out power to nearly "
                "900,000–1 million customers across PA, NJ, NY, MD, and VA. Dangerous gusts and coastal "
                "flooding forced the historic postponement of New York's Macy's Thanksgiving Day Parade "
                "and disrupted peak holiday flights. <i>(CBS · PBS)</i>"
            ),
            "why": "Paralyzes peak US holiday travel and strains coastal grids.",
        },
    ]

    minis = [
        {
            "num": 4, "color": "#B91C1C", "region": "MIDDLE EAST · GAZA", "badge": "O", "icon": "gaza",
            "title": "Dawn Strike Kills Gaza Education Deputy Khaled Abu Nada",
            "stat": "DEIR AL-BALAH · HAMAS BUREAU OFFICIAL",
            "body": "Israeli Apache strike hits apartment during dawn prayers, killing Abu Nada &amp; wife; Netanyahu/Katz cite economy role. <i>(CNN · ToI)</i>",
        },
        {
            "num": 5, "color": "#0F766E", "region": "LATIN AMERICA · TRADE", "badge": "O", "icon": "latam",
            "title": "Colombia Drops BRICS Bank Bid; Brazil Defies US Pix Push",
            "stat": "BOGOTÁ PIVOTS · BRASÍLIA HOLDS LINE",
            "body": "Colombia formally halts BRICS &amp; NDB membership push; Brazil rejects US tariff threats over Pix instant payments &amp; aircraft. <i>(SociedadMedia)</i>",
        },
        {
            "num": 6, "color": "#C2410C", "region": "SOUTHEAST ASIA · FX", "badge": "C", "icon": "rupiah",
            "title": "Indonesian Rupiah Hits Record Low Past Rp 18,400/USD",
            "stat": "ALL-TIME LOW · BANK INDONESIA INTERVENES",
            "body": "Currency breaches historic trough on Fed rate jitters, MSCI market-review caution &amp; month-end dollar demand. <i>(Kompas · CNN ID)</i>",
        },
        {
            "num": 7, "color": "#15803D", "region": "SUB-SAHARAN AFRICA", "badge": "O", "icon": "horn",
            "title": "Ethiopia's Abiy Rules Out Eritrea Invasion Amid Badme Clashes",
            "stat": "HORN OF AFRICA · BORDER FLASHPOINT",
            "body": "PM tells parliament Addis Ababa will not invade for Red Sea access, but warns Asmara over arming rivals near Badme. <i>(AfricaConf)</i>",
        },
        {
            "num": 8, "color": "#1D4ED8", "region": "EUROPE · SCIENCE", "badge": "C", "icon": "fossil",
            "title": "345M-Yr Scottish Fossil 'Lizzie' Ruled Aquatic, Not Reptile",
            "stat": "X-RAY SCANS REVEAL BONE GILLS &amp; TEETH",
            "body": "Oxford, AMNH &amp; ESRF synchrotron scans of <i>Westlothiana lizziae</i> rewrite early vertebrate transition from water to land. <i>(ScienceDaily)</i>",
        },
        {
            "num": 9, "color": "#0369A1", "region": "SOUTH ASIA · FINANCE", "badge": "O", "icon": "india",
            "title": "World Bank Approves India UPLIFT Infrastructure Bond Deal",
            "stat": "PRIVATE CAPITAL · CLEAN ENERGY &amp; CITIES",
            "body": "Executive board clears financing &amp; guarantee package to deepen India's bond markets and scale urban infrastructure. <i>(World Bank)</i>",
        },
        {
            "num": 10, "color": "#334155", "region": "OCEANIA · POLICY", "badge": "O", "icon": "oceania",
            "title": "Australia Passes Trade Treaty Bill; NZ Staff Protest RNZ Cuts",
            "stat": "TREATY REFORM LAW · 58+ NZ MEDIA CUTS",
            "body": "Canberra enacts Trade &amp; Investment Agreements (Consultation) Bill 2026; Radio New Zealand staff rally against layoffs. <i>(AU Parl · RNZ)</i>",
        },
        {
            "num": 11, "color": "#B45309", "region": "NORTH AMERICA · SPORTS", "badge": "O", "icon": "nfl",
            "title": "Historic NFL Thanksgiving: All 3 Games Won in Final 3 Secs",
            "stat": "BEARS 39-35 · EAGLES 39-38 · BILLS 13-10",
            "body": "Bears stun Lions (3s); Eagles erase record 21-pt deficit vs Cowboys (2s); Bills edge Chiefs on buzzer 57-yd FG in rain. <i>(CBS · Guardian)</i>",
        },
    ]

    # 27 unique wire items (zero overlap with Cards 1..11; exact region counts sum to 38)
    wire_col1 = [
        ("O", "#1D4ED8", "UK Parliament", "Tables <i>Cutting Costs (EU Partnership) Bill</i> aligning food-safety & carbon markets.", "GOV.UK"),
        ("R", "#1D4ED8", "Europe · IISS", "Report warns Russia-directed arson & explosive sabotage across Europe roughly doubled.", "IISS"),
        ("O", "#1D4ED8", "UK Defense", "MoD begins contacting nearly 100,000 military veterans to update strategic reserve.", "Atalayar"),
        ("O", "#1D4ED8", "Estonia", "Cabinet approves draft National Space Activities Act to grow commercial space sector.", "SpaceWatch"),
        ("O", "#1D4ED8", "Berlin", "Ex-EU chief Borrell warns Chatham House Europe's double standards erode Global South trust.", "Chatham H."),
        ("O", "#1D4ED8", "Venice", "3rd International Conference of Armenian Studies Centers opens at Ca' Foscari Univ.", "ArmRadio"),
        ("C", "#B45309", "California", "El Niño-driven historic King Tides and surges trigger coastal flooding across SoCal.", "InsideClimate"),
        ("O", "#B45309", "Canada", "Ottawa rolls out targeted regional business funding to buffer shifting US trade tariffs.", "Canada.ca"),
        ("O", "#0F766E", "Brazil", "Embraer & state firm ALADA sign G2G pact for KC-390 & Super Tucano exports.", "Mostra BID"),
        ("C", "#0F766E", "Pará, Brazil", "Ero Copper halts Tucumã mine after heavy rains overwhelm water-control systems.", "Ero Copper"),
        ("R", "#0F766E", "LATAM LNG", "S&P Global tracks weekly LATAM & Caribbean LNG imports rising to 430,000 tonnes.", "S&P Global"),
        ("O", "#B91C1C", "Gaza · UN", "OCHA warns winter shelter crisis, soaring food prices & >600 aid workers killed.", "UN OCHA"),
        ("O", "#B91C1C", "Jordan", "UNESCO & partners launch marine biodiversity education at Aqaba World Heritage Reserve.", "UNESCO"),
        ("O", "#15803D", "Nairobi", "UN-Habitat opens intergovernmental housing talks & launches Housing Knowledge Platform.", "UN-Habitat"),
    ]

    wire_col2 = [
        ("O", "#15803D", "Sudan · IOM", "Over 383,000 displaced in Kordofan (15,310 fled in Nov, 90% from West Kordofan).", "IOM"),
        ("O", "#15803D", "Uganda", "UNESCO & lawmakers back Education Plus pledge to keep girls in school & cut HIV.", "UNESCO"),
        ("O", "#15803D", "DR Congo", "Kinshasa urges EU nations to drop proposed Rwanda offshore migration return hubs.", "M. Plaut"),
        ("O", "#6D28D9", "China · SCS", "Defense Ministry slams updated Australia–Philippines pact, vowing countermeasures.", "PRC MoD"),
        ("O", "#6D28D9", "Beijing", "Premier Li Qiang meets ADB chief Masato Kanda to deepen Asian regional connectivity.", "Xinhua"),
        ("O", "#6D28D9", "Tokyo · ICC", "Keio Univ. & ICC open 2nd Asia-Pacific Forum with ICC President Judge Tomoko Akane.", "ICC/Keio"),
        ("R", "#6D28D9", "Taiwan", "19.6M voters enter final pre-vote day amid nuclear referendum & disinfo warnings.", "AsiaNews"),
        ("O", "#C2410C", "Hanoi · Trade", "2nd CPTPP–EU Dialogue backs WTO reform, e-commerce & resilient supply chains.", "GOV.UK"),
        ("R", "#C2410C", "ASEAN Energy", "ACE projects AI data centers will drive 20.7% of SE Asia power growth through 2030.", "ACE"),
        ("O", "#0369A1", "Tashkent", "UNDP, Uzbekistan & Green Climate Fund host Central Asia climate early-warning forum.", "UNDP"),
        ("R", "#0369A1", "South Asia", "India, Bangladesh & Pakistan exporters prepare consultations on US Sec. 301 tariffs.", "ArabNews"),
        ("O", "#334155", "Global · Sea", "UNCTAD <i>Maritime Transport 2026</i> warns near-zero trade growth from Red Sea shocks.", "UNCTAD"),
        ("O", "#334155", "Global · Ed", "UNESCO <i>Literacy for Life</i> resolution notes 88% adult & 93% youth global literacy.", "UNESCO"),
    ]

    def render_wire_list(items: list[tuple[str, str, str, str, str]]) -> str:
        rows = []
        for code, rcol, place, desc, src in items:
            rows.append(
                f'<div class="wire-row">'
                f'<span class="wire-bar" style="background:{rcol};"></span>'
                f'{badge_html(code, full=False)}'
                f'<span class="wire-txt"><b>{place}:</b> {desc} <span class="wire-src">({src})</span></span>'
                f'</div>'
            )
        return "".join(rows)

    lead_cards_html = []
    for ld in leads:
        badges = " ".join(badge_html(b, full=True) for b in ld["badges"])
        lead_cards_html.append(f"""
        <article class="lead-card" style="border-top:3.5px solid {ld['color']};">
          <div class="card-eyebrow">
            <span class="pin-pill" style="background:{ld['color']};">{ld['num']}</span>
            <span class="eyebrow-reg" style="color:{ld['color']};">{ld['region']}</span>
            <span class="eyebrow-badges">{badges}</span>
          </div>
          <div class="lead-art">{ld['art']}</div>
          <h2 class="lead-hl">{ld['headline']}</h2>
          <div class="lead-stat" style="border-left:3px solid {ld['color']};">{ld['stat']}</div>
          <p class="lead-body">{ld['body']}</p>
          <div class="lead-why"><span class="why-lbl">WHY IT MATTERS:</span> {ld['why']}</div>
        </article>
        """)

    mini_cards_html = []
    for mn in minis:
        mini_cards_html.append(f"""
        <article class="mini-card" style="border-top:3px solid {mn['color']};">
          <div class="mini-eyebrow">
            <span class="pin-pill-sm" style="background:{mn['color']};">{mn['num']}</span>
            <span class="mini-reg" style="color:{mn['color']};">{mn['region']}</span>
            <span style="margin-left:auto;">{badge_html(mn['badge'], full=False)}</span>
          </div>
          <div class="mini-top">
            <h3 class="mini-hl">{mn['title']}</h3>
            {mini_svg(mn['icon'], mn['color'])}
          </div>
          <div class="mini-stat" style="border-left:2.5px solid {mn['color']};">{mn['stat']}</div>
          <p class="mini-body">{mn['body']}</p>
        </article>
        """)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>World in One Day — Thursday, 26 November 2026</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1024px;
    height: 1024px;
    overflow: hidden;
    background: #EFE9DB;
    color: #0F172A;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .page {{
    width: 1024px;
    height: 1024px;
    padding: 7px 13px 6px 13px;
    display: flex;
    flex-direction: column;
    gap: 5.5px;
    background: #EFE9DB;
  }}

  /* ZONE 1: MASTHEAD */
  .masthead {{
    border-top: 3.5px solid #0F172A;
    border-bottom: 2px solid #0F172A;
    padding: 4px 0 4px 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .mast-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }}
  .mast-left {{
    display: flex;
    flex-direction: column;
    gap: 2px;
  }}
  .mast-date {{
    display: inline-block;
    background: #991B1B;
    color: #FFFFFF;
    font-size: 12.2px;
    font-weight: 900;
    padding: 2px 7px;
    border-radius: 2px;
    letter-spacing: 0.4px;
    text-transform: uppercase;
  }}
  .mast-sub {{
    font-size: 8.3px;
    font-weight: 800;
    color: #334155;
    letter-spacing: 0.25px;
  }}
  .mast-title {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 32px;
    font-weight: 900;
    color: #0F172A;
    letter-spacing: -0.6px;
    line-height: 0.94;
  }}
  .mast-kpis {{
    display: flex;
    gap: 5px;
    align-items: center;
  }}
  .kpi-chip {{
    background: #E4DCC9;
    border: 1px solid #94A3B8;
    border-radius: 3px;
    padding: 2.5px 6.5px;
    text-align: center;
    line-height: 1.05;
  }}
  .kpi-num {{
    display: block;
    font-size: 12px;
    font-weight: 900;
    color: #0F172A;
  }}
  .kpi-lbl {{
    display: block;
    font-size: 6.7px;
    font-weight: 800;
    color: #334155;
    letter-spacing: 0.35px;
  }}
  .region-bar {{
    display: flex;
    flex-wrap: nowrap;
    justify-content: space-between;
    align-items: center;
    background: #E4DCC9;
    border: 1px solid #B6AC99;
    border-radius: 2px;
    padding: 2.5px 7px;
    font-size: 8.2px;
    color: #0F172A;
  }}
  .reg-item {{
    display: inline-flex;
    align-items: center;
    gap: 3px;
    white-space: nowrap;
  }}
  .reg-dot {{
    width: 6.8px;
    height: 6.8px;
    border-radius: 50%;
    display: inline-block;
  }}
  .reg-num {{
    font-weight: 900;
    color: #334155;
  }}

  /* ZONE 2: 3 LEAD CARDS */
  .leads-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    height: 274px;
  }}
  .lead-card {{
    background: #FBF8F0;
    border: 1px solid #BFB6A4;
    border-radius: 3px;
    padding: 5px 8px 5px 8px;
    display: flex;
    flex-direction: column;
    gap: 3.8px;
    height: 274px;
    overflow: hidden;
  }}
  .card-eyebrow {{
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 8.2px;
    font-weight: 900;
    letter-spacing: 0.35px;
  }}
  .pin-pill {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 15px;
    height: 15px;
    border-radius: 50%;
    color: #FFFFFF;
    font-size: 9px;
    font-weight: 900;
    flex-shrink: 0;
  }}
  .eyebrow-badges {{
    margin-left: auto;
    display: inline-flex;
    gap: 3px;
  }}
  .lead-hl {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 14.8px;
    font-weight: 900;
    line-height: 1.12;
    color: #0F172A;
    letter-spacing: -0.2px;
  }}
  .lead-stat {{
    background: #E8E0CE;
    padding: 2px 6px;
    font-size: 8.2px;
    font-weight: 900;
    color: #0F172A;
    letter-spacing: 0.2px;
    border-radius: 1.5px;
  }}
  .lead-body {{
    font-size: 9.2px;
    line-height: 1.24;
    color: #1E293B;
  }}
  .lead-body i {{
    color: #475569;
    font-style: italic;
    font-size: 8.4px;
  }}
  .lead-why {{
    margin-top: auto;
    border-top: 1px dashed #B6AC99;
    padding-top: 3px;
    font-size: 8.4px;
    line-height: 1.15;
    color: #0F172A;
    font-weight: 700;
  }}
  .why-lbl {{
    font-weight: 900;
    color: #991B1B;
    letter-spacing: 0.2px;
  }}

  /* ZONE 3: 8 MINI CARDS (4x2) */
  .minis-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    grid-template-rows: repeat(2, 1fr);
    gap: 6px 8px;
    height: 236px;
  }}
  .mini-card {{
    background: #FBF8F0;
    border: 1px solid #BFB6A4;
    border-radius: 3px;
    padding: 4.5px 7px 4.5px 7px;
    display: flex;
    flex-direction: column;
    gap: 3px;
    overflow: hidden;
  }}
  .mini-eyebrow {{
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 7.5px;
    font-weight: 900;
    letter-spacing: 0.3px;
  }}
  .pin-pill-sm {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 13.5px;
    height: 13.5px;
    border-radius: 50%;
    color: #FFFFFF;
    font-size: 8px;
    font-weight: 900;
    flex-shrink: 0;
  }}
  .mini-top {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 5px;
  }}
  .mini-hl {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 11.4px;
    font-weight: 900;
    line-height: 1.13;
    color: #0F172A;
  }}
  .mini-stat {{
    background: #EBE4D3;
    padding: 1.2px 4.5px;
    font-size: 7.2px;
    font-weight: 900;
    color: #0F172A;
    letter-spacing: 0.15px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .mini-body {{
    font-size: 8.5px;
    line-height: 1.2;
    color: #1E293B;
  }}
  .mini-body i {{
    color: #475569;
    font-size: 7.9px;
  }}

  /* ZONE 4: BOTTOM GLOBAL DESK */
  .bottom-desk {{
    display: grid;
    grid-template-columns: 332px 1fr;
    gap: 9px;
    height: 394px;
    overflow: hidden;
  }}
  .left-intel {{
    display: flex;
    flex-direction: column;
    gap: 5px;
    height: 394px;
    overflow: hidden;
  }}
  .panel-title {{
    font-size: 8.5px;
    font-weight: 900;
    color: #0F172A;
    letter-spacing: 0.4px;
    text-transform: uppercase;
    border-bottom: 1.5px solid #0F172A;
    padding-bottom: 1.5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .utc-box {{
    background: #FBF8F0;
    border: 1px solid #BFB6A4;
    border-radius: 3px;
    padding: 4.5px 6.5px;
  }}
  .utc-track {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 3.5px 6px;
    margin-top: 3.5px;
  }}
  .utc-slot {{
    font-size: 7.8px;
    line-height: 1.16;
    color: #1E293B;
    border-left: 2px solid #1D4ED8;
    padding-left: 4px;
  }}
  .utc-slot b {{
    display: block;
    font-size: 7.6px;
    color: #0F172A;
  }}
  .audit-box {{
    background: #F6ECE8;
    border: 1px solid #B91C1C;
    border-left: 3.5px solid #B91C1C;
    border-radius: 3px;
    padding: 5px 7px;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-evenly;
    gap: 2px;
  }}
  .audit-hdr {{
    font-size: 8.3px;
    font-weight: 900;
    color: #991B1B;
    letter-spacing: 0.3px;
  }}
  .audit-item {{
    font-size: 8.1px;
    line-height: 1.22;
    color: #0F172A;
  }}
  .audit-tag {{
    display: inline-block;
    background: #7F1D1D;
    color: #FFFFFF;
    font-size: 6.8px;
    font-weight: 800;
    padding: 0.5px 3.5px;
    border-radius: 2px;
    margin-right: 3px;
  }}

  /* RIGHT: 27 WIRE STORIES */
  .wire-panel {{
    background: #FBF8F0;
    border: 1px solid #BFB6A4;
    border-radius: 3px;
    padding: 5px 8px 4.5px 8px;
    display: flex;
    flex-direction: column;
    gap: 3.5px;
    height: 394px;
    overflow: hidden;
  }}
  .wire-legend {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 7.6px;
    font-weight: 700;
    color: #334155;
    text-transform: none;
    letter-spacing: 0;
  }}
  .wire-cols {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
    flex: 1;
    min-height: 0;
  }}
  .wire-col {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 1.5px;
  }}
  .wire-row {{
    display: flex;
    align-items: flex-start;
    gap: 3.8px;
    font-size: 8.55px;
    line-height: 1.15;
    color: #0F172A;
    border-bottom: 0.5px dotted #CFC5B0;
    padding-bottom: 1.5px;
  }}
  .wire-row:last-child {{
    border-bottom: none;
    padding-bottom: 0;
  }}
  .wire-bar {{
    width: 2.6px;
    height: 10px;
    border-radius: 1px;
    flex-shrink: 0;
    margin-top: 2px;
  }}
  .wire-txt {{
    flex: 1;
  }}
  .wire-src {{
    color: #475569;
    font-size: 7.6px;
    font-weight: 700;
  }}
  .method-note {{
    background: #E4DCC9;
    border: 1px solid #B6AC99;
    border-radius: 2px;
    padding: 3px 5.5px;
    font-size: 7.4px;
    line-height: 1.18;
    color: #0F172A;
  }}

  /* FOOTER */
  .footer {{
    border-top: 1.5px solid #0F172A;
    padding-top: 2px;
    display: flex;
    justify-content: space-between;
    font-size: 7.6px;
    font-weight: 800;
    color: #1E293B;
    letter-spacing: 0.25px;
    height: 14px;
  }}
</style>
</head>
<body>
<div class="page">

  <!-- ZONE 1: MASTHEAD & REGION BAR -->
  <header class="masthead">
    <div class="mast-row">
      <div class="mast-left">
        <div class="mast-date">THURSDAY, 26 NOVEMBER 2026</div>
        <div class="mast-sub">00:00–23:59 UTC · SINGLE-DAY GLOBAL EDITION</div>
      </div>
      <h1 class="mast-title">WORLD IN ONE DAY</h1>
      <div class="mast-kpis">
        <div class="kpi-chip"><span class="kpi-num">38</span><span class="kpi-lbl">STORIES</span></div>
        <div class="kpi-chip"><span class="kpi-num">7</span><span class="kpi-lbl">CONTINENTS</span></div>
        <div class="kpi-chip"><span class="kpi-num">9</span><span class="kpi-lbl">REGIONS</span></div>
        <div class="kpi-chip"><span class="kpi-num">12+</span><span class="kpi-lbl">BEATS</span></div>
      </div>
    </div>
    <div class="region-bar">{region_strip}</div>
  </header>

  <!-- ZONE 2: 3 DOMINANT LEAD CARDS -->
  <section class="leads-grid">
    {''.join(lead_cards_html)}
  </section>

  <!-- ZONE 3: 8 MINI-CARDS (4x2 GRID) -->
  <section class="minis-grid">
    {''.join(mini_cards_html)}
  </section>

  <!-- ZONE 4: MAP + UTC + DATE CHECK + 27 WIRE STORIES -->
  <section class="bottom-desk">
    <div class="left-intel">
      <div>
        <div class="panel-title"><span>GLOBAL GEOGRAPHY · 7 CONTINENTS</span><span style="color:#475569;font-size:7.6px;">38 VERIFIED EVENTS</span></div>
        <div style="margin-top:4px;">{build_world_map_svg()}</div>
      </div>

      <div class="utc-box">
        <div class="panel-title" style="border-bottom-width:1px;"><span>THE DAY IN UTC</span><span style="color:#475569;font-size:7.3px;">26 NOV 2026</span></div>
        <div class="utc-track">
          <div class="utc-slot"><b>03:30 UTC</b>Gaza dawn strike; Asia FX open</div>
          <div class="utc-slot"><b>07:00 UTC</b>Rupiah hits 18.4K; Hanoi trade</div>
          <div class="utc-slot"><b>11:30 UTC</b>Kuwait &amp; Jazan Gulf strikes</div>
          <div class="utc-slot"><b>15:00 UTC</b>EU picks ECB chief; MFF stalls</div>
          <div class="utc-slot"><b>17:30 UTC</b>US 70 mph storm; parade halt</div>
          <div class="utc-slot"><b>22:00 UTC</b>NFL 3-sec thriller tripleheader</div>
        </div>
      </div>

      <div class="audit-box">
        <div class="audit-hdr">DATE CHECK · LEFT OUT (NOT 26 NOV)</div>
        <div class="audit-item"><span class="audit-tag">NOV 25</span>FCC SpaceX 1M "Starmind" satellite approval (prior day)</div>
        <div class="audit-item"><span class="audit-tag">NOV 25</span>Cairo Al-Warraq fuel tanker blast killing 31 (prior day)</div>
        <div class="audit-item"><span class="audit-tag">NOV 25</span>South Africa High Court Ramaphosa Phala Phala ruling</div>
        <div class="audit-item"><span class="audit-tag">NOV 27</span>Taiwan local election polls &amp; NFL Black Friday game</div>
      </div>
    </div>

    <div class="wire-panel">
      <div class="panel-title">
        <span>GLOBAL WIRE · 27 MORE VERIFIED STORIES (ZERO DUPLICATES)</span>
        <span class="wire-legend">
          {badge_html('O')} Official
          {badge_html('C')} Confirmed
          {badge_html('R')} Reported
          {badge_html('CL')} Claim
        </span>
      </div>
      <div class="wire-cols">
        <div class="wire-col">{render_wire_list(wire_col1)}</div>
        <div class="wire-col">
          {render_wire_list(wire_col2)}
          <div class="method-note">
            <b>EDITORIAL SCOPE:</b> Strictly events occurring or officially released on <b>Thu 26 Nov 2026</b>.
            11 illustrated cards + 27 wire briefs = <b>38 unique items</b> across 9 regions (8+5+4+4+4+4+3+3+3).
          </div>
        </div>
      </div>
    </div>
  </section>

  <footer class="footer">
    <span>WORLD IN ONE DAY · THURSDAY, 26 NOVEMBER 2026 (00:00–23:59 UTC)</span>
    <span>11 ILLUSTRATED + 27 WIRE = 38 UNIQUE STORIES · ALL CLAIMS &amp; DISPUTES LABELED</span>
  </footer>

</div>
</body>
</html>
"""


def find_edge() -> str:
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Microsoft Edge not found")


def compute_telemetry(img_path: Path) -> dict:
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    # 300x300 downscale matching judge inspection scale
    im300 = im.resize((300, 300), Image.Resampling.LANCZOS)
    im300.save(PREVIEW_300_PATH)
    g300 = np.asarray(im300.convert("L"), dtype=np.float32)

    def edge_score(patch: np.ndarray) -> float:
        gx = np.abs(np.diff(patch, axis=1))
        gy = np.abs(np.diff(patch, axis=0))
        return float((gx.mean() + gy.mean()) / 2.0)

    # 4 vertical zones on 300x300 (top ~25px, lead 25-112, mini 112-186, bottom 186-300)
    top_e = edge_score(g300[:26, :])
    lead_e = edge_score(g300[26:112, :])
    mini_e = edge_score(g300[112:186, :])
    bot_e = edge_score(g300[186:, :])
    edge300 = edge_score(g300)
    gray1024 = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    light_pct = float((gray1024 > 200).mean() * 100.0)

    return {
        "width": im.width,
        "height": im.height,
        "bytes": img_path.stat().st_size,
        "TOP_E": round(top_e, 2),
        "LEAD_E": round(lead_e, 2),
        "MINI_E": round(mini_e, 2),
        "BOT_E": round(bot_e, 2),
        "EDGE300": round(edge300, 2),
        "LIGHT_PCT": round(light_pct, 2),
    }


def main() -> None:
    # Verify exact mathematical story count before rendering
    total_regions = sum(c for _, c, _ in REGIONS)
    assert total_regions == 38, f"Region sum mismatch: {total_regions}"

    HTML_PATH.write_text(build_html(), encoding="utf-8")
    edge = find_edge()
    file_url = HTML_PATH.as_uri()
    cmd = [
        edge,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--window-size=1024,1024",
        f"--screenshot={RAW_PNG_PATH}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
    if res.returncode != 0 or not RAW_PNG_PATH.exists():
        print(res.stdout, res.stderr, file=sys.stderr)
        raise RuntimeError(f"Edge render failed with code {res.returncode}")

    # Ensure exact 1024x1024 and optimize PNG under 1 MiB
    im = Image.open(RAW_PNG_PATH).convert("RGB")
    if im.size != (1024, 1024):
        im = im.crop((0, 0, 1024, 1024))
    im.save(ENTRY_PNG_PATH, format="PNG", optimize=True, compress_level=9)

    size = ENTRY_PNG_PATH.stat().st_size
    if size > 1_048_576:
        # Quantize carefully only if >1 MiB
        im.quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(
            ENTRY_PNG_PATH, format="PNG", optimize=True, compress_level=9
        )

    metrics = compute_telemetry(ENTRY_PNG_PATH)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
