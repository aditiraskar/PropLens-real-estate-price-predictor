"""Presentation-only theme shared by every Streamlit page."""
from html import escape
from pathlib import Path
import plotly.io as pio
import streamlit as st

COLORS = {
    "primary": "#187864", "accent": "#D87965", "ink": "#263B36",
    "muted": "#71817C", "line": "#DEE7E2", "surface": "#FFFFFF",
    "canvas": "#F2F5F3", "mint": "#B9DCCD", "gold": "#C3A35E",
}
PALETTE = [COLORS["primary"], COLORS["accent"], COLORS["gold"], COLORS["mint"], "#739AA5", "#8A839D"]


def apply_theme():
    css = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    pio.templates["proplens"] = dict(layout=dict(
        font=dict(family="Arial, sans-serif", color=COLORS["ink"], size=13),
        paper_bgcolor=COLORS["surface"], plot_bgcolor=COLORS["surface"],
        colorway=PALETTE, hoverlabel=dict(bgcolor=COLORS["ink"], font_color=COLORS["surface"]),
        xaxis=dict(gridcolor=COLORS["line"], zerolinecolor=COLORS["line"], title_font_size=12),
        yaxis=dict(gridcolor=COLORS["line"], zerolinecolor=COLORS["line"], title_font_size=12),
        margin=dict(l=20, r=24, t=60, b=30),
        title=dict(font=dict(size=17, color=COLORS["ink"])),
    ))
    pio.templates.default = "proplens"


def sidebar_brand():
    st.sidebar.markdown('''<div class="brand"><div class="brand-mark">P<span>↗</span></div>
    <div><div class="brand-name">PropLens<span>.</span></div><div class="brand-sub">REAL ESTATE INTELLIGENCE</div></div></div>
    <div class="nav-caption">WORKSPACE</div>''', unsafe_allow_html=True)


def page_header(title, subtitle, section):
    st.markdown(f'''<div class="page-header"><div class="page-kicker">PROPLENS / {escape(section)}</div>
    <h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>''', unsafe_allow_html=True)


def section_heading(title, eyebrow=None):
    label = f'<div class="section-eyebrow">{escape(eyebrow)}</div>' if eyebrow else ""
    st.markdown(f'<div class="section-heading">{label}<h3>{escape(title)}</h3></div>', unsafe_allow_html=True)


def valuation(value, low, high, pps):
    st.markdown(f'''<div class="valuation"><div class="valuation-label"><span class="status-dot"></span> ESTIMATED MARKET VALUE</div>
    <div class="valuation-price">{escape(value)}</div>
    <div class="valuation-range">Likely range <strong>{escape(low)} – {escape(high)}</strong></div>
    <div class="valuation-footer">PRICE PER SQUARE FOOT <strong>≈ ₹{pps:,}</strong></div></div>''', unsafe_allow_html=True)


def chart(fig, target=None, height=400):
    fig.update_layout(height=height, bargap=0.32, legend_title_text="")
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="left", x=0), margin=dict(l=20, r=24, t=60, b=90))
    fig.update_xaxes(automargin=True, title_standoff=12)
    fig.update_yaxes(automargin=True, title_standoff=12)
    fig.update_traces(marker_line_width=0, selector=dict(type="bar"))
    (target or st).plotly_chart(fig, use_container_width=True, theme=None)
