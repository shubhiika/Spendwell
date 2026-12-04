"""SpendWell look & feel: three colours only (WINE, ROSE gold, BLUSH). Everything else is a tint of them.
Fonts: Cormorant Garamond (display) + Jost (text), loaded from Google Fonts.
To re-skin the app, change the five colour values and the two font names below."""

WINE_DEEP = "#2A0A12"   # page background
WINE = "#4A1220"        # panels / cards
WINE_SOFT = "#611B2D"   # raised surfaces
ROSE = "#E3A68F"        # accent (rose gold)
BLUSH = "#F6DCD3"       # text and light tiles
DISPLAY_FONT = "Cormorant Garamond"
TEXT_FONT = "Jost"


def mix(a: str, b: str, t: float) -> str:
    """Blend colour a toward b by t (0..1)."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


MUTED = mix(BLUSH, WINE, .38)
COLORWAY = [ROSE, BLUSH, mix(ROSE, WINE, .4), mix(BLUSH, WINE, .4), mix(ROSE, BLUSH, .5),
            mix(ROSE, WINE_SOFT, .65), mix(BLUSH, WINE_SOFT, .55), mix(BLUSH, WINE, .6)]


def style_fig(fig, height=340):
    fig.update_layout(colorway=COLORWAY, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height,
                      font=dict(family=f"{DISPLAY_FONT}, serif", color=BLUSH, size=15),
                      margin=dict(l=16, r=16, t=56, b=16), title_font=dict(family=f"{DISPLAY_FONT}, serif", size=22, color=BLUSH),
                      legend=dict(orientation="h", y=-0.2, title_text="", font=dict(color=BLUSH)),
                      hoverlabel=dict(bgcolor=WINE_DEEP, font=dict(color=BLUSH)))
    fig.update_xaxes(showgrid=False, linecolor=mix(BLUSH, WINE, .8), tickfont=dict(color=BLUSH), title=None)
    fig.update_yaxes(gridcolor=mix(BLUSH, WINE, .9), zeroline=False, tickfont=dict(color=BLUSH), title=None)
    for tr in fig.data:
        if getattr(tr, "type", "") == "pie":
            tr.update(marker=dict(line=dict(color=WINE, width=2)), textfont=dict(color=WINE_DEEP, size=14),
                      textposition="inside", insidetextorientation="horizontal")
    return fig


_STATIC = """
html, body, .stApp, .stMarkdown, p, label, input, textarea, button, li, [data-baseweb="select"] {font-family: var(--text), sans-serif;}
.stApp {
  color: var(--blush);
  background:
    radial-gradient(900px 520px at 88% -8%, rgba(227,166,143,.20), transparent 62%),
    radial-gradient(800px 600px at -8% 38%, rgba(97,27,45,.55), transparent 60%),
    var(--wine-deep);
}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {display:none !important;}
header[data-testid="stHeader"] {background: transparent; height: 0;}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:none !important;}
.block-container {padding-top: 1.6rem; padding-bottom: 4rem; max-width: 1180px;}
h1, h2, h3, h4 {font-family: var(--display), serif; color: var(--blush); font-weight: 400; letter-spacing: -.01em;}
a {color: var(--rose);}
hr {border-color: var(--line);}

/* brand + navigation: a light, rounded, floating bar (logo left, links right, log out in the corner) */
.st-key-topbar {position: sticky; top: .5rem; z-index: 999; padding: .45rem 1.3rem; margin: 0 0 1.6rem;
  background: var(--blush); border-radius: 999px; box-shadow: 0 10px 34px rgba(0,0,0,.38), 0 0 0 1px rgba(227,166,143,.35);}
.st-key-topbar [data-testid="stHorizontalBlock"] {gap: .25rem; flex-wrap: nowrap; align-items: center;}
.st-key-topbar [data-testid="stColumn"] {min-width: 0;}
.sw-logo {font-family: var(--display), serif; font-size: 1.1rem; font-weight: 600; letter-spacing: .28em; text-transform: uppercase; color: var(--wine-deep); display:flex; align-items:center; gap:.65rem; white-space:nowrap;}
.sw-logo i {width:1.5px; height:1.35rem; background:var(--wine-deep); display:inline-block; margin-right:.2rem;}
.sw-logo.light {color: var(--blush);}
.sw-logo.light i {background: var(--rose);}

/* page links: plain text buttons, active one gets a wine underline */
.st-key-topbar .stButton > button {border: none; background: transparent; color: var(--wine-deep); padding: .4rem .7rem;
  font-size: .98rem; font-weight: 500; letter-spacing: .01em; text-transform: none; border-radius: 10px; width: 100%; white-space: nowrap; min-height: 0;}
