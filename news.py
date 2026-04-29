import streamlit as st
import feedparser
import requests
import json
from datetime import datetime
import urllib.parse
import time

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="स्थानिक बातम्या | Local News",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  (clean saffron-white-blue palette)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tiro+Devanagari+Marathi&family=Noto+Sans:wght@400;600;700&family=Merriweather:wght@700&display=swap');

/* ── Root tokens ── */
:root {
    --bg:        #0f1117;
    --surface:   #1a1d27;
    --card:      #22263a;
    --border:    #2e3350;
    --saffron:   #ff9933;
    --gold:      #f5c518;
    --blue:      #4a9eff;
    --green:     #2ecc71;
    --red:       #e74c3c;
    --text:      #e8eaf0;
    --muted:     #8892b0;
    --radius:    12px;
}
[data-theme="light"] {
    --bg:      #f5f5f0;
    --surface: #ffffff;
    --card:    #ffffff;
    --border:  #dde0e8;
    --text:    #1a1d27;
    --muted:   #5a6075;
}

/* ── Global ── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Noto Sans', sans-serif;
}
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}

/* ── Header ── */
.site-header {
    background: linear-gradient(135deg, #0f1117 0%, #1a0a00 50%, #0d1f3c 100%);
    border-bottom: 3px solid var(--saffron);
    padding: 1.4rem 2rem;
    border-radius: 0 0 var(--radius) var(--radius);
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.site-header::before {
    content: '';
    position: absolute; inset: 0;
    background: repeating-linear-gradient(
        45deg,
        transparent, transparent 20px,
        rgba(255,153,51,.04) 20px, rgba(255,153,51,.04) 21px
    );
}
.site-title {
    font-family: 'Merriweather', serif;
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(90deg, var(--saffron), var(--gold));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.site-subtitle {
    color: var(--muted);
    font-size: .85rem;
    margin-top: .3rem;
    letter-spacing: .05em;
}
.live-badge {
    display: inline-flex; align-items: center; gap: .4rem;
    background: rgba(231,76,60,.15);
    border: 1px solid var(--red);
    color: var(--red);
    padding: .2rem .6rem;
    border-radius: 20px;
    font-size: .7rem;
    font-weight: 700;
    letter-spacing: .1em;
    margin-left: 1rem;
}
.live-badge::before {
    content: '●';
    animation: blink 1s infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.2} }

/* ── News cards ── */
.news-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 4px solid var(--saffron);
    border-radius: var(--radius);
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    transition: transform .15s, box-shadow .15s;
}
.news-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0,0,0,.4);
}
.news-card.sports  { border-left-color: var(--green); }
.news-card.tech    { border-left-color: var(--blue); }
.news-card.politics{ border-left-color: var(--red); }

.news-meta {
    display: flex; align-items: center; gap: .6rem;
    font-size: .72rem; color: var(--muted);
    margin-bottom: .5rem;
}
.cat-badge {
    padding: .15rem .5rem;
    border-radius: 4px;
    font-size: .68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .06em;
}
.cat-general  { background: rgba(255,153,51,.2); color: var(--saffron); }
.cat-sports   { background: rgba(46,204,113,.2); color: var(--green); }
.cat-tech     { background: rgba(74,158,255,.2); color: var(--blue); }
.cat-politics { background: rgba(231,76,60,.2);  color: var(--red); }

.news-title {
    font-family: 'Merriweather', serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    margin: .3rem 0 .5rem;
    line-height: 1.45;
}
.news-title a {
    color: inherit !important;
    text-decoration: none;
}
.news-title a:hover { color: var(--saffron) !important; }

.marathi-summary {
    font-family: 'Tiro Devanagari Marathi', 'Noto Sans', serif;
    font-size: .92rem;
    color: #c8cde0;
    background: rgba(255,153,51,.06);
    border-left: 3px solid rgba(255,153,51,.3);
    padding: .6rem .9rem;
    border-radius: 0 6px 6px 0;
    margin: .5rem 0;
    line-height: 1.7;
}

.why-matters {
    font-size: .82rem;
    color: var(--muted);
    background: rgba(74,158,255,.06);
    border: 1px solid rgba(74,158,255,.15);
    border-radius: 6px;
    padding: .5rem .8rem;
    margin-top: .5rem;
}
.why-matters strong { color: var(--blue); }

