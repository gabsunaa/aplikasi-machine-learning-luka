"""Komponen tampilan mobile-first bertema kesehatan (pastel mint-teal & kartu putih)."""
import html

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --teal: #14A3A0;
    --teal-dark: #0D8582;
    --teal-soft: #E5F6F5;
    --teal-border: rgba(20, 163, 160, 0.18);
    --coral: #E85950;
    --coral-soft: #FFF1F0;
    --amber-bg: #FFF8E6;
    --amber-text: #946200;
    --ink: #123036;
    --muted: #5A7379;
    --card: #FFFFFF;
    --shadow: 0 8px 24px rgba(15, 76, 82, 0.06);
}

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    color: var(--ink);
}

.stApp {
    background: linear-gradient(155deg, #E3F6F4 0%, #F5FBFB 48%, #FFF3EA 100%) !important;
    background-attachment: fixed;
}

/* Rampingkan chrome Streamlit agar terasa seperti aplikasi mobile */
#MainMenu, footer, [data-testid="stDecoration"] {
    visibility: hidden;
    display: none;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    max-width: 480px !important;
    padding: 2.2rem 1rem 3.5rem 1rem !important;
}

@media (max-width: 520px) {
    .block-container {
        padding: 2.1rem 0.85rem 3rem 0.85rem !important;
    }
}

/* Top App Bar */
.app-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.25rem 0 0.85rem 0;
}
.app-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
}
.brand-icon {
    width: 40px;
    height: 40px;
    border-radius: 13px;
    background: linear-gradient(135deg, #17B2AF 0%, #0E8F8C 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6px 14px rgba(20, 163, 160, 0.28);
    flex-shrink: 0;
}
.brand-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: var(--ink);
    line-height: 1.15;
    letter-spacing: -0.02em;
}
.brand-sub {
    font-size: 0.74rem;
    font-weight: 500;
    color: var(--muted);
}
.sos-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.45rem 0.8rem;
    border-radius: 999px;
    background: var(--coral-soft);
    border: 1px solid rgba(232, 89, 80, 0.25);
    color: #C93B32 !important;
    text-decoration: none !important;
    font-size: 0.78rem;
    font-weight: 700;
    box-shadow: 0 4px 12px rgba(232, 89, 80, 0.12);
    transition: transform 0.15s ease;
}
.sos-pill:hover {
    transform: translateY(-1px);
    background: #FFE5E3;
}

/* Hero Card */
.hero-card {
    background: linear-gradient(135deg, #DEF5F3 0%, #FFFFFF 58%, #FFF4EC 100%);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 22px;
    padding: 1.15rem 1.2rem;
    box-shadow: var(--shadow);
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.9rem;
}
.hero-copy {
    flex: 1;
    min-width: 0;
}
.hero-kicker {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--teal-dark);
    background: rgba(20, 163, 160, 0.12);
    padding: 0.2rem 0.55rem;
    border-radius: 999px;
    margin-bottom: 0.45rem;
}
.hero-title {
    font-size: 1.28rem;
    font-weight: 800;
    color: var(--ink);
    line-height: 1.22;
    letter-spacing: -0.02em;
    margin: 0 0 0.35rem 0;
}
.hero-desc {
    font-size: 0.83rem;
    line-height: 1.48;
    color: var(--muted);
    margin: 0;
}
.hero-badge {
    width: 58px;
    height: 58px;
    border-radius: 18px;
    background: #FFFFFF;
    border: 1px solid var(--teal-border);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 18px rgba(20, 163, 160, 0.14);
    flex-shrink: 0;
}
.demo-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    margin-top: 0.6rem;
    padding: 0.26rem 0.65rem;
    border-radius: 999px;
    background: var(--amber-bg);
    border: 1px solid rgba(217, 155, 0, 0.25);
    color: var(--amber-text);
    font-size: 0.72rem;
    font-weight: 600;
}