.st-key-topbar .stButton > button:hover {background: rgba(74,18,32,.09); color: var(--wine-deep);}
.st-key-topbar .stButton > button p {font-size: .98rem; font-weight: 500; letter-spacing: .01em; text-transform: none; margin: 0; overflow: visible; text-overflow: clip;}
.st-key-topbar .stButton > button[kind="primary"], .st-key-topbar button[data-testid="stBaseButton-primary"] {background: transparent; color: var(--wine-soft);
  font-weight: 500; box-shadow: inset 0 -2px 0 var(--navline); border-radius: 0;}
.st-key-topbar .stButton > button[kind="primary"]:hover {background: rgba(74,18,32,.07); color: var(--wine-deep);}

/* "More" and "Menu" dropdowns are native select boxes styled like plain links */
.st-key-more_wrap [data-baseweb="select"] > div, .st-key-more_active [data-baseweb="select"] > div, .st-key-menu_wrap [data-baseweb="select"] > div {
  background: transparent !important; border: none !important; min-height: 36px; box-shadow: none !important;}
.st-key-more_wrap [data-baseweb="select"] > div:hover, .st-key-more_active [data-baseweb="select"] > div:hover, .st-key-menu_wrap [data-baseweb="select"] > div:hover {background: rgba(74,18,32,.09) !important;}
.st-key-more_active [data-baseweb="select"] > div {box-shadow: inset 0 -2px 0 var(--navline) !important; border-radius: 0 !important;}
.st-key-more_wrap input, .st-key-more_active input, .st-key-menu_wrap input {caret-color: transparent;}
.st-key-more_wrap [data-baseweb="select"] div, .st-key-more_active [data-baseweb="select"] div, .st-key-menu_wrap [data-baseweb="select"] div {font-size: .98rem; font-weight: 500;}
.st-key-more_active [data-baseweb="select"] div {font-weight: 500; color: var(--wine-soft) !important;}

/* month picker inside the bar */
.st-key-month_wrap [data-baseweb="select"] > div {background: linear-gradient(135deg, var(--wine-soft), var(--wine)) !important; border: none !important; border-radius: 999px !important; min-height: 44px; padding-left: .5rem;}
.st-key-month_wrap [data-baseweb="select"] div, .st-key-month_wrap [data-baseweb="select"] span, .st-key-month_wrap [data-baseweb="select"] svg, .st-key-month_wrap [data-baseweb="select"] input {
  color: var(--blush) !important; fill: var(--blush) !important; -webkit-text-fill-color: var(--blush) !important; font-size: .98rem;}
.st-key-topbar [data-baseweb="select"] div, .st-key-topbar [data-baseweb="select"] span, .st-key-topbar [data-baseweb="select"] svg, .st-key-topbar [data-baseweb="select"] input {color: var(--wine-deep); fill: var(--wine-deep); -webkit-text-fill-color: var(--wine-deep);}

/* Log out: always a clear, filled button in the top-right corner */
.st-key-logout .stButton > button {background: var(--wine-deep); color: var(--blush); border: none; border-radius: 999px; box-shadow: none;
  font-weight: 500; padding: .55rem 1.3rem; min-height: 44px; width: auto; float: right; white-space: nowrap;}
.st-key-logout .stButton > button p {color: var(--blush); font-weight: 500; font-size: .98rem; text-transform: none; letter-spacing: .01em; overflow: visible; text-overflow: clip;}
.st-key-logout .stButton > button:hover {background: var(--wine); color: var(--blush);}
.st-key-logout .stButton > button svg, .st-key-logout .stButton > button span {color: var(--blush);}

/* wide screens show page links + "More"; narrow screens collapse everything into one "Menu" */
.st-key-menu_wrap {display: none;}
@media (max-width: 1060px) {
  .st-key-nav_links {display: none !important;}
  .st-key-menu_wrap {display: block;}
}

