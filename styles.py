"""Theme tokens, responsive Light/Dark CSS, and inline SVG visuals for KrishiAI."""


def get_theme_colors(dark: bool) -> dict:
    """Return consistent Light or Dark theme color tokens."""
    if dark:
        return {
            "bg": "#101A16",
            "bg_soft": "#15221C",
            "card": "#1B2922",
            "card_elevated": "#21322A",
            "text": "#F3F7F4",
            "muted": "#A7B5AC",
            "heading": "#E8F5EC",
            "border": "#2E4237",
            "primary": "#166534",
            "primary_hover": "#15803D",
            "secondary": "#22C55E",
            "accent": "#A3E635",
            "pill_bg": "#1E3A2A",
            "pill_text": "#86EFAC",
            "shadow": "0 12px 32px rgba(0, 0, 0, 0.35)",
            "hero_overlay": "linear-gradient(120deg, rgba(16, 26, 22, 0.94) 0%, rgba(22, 101, 52, 0.86) 60%, rgba(21, 128, 61, 0.72) 100%)",
            "input_bg": "#15221C",
        }
    return {
        "bg": "#F8FAF7",
        "bg_soft": "#EFF5EE",
        "card": "#FFFFFF",
        "card_elevated": "#FFFFFF",
        "text": "#1F2937",
        "muted": "#6B7280",
        "heading": "#14532D",
        "border": "#E2EBE3",
        "primary": "#166534",
        "primary_hover": "#14532D",
        "secondary": "#22C55E",
        "accent": "#A3E635",
        "pill_bg": "#DCFCE7",
        "pill_text": "#166534",
        "shadow": "0 10px 30px rgba(22, 101, 52, 0.06)",
        "hero_overlay": "linear-gradient(120deg, rgba(20, 83, 45, 0.95) 0%, rgba(22, 101, 52, 0.86) 58%, rgba(34, 197, 94, 0.72) 100%)",
        "input_bg": "#F8FAF7",
    }


def build_css(dark: bool) -> str:
    """Return complete CSS for Light/Dark mode and responsive layout."""
    c = get_theme_colors(dark)
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Kannada:wght@400;500;600;700;800&display=swap');

:root {{
    --primary: {c['primary']};
    --secondary: {c['secondary']};
    --accent: {c['accent']};
    --bg: {c['bg']};
    --card: {c['card']};
    --text: {c['text']};
    --muted: {c['muted']};
    --border: {c['border']};
}}

html, body, [class*="css"], .stApp {{
    font-family: 'Inter', 'Noto Sans Kannada', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: {c['text']};
}}

.stApp {{
    background: {c['bg']} !important;
    overflow-x: hidden;
}}

/* Completely remove default Streamlit top header so it never occludes our custom navbar */
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer,
[data-testid="stSidebar"],
[data-testid="collapsedControl"] {{
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
    pointer-events: none !important;
}}

/* Hide anchor link icons next to headings */
.stApp h1 a, .stApp h2 a, .stApp h3 a, .stApp h4 a,
[data-testid="stHeaderActionElements"] {{
    display: none !important;
}}

.block-container {{
    max-width: 1200px !important;
    padding-top: 1.15rem !important;
    padding-bottom: 3rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
}}

/* Typography contrast enforcement */
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
    color: {c['heading']} !important;
    letter-spacing: -0.015em;
}}
.stApp p, .stApp li, .stApp span, .stApp label {{
    color: {c['text']};
}}
.stApp [data-testid="stCaptionContainer"] p, .muted {{
    color: {c['muted']} !important;
}}

