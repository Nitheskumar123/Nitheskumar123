"""Tiny shared helpers for every SVG in this profile. Change colours here."""
from html import escape

BG, PANEL, LINE = "#07090f", "#0e1320", "#222c42"
TEXT, MUTED = "#eef3ff", "#8c9ab8"
CYAN, PINK, AMBER, GREEN, VIOLET, RED = "#22e4ff", "#ff3d8b", "#ffc233", "#36f09a", "#9b7bff", "#ff4655"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Segoe UI',Helvetica,Arial,sans-serif"


def text(x, y, s, size=14, fill=TEXT, font=MONO, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def rect(x, y, w, h, fill=PANEL, rx=10, stroke="none", extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>'


def car(colour, scale=1.0):
    """Original top-view open-wheel car, nose pointing right, centred on (0,0)."""
    return (f'<g transform="scale({scale})">'
            '<g fill="#151a26" stroke="#59647d">'
            '<rect x="-23" y="-17" width="14" height="8" rx="2"/><rect x="-23" y="9" width="14" height="8" rx="2"/>'
            '<rect x="12" y="-15" width="11" height="6" rx="2"/><rect x="12" y="9" width="11" height="6" rx="2"/></g>'
            f'<path fill="{colour}" d="M-26-9h5v6h9l6-5h11l5 6 18 1v-9h5v22h-5v-9l-18 1-5 6H-6l-6-5h-9v6h-5z"/>'
            '<ellipse cx="1" cy="0" rx="6" ry="3.5" fill="#07090f"/></g>')


def doc(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'{rect(0, 0, w, h, BG, 16)}{body}</svg>')