/* editorial headings */
.sw-eyebrow {display:flex; align-items:center; gap:.8rem; font-size:.68rem; letter-spacing:.24em; text-transform:uppercase; color: var(--muted); margin: 2.2rem 0 1rem;}
.sw-eyebrow::after {content:""; flex:0 0 70px; height:1px; background: var(--rose); opacity:.6;}
.sw-eyebrow b {font-weight:400; color: var(--rose);}
.sw-eyebrow.sec {font-family: var(--display), serif; font-weight: 600; font-size: .82rem; letter-spacing: .3em; color: var(--blush);}
.sw-eyebrow.pg {font-weight: 600; font-size: .8rem; letter-spacing: .32em; color: var(--blush); margin: 1rem 0 .5rem;}
.sw-eyebrow.pg::after {display: none;}
.sw-title {font-family: var(--text), sans-serif; font-weight: 700; font-size: clamp(2.4rem, 5vw, 3.6rem); line-height: 1.05; margin: .2rem 0 .5rem; color: var(--blush); text-transform: uppercase; letter-spacing: .005em;}
.sw-title em {font-family: var(--display), serif; font-style: italic; text-transform: none; font-weight: 300; color: var(--rose); letter-spacing: 0;}
.sw-h em, .sw-display em {font-style: italic; text-transform: none; color: var(--rose); font-weight: 300;}
.sw-h {font-family: var(--display), serif; font-weight: 300; font-size: clamp(1.7rem, 3.2vw, 2.3rem); line-height: 1.1; color: var(--blush); margin: 0 0 .7rem;}
.sw-sub {color: var(--muted); font-size: .95rem; max-width: 560px; line-height: 1.6; margin: 0 0 1rem;}

/* hero */
.sw-hero {display:grid; grid-template-columns: 1.3fr .8fr; gap: 2.4rem; align-items:center; margin: 1.2rem 0 .6rem;}
.sw-display {font-family: var(--display), serif; font-weight: 300; text-transform: uppercase; line-height: .86; color: var(--blush); font-size: clamp(2.4rem, 5.5vw, 4.2rem); margin: .6rem 0 0;}
.sw-display .big {display:block; font-size: clamp(4.4rem, 13vw, 9.4rem); line-height: .85; letter-spacing: -.02em;
  background: linear-gradient(180deg, var(--blush) 0%, var(--rose) 75%); -webkit-background-clip:text; background-clip:text; color: transparent;}
.sw-lead {color: var(--muted); max-width: 470px; line-height: 1.7; margin-top: 1.2rem; font-size: 1rem;}
.sw-tags {font-size:.66rem; letter-spacing:.22em; text-transform:uppercase; color: var(--muted); margin-top: 1.6rem;}
.sw-arch {position:relative; border: 1px solid var(--line); border-radius: 999px 999px 26px 26px; padding: 3.2rem 1.4rem 1.6rem; text-align:center;
  background: linear-gradient(165deg, var(--wine-soft), var(--wine) 55%, var(--wine-deep));}
.sw-arch .lbl {font-size:.66rem; letter-spacing:.24em; text-transform:uppercase; color: var(--muted);}
.sw-ring {position:relative; width:150px; height:150px; margin: .8rem auto .4rem;}
.sw-ring svg {width:100%; height:100%; transform: rotate(-90deg);}
.sw-ring .num {position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; font-family: var(--display), serif; font-size: 3rem; font-weight:300; color: var(--blush); line-height:1;}
.sw-ring .num small {font-size:.62rem; letter-spacing:.2em; color: var(--muted); font-family: var(--text), sans-serif; margin-top:.2rem;}
.sw-arch .verdict {font-family: var(--display), serif; font-style: italic; color: var(--rose); font-size: 1.3rem;}
.sw-arch .row {display:flex; justify-content:space-between; border-top:1px solid var(--line); margin-top:1.1rem; padding-top:.8rem; font-size:.78rem; color: var(--muted);}
.sw-arch .row b {color: var(--blush); font-weight:500;}
.sw-arch .verdict svg {width:1.1rem; height:1.1rem; vertical-align:-.1rem; margin-left:.4rem; stroke:var(--rose); fill:none; stroke-width:1.8;}
.sw-panel {display:flex; align-items:center; gap:.9rem; border:1px solid var(--line); border-radius:16px; background: rgba(42,10,18,.35); padding:.8rem 1rem; margin-top:1.1rem; text-align:left;}
.sw-panel .half {display:flex; align-items:center; gap:.7rem; flex:1.5;}
.sw-panel .half + .half {flex:1; border-left:1px solid var(--line); padding-left:.9rem;}
.sw-panel svg {width:2rem; height:2rem; flex:none; fill:var(--rose);}
.sw-panel b {display:block; font-weight:500; color:var(--blush); font-size:.95rem;}
.sw-panel small {display:block; color:var(--muted); font-size:.74rem; line-height:1.35;}
.sw-badge-round {position:absolute; top:-18px; right:-14px; width:92px; height:92px;}