/* Segmented Pill Radio */
div[data-testid="stRadio"] > label {
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    color: var(--muted) !important;
    margin-bottom: 0.35rem !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] {
    background: #FFFFFF;
    padding: 4px;
    border-radius: 999px;
    border: 1px solid var(--teal-border);
    box-shadow: 0 4px 14px rgba(15, 76, 82, 0.05);
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 4px !important;
    width: 100%;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] {
    flex: 1 !important;
    justify-content: center !important;
    align-items: center !important;
    margin: 0 !important;
    padding: 0.52rem 0.55rem !important;
    border-radius: 999px !important;
    cursor: pointer;
    transition: all 0.18s ease;
    background: transparent !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {
    display: none !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] > div:last-child {
    padding-left: 0 !important;
    width: 100%;
    text-align: center;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] p {
    font-size: 0.82rem !important;
    font-weight: 700 !important;
    color: var(--muted) !important;
    margin: 0 !important;
    text-align: center;
}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
    background: linear-gradient(135deg, #17B2AF 0%, #0E8F8C 100%) !important;
    box-shadow: 0 4px 12px rgba(20, 163, 160, 0.28) !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p,
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) span {
    color: #FFFFFF !important;
}

/* Step Tracker */
.step-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #FFFFFF;
    border: 1px solid var(--teal-border);
    border-radius: 16px;
    padding: 0.55rem 0.75rem;
    margin: 0.65rem 0 0.9rem 0;
    box-shadow: 0 4px 12px rgba(15, 76, 82, 0.04);
    gap: 0.25rem;
}
.step-item {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.74rem;
    font-weight: 600;
    color: #8BA1A6;
}
.step-item.active, .step-item.done {
    color: var(--ink);
    font-weight: 700;
}
.step-dot {
    width: 22px;
    height: 22px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.7rem;
    font-weight: 800;
    background: #EDF4F4;
    color: #7D959A;
    flex-shrink: 0;
}
.step-item.active .step-dot {
    background: var(--teal);
    color: #FFFFFF;
    box-shadow: 0 3px 8px rgba(20, 163, 160, 0.32);
}
.step-item.done .step-dot {
    background: var(--teal-soft);
    color: var(--teal-dark);
}
.step-line {
    flex: 1;
    height: 2px;
    background: #E6F0F0;
    border-radius: 99px;
    max-width: 26px;
}
.step-line.done {
    background: var(--teal);
}

/* Bordered Streamlit Containers -> White Mobile Cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border: 1px solid var(--teal-border) !important;
    border-radius: 22px !important;
    box-shadow: var(--shadow) !important;
    padding: 1.05rem 1.05rem !important;
    margin-bottom: 0.95rem !important;
}

/* Expander styling */
[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1px solid var(--teal-border) !important;
    border-radius: 18px !important;
    box-shadow: 0 4px 14px rgba(15, 76, 82, 0.04) !important;
    overflow: hidden;
    margin-bottom: 0.65rem;
}
[data-testid="stExpander"] summary {
    font-weight: 700 !important;
    font-size: 0.86rem !important;
    color: var(--ink) !important;
}

/* File Uploader & Camera */
[data-testid="stFileUploaderDropzone"] {
    background: #F6FCFB !important;
    border: 1.5px dashed rgba(20, 163, 160, 0.38) !important;
    border-radius: 16px !important;
    padding: 1rem !important;
}
[data-testid="stCameraInput"] > div {
    border-radius: 16px !important;
    overflow: hidden;
    border: 1px solid var(--teal-border);
}

/* Checkboxes -> Touch-friendly Mobile Rows */
[data-testid="stCheckbox"] {
    background: #F7FCFB;
    border: 1px solid #E2F1F0;
    border-radius: 14px;
    padding: 0.62rem 0.8rem;
    margin-bottom: 0.38rem;
    transition: background 0.15s ease, opacity 0.15s ease, border-color 0.15s ease;
}
[data-testid="stCheckbox"]:has(input:checked) {
    background: #E5F6F5;
    border-color: rgba(20, 163, 160, 0.48);
}
[data-testid="stCheckbox"]:has(input:disabled) {
    opacity: 0.45;
    background: #F4F7F7;
    border-color: #E7EDED;
}
[data-testid="stCheckbox"] label {
    min-height: 28px;
    align-items: flex-start !important;
}
[data-testid="stCheckbox"] label p {
    font-size: 0.86rem !important;
    line-height: 1.42 !important;
    color: var(--ink) !important;
    font-weight: 500;
}