/* Brand & Top Navigation */
.brand-wrap {{
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.15rem 0;
}}
.brand-mark {{
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: grid;
    place-items: center;
    background: linear-gradient(135deg, #166534, #22C55E);
    color: #FFFFFF !important;
    box-shadow: 0 8px 20px rgba(22, 101, 52, 0.25);
    flex-shrink: 0;
}}
.brand-title {{
    font-size: 1.3rem;
    font-weight: 800;
    color: {c['heading']} !important;
    line-height: 1.15;
}}
.brand-sub {{
    font-size: 0.76rem;
    font-weight: 500;
    color: {c['muted']} !important;
    line-height: 1.25;
}}
.nav-divider {{
    height: 1px;
    background: {c['border']};
    margin: 0.65rem 0 1.4rem 0;
}}

/* Buttons */
div.stButton > button, div.stDownloadButton > button {{
    border-radius: 12px !important;
    min-height: 44px !important;
    border: 1px solid {c['border']} !important;
    background: {c['card']} !important;
    color: {c['text']} !important;
    font-weight: 600 !important;
    font-size: 0.93rem !important;
    white-space: nowrap !important;
    transition: all 0.18s ease !important;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03) !important;
}}
div.stButton > button:hover, div.stDownloadButton > button:hover {{
    border-color: {c['secondary']} !important;
    color: {c['secondary']} !important;
    transform: translateY(-1px);
}}
div.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #166534, #15803D) !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 8px 20px rgba(22, 101, 52, 0.24) !important;
}}
div.stButton > button[kind="primary"]:hover {{
    background: linear-gradient(135deg, #14532D, #166534) !important;
    color: #FFFFFF !important;
    box-shadow: 0 10px 24px rgba(22, 101, 52, 0.32) !important;
}}
div.stButton > button[kind="primary"] *,
div.stButton > button[kind="primary"] p,
div.stButton > button[kind="primary"] span {{
    color: #FFFFFF !important;
}}
div.stButton > button:disabled {{
    opacity: 0.55 !important;
    cursor: not-allowed !important;
    transform: none !important;
}}

/* Selectbox styling for Light & Dark modes */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {{
    background-color: {c['card']} !important;
    border: 1px solid {c['border']} !important;
    border-radius: 12px !important;
    min-height: 44px !important;
    color: {c['text']} !important;
}}
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSelectbox"] [data-baseweb="select"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] svg {{
    background-color: transparent !important;
    color: {c['text']} !important;
    fill: {c['text']} !important;
}}
ul[data-baseweb="menu"],
div[data-baseweb="popover"] > div {{
    background-color: {c['card']} !important;
    border: 1px solid {c['border']} !important;
}}
ul[data-baseweb="menu"] li {{
    color: {c['text']} !important;
    background-color: {c['card']} !important;
}}

/* Hero Section — high specificity so H1 is always white */
.stApp .hero-box {{
    position: relative;
    border-radius: 26px;
    padding: 3.4rem 3.2rem;
    background: {c['hero_overlay']},
                url('https://images.unsplash.com/photo-1591857177580-dc82b9ac4e1e?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
    color: #FFFFFF !important;
    box-shadow: 0 22px 48px rgba(22, 101, 52, 0.18);
    overflow: hidden;
    margin-bottom: 1.25rem;
}}
.stApp .hero-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #ECFDF5 !important;
    padding: 0.4rem 0.9rem;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 600;
    margin-bottom: 1rem;
}}
.stApp .hero-box .hero-title {{
    color: #FFFFFF !important;
    font-size: 2.95rem !important;
    font-weight: 800 !important;
    line-height: 1.12 !important;
    max-width: 720px;
    margin: 0 0 1rem 0 !important;
}}
.stApp .hero-box p {{
    color: rgba(255, 255, 255, 0.94) !important;
    font-size: 1.1rem;
    line-height: 1.65;
    max-width: 620px;
    margin: 0;
}}

/* Trust Stats Strip */
.stat-strip {{
    background: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 18px;
    padding: 0.95rem 1.2rem;
    display: flex;
    align-items: center;
    gap: 0.7rem;
    box-shadow: {c['shadow']};
    min-height: 72px;
}}
.stat-icon {{
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: {c['pill_bg']};
    color: {c['pill_text']} !important;
    display: grid;
    place-items: center;
    font-size: 1.1rem;
    flex-shrink: 0;
}}
.stat-text {{
    font-weight: 600;
    font-size: 0.92rem;
    color: {c['text']} !important;
    line-height: 1.3;
}}