/* narrative + stat cards */
.sw-about {display:grid; grid-template-columns: 1fr 1.5fr; gap: 2.4rem; align-items:center;}
.sw-cards {display:grid; grid-template-columns: repeat(3, 1fr); gap: 1rem;}
.sw-card {background: linear-gradient(160deg, var(--wine-soft), var(--wine) 70%); border: 1px solid var(--line); border-radius: 22px; padding: 1.3rem 1.5rem; height:100%;}
.sw-card .bar {width:22px; height:2px; background: var(--rose); margin-bottom:.9rem;}
.sw-card .lbl {font-family: var(--display), serif; font-weight: 600; color: var(--blush); font-size:.8rem; letter-spacing:.22em; text-transform:uppercase;}
.sw-card .val {font-family: var(--display), serif; font-size: 2.3rem; font-weight: 400; color: var(--blush); line-height:1.1; margin-top:.25rem;}
.sw-card .sub {font-family: var(--display), serif; color: var(--blush); font-size:1.02rem; margin-top:.2rem;}

/* alerts */
.sw-alert {border:1px solid var(--line); border-left:3px solid var(--rose); border-radius:16px; padding:.75rem 1rem; margin:.4rem 0; background: rgba(74,18,32,.7); color: var(--blush); font-size:.92rem;}
.sw-alert.serif {font-family: var(--display), serif; font-size: 1.08rem;}
.sw-alert code, .stMarkdown code {color: var(--rose) !important; background: rgba(246,220,211,.1) !important;}
.sw-alert.warn {border-color: var(--rose); background: transparent;}
.sw-alert.bad {background: var(--rose); color: var(--wine-deep); border-color: var(--rose);}

/* suggestion tiles (light cards for contrast) */
.sw-tiles {display:grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 1rem;}
.sw-tile {background: linear-gradient(135deg, var(--wine-soft), var(--wine)); border: 1px solid var(--line); color: var(--blush); border-radius: 22px; padding: 1.1rem 1.4rem;}
.sw-tile .n {font-family: var(--display), serif; font-size: 1.7rem; color: var(--blush); line-height:1;}
.sw-tile p {margin:.4rem 0 0; font-size:1.02rem; line-height:1.5; color: var(--blush);}

/* process steps */
.sw-steps {display:grid; grid-template-columns: repeat(5, 1fr); gap: 1.2rem;}
.sw-step .n {font-family: var(--display), serif; font-size: 2.6rem; font-weight:300; color: var(--rose); line-height:1; display:flex; align-items:center; gap:.7rem;}
.sw-step .n::after {content:""; flex:1; height:1px; background: var(--rose); opacity:.35;}
.sw-step:last-child .n::after {display:none;}
.sw-step h4 {font-family: var(--text), sans-serif; font-size:.7rem; letter-spacing:.2em; text-transform:uppercase; margin:.8rem 0 .3rem; color: var(--blush);}
.sw-step p {color: var(--muted); font-size:.85rem; line-height:1.55; margin:0;}

/* call-to-action band */
.sw-cta {border:1px solid var(--line); border-radius: 18px; padding: 1.8rem 2rem; margin-top: 2.2rem; background: linear-gradient(120deg, var(--wine-soft), var(--wine) 60%, var(--wine-deep));}

/* progress bars + badges */
.sw-bar {background: rgba(246,220,211,.12); border-radius: 99px; height: 6px; overflow:hidden; margin:.3rem 0 1rem;}
.sw-bar > div {height:100%; border-radius:99px; background: linear-gradient(90deg, var(--rose), var(--blush));}
.sw-bar.over > div {background: var(--blush);}
.sw-badge {display:inline-block; padding:.1rem .7rem; border-radius:99px; font-size:.64rem; letter-spacing:.16em; text-transform:uppercase; border:1px solid var(--rose); color: var(--rose);}
.sw-badge.dark {background: var(--rose); color: var(--wine-deep);}

/* streamlit widgets */
[data-testid="stPlotlyChart"] {background: linear-gradient(160deg, var(--wine-soft), var(--wine) 60%); border:1px solid var(--line); border-radius:22px; padding:.5rem;}
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button, .stLinkButton > a {
  border-radius: 999px; border: 1px solid rgba(227,166,143,.6); background: transparent; color: var(--blush);
  font-size: .7rem; letter-spacing: .18em; text-transform: uppercase; padding: .5rem 1.3rem; transition: all .2s;}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover, .stLinkButton > a:hover {background: rgba(227,166,143,.14); border-color: var(--rose); color: var(--blush);}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"], .stLinkButton > a[kind="primary"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {background: var(--rose); border-color: var(--rose); color: var(--wine-deep); font-weight: 600;}