/* Primary Pill Button (Lanjutkan) */
.stButton > button[kind="primary"] {
    width: 100% !important;
    min-height: 48px !important;
    border-radius: 999px !important;
    background: linear-gradient(135deg, #17B2AF 0%, #0D8B88 100%) !important;
    border: none !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 0.94rem !important;
    letter-spacing: 0.01em;
    box-shadow: 0 8px 18px rgba(20, 163, 160, 0.28) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 22px rgba(20, 163, 160, 0.36) !important;
}
.stButton > button[kind="secondary"] {
    width: 100% !important;
    min-height: 44px !important;
    border-radius: 999px !important;
    background: #FFFFFF !important;
    border: 1.5px solid var(--teal) !important;
    color: var(--teal-dark) !important;
    font-weight: 700 !important;
    font-size: 0.86rem !important;
}

/* Image Preview */
[data-testid="stImage"] img {
    border-radius: 18px !important;
    box-shadow: 0 6px 18px rgba(15, 76, 82, 0.10);
}

/* Custom Cards */
.soft-card {
    background: #FFFFFF;
    border: 1px solid var(--teal-border);
    border-radius: 22px;
    padding: 1.15rem 1.2rem;
    box-shadow: var(--shadow);
    margin-bottom: 0.9rem;
}
.card-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.3rem;
}
.card-title {
    font-size: 1.02rem;
    font-weight: 800;
    color: var(--ink);
    margin: 0;
}
.card-sub {
    font-size: 0.82rem;
    color: var(--muted);
    margin: 0 0 0.75rem 0;
    line-height: 1.45;
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.26rem 0.68rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    background: var(--teal-soft);
    color: var(--teal-dark);
}
.status-pill.warn {
    background: var(--amber-bg);
    color: var(--amber-text);
}
.status-pill.info {
    background: #EAF3FF;
    color: #1D5FA8;
}

/* Result Hero Card */
.result-card {
    background: linear-gradient(145deg, #E2F7F5 0%, #FFFFFF 55%, #FFFFFF 100%);
    border: 1.5px solid rgba(20, 163, 160, 0.28);
    border-radius: 22px;
    padding: 1.2rem;
    box-shadow: 0 10px 26px rgba(20, 163, 160, 0.12);
    margin-bottom: 0.9rem;
}
.result-card.warn {
    background: linear-gradient(145deg, #FFF6E0 0%, #FFFFFF 58%, #FFFFFF 100%);
    border-color: rgba(217, 155, 0, 0.35);
    box-shadow: 0 10px 24px rgba(217, 155, 0, 0.10);
}
.result-card.info {
    background: linear-gradient(145deg, #EBF4FF 0%, #FFFFFF 58%, #FFFFFF 100%);
    border-color: rgba(43, 125, 224, 0.28);
}
.result-name {
    font-size: 1.42rem;
    font-weight: 800;
    color: var(--ink);
    letter-spacing: -0.02em;
    margin: 0.4rem 0 0.55rem 0;
    line-height: 1.2;
}
.conf-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 0.35rem;
}
.conf-label {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--muted);
}
.conf-val {
    font-size: 1.15rem;
    font-weight: 800;
    color: var(--teal-dark);
}
.bar-track {
    width: 100%;
    height: 10px;
    border-radius: 999px;
    background: #E4F2F1;
    overflow: hidden;
    margin-bottom: 0.5rem;
}
.bar-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #19B8B4 0%, #0E8D8A 100%);
}
.second-chip {
    font-size: 0.78rem;
    color: var(--muted);
    margin: 0;
}

/* Numbered Steps Card */
.step-row {
    display: flex;
    align-items: flex-start;
    gap: 0.7rem;
    padding: 0.55rem 0;
    border-bottom: 1px solid #F0F6F6;
}
.step-row:last-child {
    border-bottom: none;
    padding-bottom: 0;
}
.step-num {
    width: 26px;
    height: 26px;
    border-radius: 999px;
    background: var(--teal-soft);
    color: var(--teal-dark);
    font-size: 0.78rem;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 0.05rem;
}
.step-text {
    font-size: 0.87rem;
    line-height: 1.5;
    color: var(--ink);
}

/* Referral (Rujuk) Card */
.rujuk-card {
    background: #FFF6F4;
    border: 1px solid rgba(232, 89, 80, 0.22);
    border-left: 4px solid var(--coral);
    border-radius: 18px;
    padding: 1rem 1.1rem;
    margin-bottom: 0.9rem;
}
.rujuk-title {
    font-size: 0.92rem;
    font-weight: 800;
    color: #B4322A;
    margin: 0 0 0.45rem 0;
}
.rujuk-list {
    margin: 0;
    padding-left: 1.1rem;
    color: #5C2B28;
    font-size: 0.85rem;
    line-height: 1.52;
}
.rujuk-list li {
    margin-bottom: 0.25rem;
}