/* Cards & Sections */
.k-card {{
    background: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 20px;
    padding: 1.4rem;
    box-shadow: {c['shadow']};
    transition: transform 0.2s ease, border-color 0.2s ease;
}}
.k-card:hover {{
    border-color: {c['secondary']};
}}
.k-card h3, .k-card h4 {{
    margin-top: 0 !important;
    margin-bottom: 0.5rem !important;
    font-size: 1.08rem !important;
    color: {c['heading']} !important;
}}
.k-card p {{
    margin: 0;
    color: {c['text']} !important;
    line-height: 1.6;
    font-size: 0.96rem;
}}

.section-header {{
    margin: 1.8rem 0 0.9rem 0;
}}
.section-title {{
    font-size: 1.85rem !important;
    font-weight: 800 !important;
    color: {c['heading']} !important;
    margin: 0 0 0.3rem 0 !important;
}}
.section-sub {{
    color: {c['muted']} !important;
    font-size: 1.02rem;
    margin: 0;
}}

/* Step cards — uniform height */
.step-card {{
    background: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 18px;
    padding: 1.25rem 1.1rem;
    box-shadow: {c['shadow']};
    min-height: 225px;
    height: 100%;
    display: flex;
    flex-direction: column;
}}
.step-num {{
    width: 36px;
    height: 36px;
    border-radius: 12px;
    background: linear-gradient(135deg, #166534, #22C55E);
    color: #FFFFFF !important;
    display: grid;
    place-items: center;
    font-weight: 800;
    font-size: 0.95rem;
    margin-bottom: 0.75rem;
}}
.step-title {{
    font-weight: 700;
    font-size: 0.98rem;
    color: {c['heading']} !important;
    margin-bottom: 0.35rem;
}}
.step-desc {{
    font-size: 0.88rem;
    line-height: 1.5;
    color: {c['muted']} !important;
}}

/* Crop pills */
.crop-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 0.75rem;
}}
.crop-pill {{
    background: {c['pill_bg']};
    color: {c['pill_text']} !important;
    border: 1px solid {c['border']};
    padding: 0.38rem 0.85rem;
    border-radius: 999px;
    font-size: 0.86rem;
    font-weight: 600;
}}

/* Uploader & Detection Panel */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {c['card']} !important;
    border: 2px dashed {c['secondary']} !important;
    border-radius: 22px !important;
    padding: 1.15rem !important;
    box-shadow: {c['shadow']} !important;
}}
.upload-empty {{
    text-align: center;
    padding: 1.25rem 1rem 0.75rem 1rem;
}}
.upload-empty h4 {{
    margin: 0.65rem 0 0.25rem 0 !important;
    color: {c['heading']} !important;
}}
.upload-empty p {{
    color: {c['muted']} !important;
    font-size: 0.92rem;
    margin: 0;
}}

[data-testid="stFileUploader"] section {{
    background: {c['input_bg']} !important;
    border: 1.5px dashed {c['border']} !important;
    border-radius: 16px !important;
    padding: 1rem !important;
}}
[data-testid="stFileUploader"] section span,
[data-testid="stFileUploader"] section small,
[data-testid="stFileUploader"] label,
[data-testid="stFileUploaderFileName"] {{
    color: {c['text']} !important;
}}
[data-testid="stFileUploader"] section button {{
    background: {c['card']} !important;
    color: {c['text']} !important;
    border: 1px solid {c['border']} !important;
    border-radius: 10px !important;
}}

/* Tip cards */
.tip-item {{
    background: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 16px;
    padding: 0.9rem 1.05rem;
    display: flex;
    align-items: center;
    gap: 0.85rem;
    margin-bottom: 0.65rem;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02);
}}
.tip-badge {{
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: {c['pill_bg']};
    color: {c['pill_text']} !important;
    display: grid;
    place-items: center;
    font-weight: 700;
    flex-shrink: 0;
}}
.tip-text {{
    font-size: 0.94rem;
    font-weight: 500;
    color: {c['text']} !important;
    line-height: 1.45;
}}