.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {background: var(--blush); color: var(--wine-deep);}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {background: var(--wine-soft) !important; border-color: transparent !important; border-radius: 12px !important;}
[data-baseweb="base-input"] {background: transparent !important;}
div[data-testid="stForm"] {border: 1px solid rgba(227,166,143,.5); border-radius: 24px; background: rgba(42,10,18,.35); padding: 1.4rem;}
[data-testid="stExpander"] {border: 1px solid var(--line); border-radius: 16px; background: rgba(74,18,32,.4);}
button[data-baseweb="tab"] p {font-size:1.05rem; font-weight:500; letter-spacing:.01em; text-transform:none; color: var(--blush);}
button[data-baseweb="tab"][aria-selected="true"] p {color: var(--rose);}
div[data-baseweb="tab-highlight"] {background-color: var(--rose) !important; height: 3px !important;}
div[data-baseweb="tab-border"] {background-color: var(--line) !important;}
.block-container .stButton > button p {white-space: nowrap; overflow: visible; text-overflow: clip;}
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {border:1px solid var(--line); border-radius: 12px; overflow:hidden;}
[data-testid="stChatMessage"] {background: var(--wine); border:1px solid var(--line); border-radius: 18px;}
[data-testid="stChatInput"] > div {background: var(--wine-soft) !important; border: none !important; border-radius: 14px !important;}
code {background: rgba(246,220,211,.1); color: var(--rose);}


/* sign-in card (PIN screen), in the spirit of a glass login card */
.st-key-loginwrap {max-width: 440px; margin: 0 auto;}
.st-key-loginwrap div[data-testid="stForm"] {background: var(--blush); border: none; border-radius: 22px; padding: 1.8rem 1.8rem 1.4rem;
  box-shadow: 0 24px 60px rgba(0,0,0,.5), 0 0 0 10px rgba(246,220,211,.08);}
.st-key-loginwrap div[data-testid="stForm"] label p, .st-key-loginwrap div[data-testid="stForm"] p {color: var(--wine-deep);}
.st-key-loginwrap div[data-testid="stForm"] [data-baseweb="input"] {background: #fff !important; border-color: rgba(74,18,32,.25) !important;}
.st-key-loginwrap div[data-testid="stForm"] input {color: var(--wine-deep) !important;}
.sw-login-title {font-family: var(--display), serif; font-size: 2rem; font-weight: 500; color: var(--blush); text-align: center; margin: 0 0 .2rem;}
.sw-login-sub {text-align: center; color: var(--muted); font-size: .9rem; margin: 0 0 1rem;}

/* smart feature cards */
.sw-smart {display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem;}
.sw-smart .sw-card .why {color: var(--muted); font-size:.76rem; line-height:1.5; margin-top:.55rem; border-top:1px solid var(--line); padding-top:.5rem;}
.sw-score-row {display:flex; justify-content:space-between; align-items:center; font-size:.9rem; margin:.5rem 0 .15rem;}
.sw-score-row b {color: var(--rose); font-weight:500;}
.sw-list {list-style:none; padding:0; margin:0;}
.sw-list li {display:flex; justify-content:space-between; gap:1rem; padding:.6rem 0; border-bottom:1px solid var(--line); font-size:.92rem;}
.sw-list li span:last-child {color: var(--rose); white-space:nowrap;}

@media (max-width: 860px) {
  .sw-hero, .sw-about {grid-template-columns: 1fr;}
  .sw-cards {grid-template-columns: 1fr;}
  .sw-steps {grid-template-columns: 1fr 1fr;}
  .sw-badge-round {right: 6px;}
}
"""


def css() -> str:
    fonts = (f"https://fonts.googleapis.com/css2?family={DISPLAY_FONT.replace(' ', '+')}:ital,wght@0,300;0,400;0,500;1,300;1,400"
             f"&family={TEXT_FONT}:wght@300;400;500;600&display=swap")
    root = (f":root{{--wine-deep:{WINE_DEEP};--wine:{WINE};--wine-soft:{WINE_SOFT};--rose:{ROSE};--blush:{BLUSH};"
            f"--muted:{MUTED};--navline:{mix(ROSE, WINE_SOFT, .6)};--line:{mix(ROSE, WINE, .72)};--display:'{DISPLAY_FONT}';--text:'{TEXT_FONT}';}}")
    return f"<style>@import url('{fonts}');\n{root}\n{_STATIC}</style>"