/* Emergency Card */
.sos-card {
    background: linear-gradient(145deg, #FFEAEA 0%, #FFF7F7 100%);
    border: 1.5px solid rgba(232, 89, 80, 0.42);
    border-radius: 22px;
    padding: 1.2rem;
    box-shadow: 0 10px 26px rgba(232, 89, 80, 0.14);
    margin-bottom: 0.9rem;
}
.sos-badge {
    display: inline-block;
    padding: 0.24rem 0.65rem;
    border-radius: 999px;
    background: var(--coral);
    color: #FFFFFF;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.sos-title {
    font-size: 1.25rem;
    font-weight: 800;
    color: #9E231B;
    margin: 0.5rem 0 0.35rem 0;
    line-height: 1.25;
}
.sos-msg {
    font-size: 0.86rem;
    color: #6B2A26;
    line-height: 1.48;
    margin: 0 0 0.9rem 0;
}
.sos-actions {
    display: flex;
    gap: 0.6rem;
    margin-bottom: 0.2rem;
}
.sos-btn {
    flex: 1;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.35rem;
    padding: 0.72rem 0.8rem;
    border-radius: 999px;
    background: var(--coral);
    color: #FFFFFF !important;
    text-decoration: none !important;
    font-size: 0.88rem;
    font-weight: 800;
    box-shadow: 0 6px 14px rgba(232, 89, 80, 0.28);
}
.sos-btn.alt {
    background: #FFFFFF;
    color: #C93B32 !important;
    border: 1.5px solid rgba(232, 89, 80, 0.45);
    box-shadow: none;
}

/* Ruam Rank Mini Card */
.rank-card {
    background: #FFFFFF;
    border: 1px solid var(--teal-border);
    border-radius: 16px;
    padding: 0.8rem 0.95rem;
    margin-bottom: 0.55rem;
    box-shadow: 0 4px 12px rgba(15, 76, 82, 0.04);
}
.rank-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.42rem;
}
.rank-left {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    min-width: 0;
}
.rank-name {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--ink);
}
.rank-pct {
    font-size: 0.84rem;
    font-weight: 800;
    color: var(--teal-dark);
    flex-shrink: 0;
}

/* Disclaimer Footer */
.disclaimer-box {
    background: rgba(255, 255, 255, 0.75);
    border: 1px solid rgba(18, 48, 54, 0.08);
    border-radius: 14px;
    padding: 0.75rem 0.9rem;
    font-size: 0.76rem;
    line-height: 1.48;
    color: var(--muted);
    margin-top: 0.4rem;
}

/* Divider tweak */
hr {
    margin: 0.65rem 0 !important;
    border-color: #E7F2F1 !important;
}
</style>
"""

HEART_SVG = """
<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M12 21s-7.2-4.6-9.4-9C.8 8.3 2.7 4.5 6.4 4.5c2.1 0 3.7 1.1 4.6 2.5.9-1.4 2.5-2.5 4.6-2.5 3.7 0 5.6 3.8 3.8 7.5-2.2 4.4-9.4 9-9.4 9z" fill="white" fill-opacity="0.22" stroke="white" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M6.5 12h2.7l1.4-2.8 2.1 5.2 1.5-2.4h3.3" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

SHIELD_SVG = """
<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M12 2.5L4.5 5.6v5.8c0 4.9 3.2 9.2 7.5 10.6 4.3-1.4 7.5-5.7 7.5-10.6V5.6L12 2.5z" fill="#E4F6F5" stroke="#14A3A0" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M12 8v7M8.5 11.5h7" stroke="#14A3A0" stroke-width="2.2" stroke-linecap="round"/>
</svg>
"""


def inject_styles():
    st.markdown(CSS, unsafe_allow_html=True)