/* Result Status Pills & Confidence Bar */
.status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    border-radius: 999px;
    padding: 0.45rem 0.95rem;
    font-weight: 700;
    font-size: 0.88rem;
}}
.status-healthy {{
    background: #DCFCE7;
    color: #166534 !important;
    border: 1px solid #86EFAC;
}}
.status-disease {{
    background: #FFEDD5;
    color: #9A3412 !important;
    border: 1px solid #FDBA74;
}}
.status-uncertain {{
    background: #FEF3C7;
    color: #92400E !important;
    border: 1px solid #FCD34D;
}}

.conf-track {{
    width: 100%;
    height: 12px;
    background: {c['bg_soft']};
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid {c['border']};
    margin: 0.45rem 0 0.75rem 0;
}}
.conf-fill {{
    height: 100%;
    border-radius: 999px;
    transition: width 0.4s ease;
}}

/* Metric cards — uniform height and no % wrapping */
.metric-card {{
    background: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 18px;
    padding: 1.2rem;
    box-shadow: {c['shadow']};
    min-height: 112px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.metric-value {{
    color: {c['secondary']} !important;
    font-size: 1.75rem;
    font-weight: 800;
    line-height: 1.2;
    white-space: nowrap;
}}
.metric-label {{
    color: {c['muted']} !important;
    font-size: 0.86rem;
    font-weight: 600;
    margin-top: 0.35rem;
}}

/* Streamlit Metrics & Inputs & Alerts in Dark/Light */
[data-testid="stMetric"] {{
    background: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 16px;
    padding: 0.9rem 1.1rem;
}}
[data-testid="stMetricLabel"] p {{
    color: {c['muted']} !important;
}}
[data-testid="stMetricValue"] {{
    color: {c['heading']} !important;
}}
[data-testid="stTextInput"] input {{
    background: {c['input_bg']} !important;
    color: {c['text']} !important;
    border: 1px solid {c['border']} !important;
    border-radius: 12px !important;
}}
[data-testid="stAlert"] {{
    border-radius: 14px !important;
}}

/* Images */
[data-testid="stImage"] img {{
    border-radius: 16px;
}}

/* Footer */
.k-footer {{
    text-align: center;
    color: {c['muted']} !important;
    margin-top: 2.5rem;
    padding: 1.4rem 0.5rem 0.5rem 0.5rem;
    border-top: 1px solid {c['border']};
    font-size: 0.92rem;
}}

/* Print styling */
@media print {{
    header, .nav-divider, div.stButton, div.stDownloadButton, [data-testid="stFileUploader"] {{
        display: none !important;
    }}
    .stApp {{
        background: #FFFFFF !important;
        color: #1F2937 !important;
    }}
}}

/* Mobile & Tablet Responsiveness */
@media (max-width: 768px) {{
    .block-container {{
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
        padding-top: 0.75rem !important;
    }}
    .stApp .hero-box {{
        padding: 2rem 1.35rem;
        border-radius: 20px;
    }}
    .stApp .hero-box .hero-title {{
        font-size: 1.95rem !important;
    }}
    .stApp .hero-box p {{
        font-size: 0.98rem;
    }}
    .section-title {{
        font-size: 1.45rem !important;
    }}
    .step-card {{
        min-height: auto;
    }}
    div.stButton > button, div.stDownloadButton > button {{
        min-height: 48px !important;
        font-size: 0.95rem !important;
    }}
}}
</style>
"""


LEAF_LOGO_SVG = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'

UPLOAD_LEAF_SVG = '<svg width="68" height="68" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="4" y="4" width="56" height="56" rx="18" fill="#DCFCE7"/><path d="M29 44C20.5 44 17 37.5 17 31C17 21 28 17 43 16C42 31 38 44 29 44Z" fill="#22C55E" fill-opacity="0.22" stroke="#166534" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M16 46C22 40 28 34 36 26" stroke="#166534" stroke-width="2.4" stroke-linecap="round"/><circle cx="46" cy="46" r="10" fill="#166534"/><path d="M46 50V42M46 42L43 45M46 42L49 45" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