/* ── Weather card ── */
.weather-card {
    background: linear-gradient(135deg, #1a2a4a, #0d1f3c);
    border: 1px solid rgba(74,158,255,.3);
    border-radius: var(--radius);
    padding: 1.2rem;
    text-align: center;
    margin-bottom: 1rem;
}
.weather-temp {
    font-size: 2.8rem;
    font-weight: 700;
    color: var(--blue);
    line-height: 1;
}
.weather-city {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text);
    margin-top: .3rem;
}
.weather-desc {
    font-size: .82rem;
    color: var(--muted);
    margin-top: .2rem;
}
.weather-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: .5rem;
    margin-top: .8rem;
}
.weather-stat {
    background: rgba(255,255,255,.05);
    border-radius: 6px;
    padding: .4rem;
    font-size: .75rem;
    color: var(--muted);
}
.weather-stat span { color: var(--text); font-weight: 600; display: block; }

/* ── Info section ── */
.info-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.2rem;
    margin-bottom: .7rem;
}
.info-card h4 {
    color: var(--gold);
    margin: 0 0 .5rem;
    font-size: .85rem;
    text-transform: uppercase;
    letter-spacing: .08em;
}
.info-item {
    font-size: .82rem;
    color: var(--muted);
    padding: .3rem 0;
    border-bottom: 1px solid var(--border);
}
.info-item:last-child { border-bottom: none; }
.info-item a { color: var(--blue); text-decoration: none; }
.info-item a:hover { text-decoration: underline; }

/* ── Trending ── */
.trend-tag {
    display: inline-block;
    background: rgba(255,153,51,.12);
    border: 1px solid rgba(255,153,51,.3);
    color: var(--saffron);
    padding: .3rem .7rem;
    border-radius: 20px;
    font-size: .78rem;
    margin: .25rem;
    cursor: default;
}

/* ── Dividers / labels ── */
.section-label {
    font-size: .72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .12em;
    color: var(--muted);
    margin: 1.5rem 0 .7rem;
    display: flex; align-items: center; gap: .5rem;
}
.section-label::after {
    content: ''; flex: 1;
    height: 1px; background: var(--border);
}