def top_bar():
    st.markdown(
        f"""
        <div class="app-topbar">
            <div class="app-brand">
                <div class="brand-icon">{HEART_SVG}</div>
                <div>
                    <div class="brand-title">Kenali Luka</div>
                    <div class="brand-sub">Pertolongan Pertama &amp; Skrining Awal</div>
                </div>
            </div>
            <a class="sos-pill" href="tel:119">Darurat 119</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero_card(kicker: str, title: str, desc: str, tervalidasi: bool):
    demo_html = (
        ""
        if tervalidasi
        else '<div class="demo-pill">Versi demo &bull; Panduan belum divalidasi dokter</div>'
    )
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-copy">
                <div class="hero-kicker">{html.escape(kicker)}</div>
                <div class="hero-title">{html.escape(title)}</div>
                <p class="hero-desc">{html.escape(desc)}</p>
                {demo_html}
            </div>
            <div class="hero-badge">{SHIELD_SVG}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def step_tracker(active_step: int):
    labels = [(1, "Foto"), (2, "Tanda Bahaya"), (3, "Hasil")]
    parts = []
    for idx, (num, text) in enumerate(labels):
        cls = "done" if num < active_step else ("active" if num == active_step else "")
        dot = "&#10003;" if num < active_step else str(num)
        parts.append(
            f'<div class="step-item {cls}"><span class="step-dot">{dot}</span><span>{text}</span></div>'
        )
        if idx < len(labels) - 1:
            line_cls = "done" if num < active_step else ""
            parts.append(f'<div class="step-line {line_cls}"></div>')
    st.markdown(f'<div class="step-bar">{"".join(parts)}</div>', unsafe_allow_html=True)


def section_header(title: str, subtitle: str = ""):
    sub_html = f'<p class="card-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f'<div class="card-title-row"><div class="card-title">{html.escape(title)}</div></div>{sub_html}',
        unsafe_allow_html=True,
    )


def photo_badge():
    st.markdown(
        '<div style="text-align:center; margin-top:-0.25rem; margin-bottom:0.65rem;">'
        '<span class="status-pill">&#10003; Foto diterima &bull; Siap diperiksa</span>'
        "</div>",
        unsafe_allow_html=True,
    )


def result_luka_card(nama: str, conf: float, second_text: str = ""):
    pct = max(0, min(100, round(conf * 100)))
    second_html = f'<p class="second-chip">{html.escape(second_text)}</p>' if second_text else ""
    st.markdown(
        f"""
        <div class="result-card">
            <span class="status-pill">Hasil Perkiraan Luka</span>
            <div class="result-name">{html.escape(nama)}</div>
            <div class="conf-row">
                <span class="conf-label">Tingkat keyakinan model</span>
                <span class="conf-val">{pct}%</span>
            </div>
            <div class="bar-track"><div class="bar-fill" style="width:{pct}%;"></div></div>
            {second_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def result_status_card(badge: str, title: str, body: str, variant: str = "warn"):
    pill_cls = "warn" if variant == "warn" else ("info" if variant == "info" else "")
    st.markdown(
        f"""
        <div class="result-card {variant}">
            <span class="status-pill {pill_cls}">{html.escape(badge)}</span>
            <div class="result-name">{html.escape(title)}</div>
            <p class="card-sub" style="margin-bottom:0;">{html.escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def ruam_rank_cards(items: list):
    cards = []
    for k, (nama_kelas, p) in enumerate(items, 1):
        pct = max(0, min(100, round(p * 100)))
        cards.append(
            f"""
            <div class="rank-card">
                <div class="rank-top">
                    <div class="rank-left">
                        <span class="step-num">{k}</span>
                        <span class="rank-name">{html.escape(nama_kelas)}</span>
                    </div>
                    <span class="rank-pct">{pct}%</span>
                </div>
                <div class="bar-track" style="margin-bottom:0; height:8px;">
                    <div class="bar-fill" style="width:{pct}%;"></div>
                </div>
            </div>
            """
        )
    st.markdown("".join(cards), unsafe_allow_html=True)


def guidance_card(ringkas: str, judul_langkah: str, langkah: list):
    rows = "".join(
        f'<div class="step-row"><span class="step-num">{i}</span><div class="step-text">{html.escape(s)}</div></div>'
        for i, s in enumerate(langkah, 1)
    )
    ringkas_html = f'<p class="card-sub">{html.escape(ringkas)}</p>' if ringkas else ""
    st.markdown(
        f"""
        <div class="soft-card">
            <div class="card-title" style="margin-bottom:0.35rem;">{html.escape(judul_langkah)}</div>
            {ringkas_html}
            {rows}
        </div>
        """,
        unsafe_allow_html=True,
    )


def referral_card(items: list):
    li = "".join(f"<li>{html.escape(r)}</li>" for r in items)
    st.markdown(
        f"""
        <div class="rujuk-card">
            <div class="rujuk-title">Periksa ke tenaga kesehatan bila:</div>
            <ul class="rujuk-list">{li}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def emergency_card(judul: str, pesan: str, langkah_sementara: list):
    st.markdown(
        f"""
        <div class="sos-card">
            <span class="sos-badge">Tanda Bahaya Terdeteksi</span>
            <div class="sos-title">{html.escape(judul)}</div>
            <p class="sos-msg">{html.escape(pesan)}</p>
            <div class="sos-actions">
                <a class="sos-btn" href="tel:119">Hubungi 119</a>
                <a class="sos-btn alt" href="tel:112">Hubungi 112</a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    guidance_card("", "Langkah sementara sambil menunggu bantuan", langkah_sementara)


def disclaimer_box(text: str):
    st.markdown(f'<div class="disclaimer-box">{html.escape(text)}</div>', unsafe_allow_html=True)