/* ── Streamlit tweaks ── */
div[data-testid="stSelectbox"] label,
div[data-testid="stRadio"] label,
div[data-testid="stTextInput"] label {
    color: var(--muted) !important;
    font-size: .8rem !important;
    text-transform: uppercase;
    letter-spacing: .08em;
}
.stButton > button {
    background: linear-gradient(135deg, var(--saffron), #e67e22) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    padding: .45rem 1.2rem !important;
}
.stButton > button:hover {
    opacity: .9;
    transform: translateY(-1px);
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
CITIES = [
    "Solapur", "Pune", "Mumbai", "Nagpur", "Nashik",
    "Aurangabad", "Kolhapur", "Satara", "Latur", "Nanded",
    "Pandharpur", "Sangli", "Amravati", "Akola", "Jalgaon",
    "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Kolkata",
]

CATEGORY_RSS = {
    "General":  "https://news.google.com/rss/search?q={city}&hl=en-IN&gl=IN&ceid=IN:en",
    "Sports":   "https://news.google.com/rss/search?q={city}+sports&hl=en-IN&gl=IN&ceid=IN:en",
    "Tech":     "https://news.google.com/rss/search?q={city}+technology&hl=en-IN&gl=IN&ceid=IN:en",
    "Politics": "https://news.google.com/rss/search?q={city}+politics&hl=en-IN&gl=IN&ceid=IN:en",
    "Business": "https://news.google.com/rss/search?q={city}+business&hl=en-IN&gl=IN&ceid=IN:en",
}

WEATHER_API = "https://wttr.in/{city}?format=j1"

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
@st.cache_data(ttl=600)
def fetch_news(city: str, category: str, limit: int = 8):
    url = CATEGORY_RSS[category].format(city=urllib.parse.quote(city))
    feed = feedparser.parse(url)
    items = []
    for entry in feed.entries[:limit]:
        items.append({
            "title": entry.get("title", "No title"),
            "link":  entry.get("link",  "#"),
            "published": entry.get("published", ""),
            "source": entry.get("source", {}).get("title", "News"),
        })
    return items


@st.cache_data(ttl=900)
def fetch_weather(city: str):
    try:
        r = requests.get(WEATHER_API.format(city=urllib.parse.quote(city)), timeout=8)
        if r.status_code == 200:
            d = r.json()
            cur = d["current_condition"][0]
            return {
                "temp_c":    cur["temp_C"],
                "feels":     cur["FeelsLikeC"],
                "humidity":  cur["humidity"],
                "wind_kmph": cur["windspeedKmph"],
                "desc":      cur["weatherDesc"][0]["value"],
                "uv":        cur.get("uvIndex", "–"),
            }
    except Exception:
        pass
    return None


def call_claude(prompt: str) -> str:
    """Call Anthropic API (key injected by environment)."""
    try:
        resp = requests.post(
            ANTHROPIC_API_URL,
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 300,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=20,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["content"][0]["text"].strip()
    except Exception:
        pass
    return ""


@st.cache_data(ttl=3600, show_spinner=False)
def get_marathi_summary(title: str) -> str:
    prompt = (
        f"You are a Marathi news journalist. Given this English news headline, "
        f"write EXACTLY 2 short sentences summarizing it in simple, clear Marathi "
        f"(Devanagari script). Do not add any English. Keep each sentence under 20 words.\n\n"
        f"Headline: {title}"
    )
    result = call_claude(prompt)
    if result:
        return result
    # Fallback — very basic placeholder
    return "ही बातमी स्थानिक घडामोडींशी संबंधित आहे. अधिक माहितीसाठी खालील लिंकवर क्लिक करा."


@st.cache_data(ttl=3600, show_spinner=False)
def get_why_matters(title: str) -> str:
    prompt = (
        f"In 1-2 simple English sentences, explain WHY this news headline matters "
        f"to a local Indian reader. Be direct and practical. No jargon.\n\n"
        f"Headline: {title}"
    )
    result = call_claude(prompt)
    if result:
        return result
    return "This story may affect your community or daily life."


def weather_icon(desc: str) -> str:
    desc = desc.lower()
    if "rain" in desc:   return "🌧️"
    if "cloud" in desc:  return "☁️"
    if "sun" in desc or "clear" in desc: return "☀️"
    if "storm" in desc:  return "⛈️"
    if "fog" in desc or "mist" in desc:  return "🌫️"
    if "snow" in desc:   return "❄️"
    return "🌤️"


def cat_class(cat: str) -> str:
    return {"Sports": "sports", "Tech": "tech", "Politics": "politics"}.get(cat, "general")


def local_jobs_html(city: str) -> str:
    enc = urllib.parse.quote(f"{city} jobs")
    links = [
        (f"Search on LinkedIn",    f"https://www.linkedin.com/jobs/search/?keywords={enc}"),
        (f"Search on Naukri.com",  f"https://www.naukri.com/{city.lower()}-jobs"),
        (f"Search on Indeed",      f"https://in.indeed.com/jobs?q={enc}"),
        (f"Govt Jobs (Rozgar)",    f"https://www.rojgarsamachar.gov.in/"),
    ]
    rows = "".join(f'<div class="info-item"><a href="{u}" target="_blank">🔗 {t}</a></div>' for t, u in links)
    return f'<div class="info-card"><h4>💼 Latest Jobs – {city}</h4>{rows}</div>'


def local_events_html(city: str) -> str:
    enc = urllib.parse.quote(city)
    links = [
        ("Events on BookMyShow",  f"https://in.bookmyshow.com/explore/events-{city.lower()}"),
        ("Meetup.com Events",     f"https://www.meetup.com/find/?location={enc}"),
        ("Google Events Search",  f"https://www.google.com/search?q=events+in+{enc}+this+week"),
    ]
    rows = "".join(f'<div class="info-item"><a href="{u}" target="_blank">🔗 {t}</a></div>' for t, u in links)
    return f'<div class="info-card"><h4>📅 Events & Activities – {city}</h4>{rows}</div>'


def announcements_html(city: str) -> str:
    enc = urllib.parse.quote(city)
    links = [
        ("Municipal Corporation",  f"https://www.google.com/search?q={enc}+municipal+corporation+announcements"),
        ("Govt of Maharashtra",    "https://www.maharashtra.gov.in/"),
        ("National Disaster Alerts","https://ndma.gov.in/"),
    ]
    rows = "".join(f'<div class="info-item"><a href="{u}" target="_blank">🔗 {t}</a></div>' for t, u in links)
    return f'<div class="info-card"><h4>📢 Announcements – {city}</h4>{rows}</div>'


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🏙️ Select Your City")
    city_input = st.text_input("Type a city name", placeholder="e.g. Solapur")
    city_select = st.selectbox("…or choose from list", [""] + CITIES)
    city = city_input.strip() if city_input.strip() else (city_select or "Pune")

    st.markdown("---")
    st.markdown("### 📂 News Category")
    category = st.radio("Filter by", list(CATEGORY_RSS.keys()), index=0)

    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    num_news  = st.slider("Headlines to show", 3, 10, 6)
    show_ai   = st.checkbox("Show Marathi AI Summary", value=True)
    show_why  = st.checkbox("Show 'Why it matters'",   value=True)
    show_local = st.checkbox("Show Local Info",        value=True)

    st.markdown("---")
    if st.button("🔄 Refresh Now"):
        st.cache_data.clear()
        st.rerun()

    st.markdown(f"<div style='font-size:.7rem;color:#555;margin-top:1rem'>Last update: {datetime.now().strftime('%d %b %Y, %I:%M %p')}</div>",
                unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="site-header">
  <div class="site-title">
    📰 स्थानिक बातम्या
    <span class="live-badge">LIVE</span>
  </div>
  <div class="site-subtitle">Smart Local News & Information Hub &nbsp;·&nbsp; {city.upper()}</div>
</div>
""", unsafe_allow_html=True)

col_main, col_side = st.columns([2.4, 1], gap="large")


# ─────────────────────────────────────────────
# MAIN COLUMN — NEWS
# ─────────────────────────────────────────────
with col_main:
    st.markdown(f'<div class="section-label">🗞️ {category} News — {city}</div>', unsafe_allow_html=True)

    with st.spinner(f"Fetching latest {category.lower()} news for {city}…"):
        news_items = fetch_news(city, category, num_news)

    if not news_items:
        st.warning("No news found. Try a different city or category.")
    else:
        for i, item in enumerate(news_items, 1):
            ccat = cat_class(category)
            pub  = item["published"][:16] if item["published"] else "–"
            src  = item["source"]

            # Marathi summary (cached per headline)
            marathi_html = ""
            why_html     = ""

            if show_ai:
                with st.spinner(f"Generating Marathi summary {i}/{len(news_items)}…"):
                    summary = get_marathi_summary(item["title"])
                marathi_html = f'<div class="marathi-summary">🇮🇳 {summary}</div>'

            if show_why:
                why = get_why_matters(item["title"])
                why_html = f'<div class="why-matters"><strong>💡 Why it matters:</strong> {why}</div>'

            st.markdown(f"""
<div class="news-card {ccat}">
  <div class="news-meta">
    <span class="cat-badge cat-{ccat}">{category}</span>
    <span>📡 {src}</span>
    <span>🕐 {pub}</span>
  </div>
  <div class="news-title">
    <a href="{item['link']}" target="_blank">{i}. {item['title']} ↗</a>
  </div>
  {marathi_html}
  {why_html}
</div>
""", unsafe_allow_html=True)

    # Trending topics section
    st.markdown('<div class="section-label">🔥 Trending Topics</div>', unsafe_allow_html=True)
    trending = [
        f"#{city}", "#Maharashtra", "#IndiaNews",
        f"#{category}", "#Breaking", "#LocalUpdates",
        "#Weather", "#JobAlert", "#Marathi"
    ]
    tags_html = "".join(f'<span class="trend-tag">{t}</span>' for t in trending)
    st.markdown(f'<div style="margin-bottom:1rem">{tags_html}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDE COLUMN — WEATHER + LOCAL INFO
# ─────────────────────────────────────────────
with col_side:
    # ── Weather ──
    st.markdown('<div class="section-label">🌦️ Current Weather</div>', unsafe_allow_html=True)
    with st.spinner("Fetching weather…"):
        wx = fetch_weather(city)

    if wx:
        icon = weather_icon(wx["desc"])
        st.markdown(f"""
<div class="weather-card">
  <div style="font-size:3rem">{icon}</div>
  <div class="weather-temp">{wx['temp_c']}°C</div>
  <div class="weather-city">{city}</div>
  <div class="weather-desc">{wx['desc']}</div>
  <div class="weather-grid">
    <div class="weather-stat">Feels like<span>{wx['feels']}°C</span></div>
    <div class="weather-stat">Humidity<span>{wx['humidity']}%</span></div>
    <div class="weather-stat">Wind<span>{wx['wind_kmph']} km/h</span></div>
    <div class="weather-stat">UV Index<span>{wx['uv']}</span></div>
  </div>
</div>
""", unsafe_allow_html=True)
    else:
        st.warning("Weather unavailable.")

    # ── Local info ──
    if show_local:
        st.markdown('<div class="section-label">📍 Local Information</div>', unsafe_allow_html=True)
        st.markdown(local_jobs_html(city), unsafe_allow_html=True)
        st.markdown(local_events_html(city), unsafe_allow_html=True)
        st.markdown(announcements_html(city), unsafe_allow_html=True)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:2rem 0 1rem;color:#444;font-size:.75rem;border-top:1px solid #22263a;margin-top:2rem">
  स्थानिक बातम्या © 2025 &nbsp;·&nbsp; Powered by Google News RSS &amp; AI
  &nbsp;·&nbsp; News links redirect to original sources
</div>
""", unsafe_allow_html=True)