"""
ScholarX - a four-agent AI research desk.
Run with:  streamlit run app.py
Keep this file in the same folder as agents.py, tools.py and your .env
"""
import html
import re
import time
from urllib.parse import urlparse

import streamlit as st

st.set_page_config(page_title="ScholarX", page_icon="🎓", layout="wide")

# ----------------------------------------------------------------------------
# Styling + animation
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,800&family=Instrument+Sans:wght@400;500;600&display=swap');

:root{
  --ink:#0E0F24; --ink2:#171937; --line:rgba(160,150,255,.18);
  --violet:#7C5CFF; --cyan:#2DD4FF; --rose:#FF5C93; --paper:#EFEDFF; --mute:#9A98C4;
}
html, body, [class*="css"], .stApp { font-family:'Instrument Sans',sans-serif; color:var(--paper); }
.stApp{
  background:
    radial-gradient(60rem 40rem at 10% -10%, rgba(124,92,255,.35), transparent 60%),
    radial-gradient(50rem 36rem at 100% 0%, rgba(45,212,255,.22), transparent 60%),
    radial-gradient(40rem 30rem at 50% 110%, rgba(255,92,147,.18), transparent 60%),
    var(--ink);
  background-attachment: fixed;
}
#MainMenu, footer, [data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stDecoration"], .stDeployButton{display:none!important}
header[data-testid="stHeader"]{background:transparent!important}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"]{visibility:visible!important;opacity:1!important}
[data-testid="stExpandSidebarButton"] button, [data-testid="stSidebarCollapsedControl"] button, [data-testid="stSidebarCollapseButton"] button{color:var(--paper)!important}
.block-container{max-width:1060px;padding-top:2.2rem;padding-bottom:4rem}

/* ---------- hero: the one orchestrated moment ---------- */
.brand{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;
  font-size:clamp(3.2rem,9vw,6.4rem);line-height:1;letter-spacing:-.03em;margin:.2rem 0 .4rem}
.brand span{display:inline-block;opacity:0;transform:translateY(.6em) rotate(4deg);filter:blur(8px);
  animation:letter .8s cubic-bezier(.2,.9,.2,1) forwards;
  background:linear-gradient(120deg,#fff 0%,#C9BEFF 40%,#7FE3FF 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent}
@keyframes letter{to{opacity:1;transform:none;filter:blur(0)}}
.brand span.x{background-image:linear-gradient(120deg,#FF5C93,#7C5CFF 60%,#2DD4FF)}
.cap{font-style:normal;display:inline-block;margin-left:.12em;font-size:.55em;vertical-align:.45em;animation:nib 3.2s ease-in-out 1.6s infinite;transform-origin:50% 90%}
@keyframes nib{0%,100%{transform:rotate(0)}50%{transform:rotate(-14deg) translateY(-4px)}}
.tag{font-size:1.15rem;color:var(--mute);max-width:36rem;line-height:1.55;margin-bottom:1.6rem;
  opacity:0;animation:fade .8s ease 1.1s forwards}
@keyframes fade{to{opacity:1}}

/* ---------- inputs ---------- */
.stTextInput [data-baseweb="base-input"]{background:transparent!important;border:none!important}
.stTextInput [data-baseweb="input"]{background:rgba(255,255,255,.06)!important;border:1px solid var(--line)!important;
  border-radius:16px!important;min-height:3.5rem;backdrop-filter:blur(10px);
  transition:border-color .25s, box-shadow .25s, background .25s}
.stTextInput [data-baseweb="input"]:hover{border-color:rgba(160,150,255,.45)!important}
.stTextInput [data-baseweb="input"]:focus-within{border-color:var(--violet)!important;background:rgba(124,92,255,.08)!important;
  box-shadow:0 0 0 4px rgba(124,92,255,.22),0 14px 40px rgba(124,92,255,.22)!important}
.stTextInput input{background:transparent url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%239A98C4' stroke-width='2' stroke-linecap='round'><circle cx='11' cy='11' r='7'/><path d='m20 20-3.5-3.5'/></svg>") no-repeat 1.1rem center!important;
  color:var(--paper)!important;padding:.9rem 1.2rem .9rem 3.1rem!important;font-size:1.08rem!important;height:3.5rem}
.stTextInput input::placeholder{color:var(--mute)!important;opacity:.9}
.stTextInput label,[data-testid="InputInstructions"]{display:none!important}
.stButton>button{border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--paper);
  transition:transform .2s, border-color .2s, background .2s}
.stButton>button:hover{transform:translateY(-2px);border-color:var(--violet);background:rgba(124,92,255,.14);color:#fff}
.stButton>button[kind="primary"]{border:none;color:#fff;font-weight:600;font-size:1.02rem;height:3.5rem;
  background:linear-gradient(110deg,#6A4BFF,#8B5CF6,#E0447F,#6A4BFF);background-size:300% 100%;
  animation:sheen 6s linear infinite;box-shadow:0 8px 24px rgba(106,75,255,.35)}
.stButton>button[kind="primary"]:hover{transform:translateY(-2px) scale(1.01);box-shadow:0 10px 30px rgba(124,92,255,.45)}
@keyframes sheen{to{background-position:300% 0}}

/* ---------- the relay (pipeline progress) ---------- */
.relay{position:relative;display:grid;grid-template-columns:repeat(4,1fr);margin:1.4rem 0 .6rem;padding:1.4rem 1rem 1.2rem;
  border:1px solid var(--line);border-radius:22px;background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.015));
  backdrop-filter:blur(10px)}
.track{position:absolute;top:2.95rem;left:12.5%;right:12.5%;height:3px;background:rgba(255,255,255,.1);border-radius:3px}
.fill{height:100%;border-radius:3px;background:linear-gradient(90deg,var(--violet),var(--cyan));
  box-shadow:0 0 14px var(--cyan);animation:grow 1.1s cubic-bezier(.3,.8,.2,1) forwards;width:var(--from)}
@keyframes grow{from{width:var(--from)}to{width:var(--to)}}
.node{position:relative;text-align:center;z-index:1}
.dot{width:3rem;height:3rem;margin:0 auto .6rem;border-radius:50%;display:grid;place-items:center;font-size:1.2rem;
  background:var(--ink2);border:2px solid var(--line);color:var(--mute);transition:all .3s}
.node.done .dot{background:linear-gradient(135deg,var(--violet),var(--cyan));border-color:transparent;color:#fff;
  animation:pop .5s cubic-bezier(.3,1.6,.5,1)}
.node.active .dot{border-color:var(--cyan);color:#fff;animation:pulse 1.5s ease-out infinite}
.node.active .dot::after{content:"";position:absolute;width:3rem;height:3rem;border-radius:50%;
  border:2px solid transparent;border-top-color:var(--rose);animation:spin .9s linear infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(45,212,255,.55)}100%{box-shadow:0 0 0 18px rgba(45,212,255,0)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pop{0%{transform:scale(.6)}100%{transform:scale(1)}}
.nm{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:1.05rem}
.ds{color:var(--mute);font-size:.86rem;margin-top:.1rem}
.tm{color:var(--cyan);font-size:.8rem;margin-top:.25rem;min-height:1rem}
.node.idle .nm{color:var(--mute)}
.say{display:flex;align-items:center;gap:.6rem;color:var(--mute);margin:.3rem .2rem 1.2rem;font-size:.98rem}
.say i{width:.55rem;height:.55rem;border-radius:50%;background:var(--cyan);animation:blink 1s ease-in-out infinite}
@keyframes blink{50%{opacity:.2;transform:scale(.6)}}

/* ---------- results ---------- */
.ring-wrap{display:flex;align-items:center;gap:1.4rem;padding:1.2rem 1.4rem;border:1px solid var(--line);border-radius:22px;
  background:rgba(255,255,255,.04);margin:1rem 0}
.ring{position:relative;width:132px;height:132px;flex:none}
.ring svg{transform:rotate(-90deg)}
.ring .bg{stroke:rgba(255,255,255,.09)}
.ring .fg{stroke-dasharray:352;stroke-dashoffset:352;stroke-linecap:round;animation:ringfill 1.6s cubic-bezier(.3,.8,.2,1) .2s forwards}
@keyframes ringfill{to{stroke-dashoffset:var(--off)}}
.ring b{position:absolute;inset:0;display:grid;place-items:center;font-family:'Bricolage Grotesque',sans-serif;
  font-size:2.3rem;animation:pop .7s cubic-bezier(.3,1.6,.5,1) .5s backwards}
.ring small{font-size:1rem;color:var(--mute);margin-left:2px}
.verdict{font-size:1.1rem;line-height:1.5}
.verdict span{color:var(--mute);display:block;font-size:.9rem;margin-bottom:.2rem}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
@media(max-width:760px){.cols{grid-template-columns:1fr}.relay{grid-template-columns:repeat(2,1fr);row-gap:1.4rem}.track{display:none}}
.card{border:1px solid var(--line);border-radius:18px;padding:1rem 1.2rem;background:rgba(255,255,255,.04)}
.card h4{font-family:'Bricolage Grotesque',sans-serif;margin:0 0 .5rem;font-size:1.1rem}
.card.good{border-left:3px solid var(--cyan)}
.card.warn{border-left:3px solid var(--rose)}
.card li{margin:.35rem 0;line-height:1.5}
.src{display:flex;align-items:center;gap:.7rem;padding:.65rem .9rem;border:1px solid var(--line);border-radius:14px;
  margin:.45rem 0;background:rgba(255,255,255,.035);text-decoration:none!important;color:var(--paper)!important;
  transition:transform .2s,border-color .2s}
.src:hover{transform:translateX(6px);border-color:var(--cyan)}
.src img{width:20px;height:20px;border-radius:5px}
.src small{color:var(--mute);margin-left:auto;max-width:50%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* tabs + markdown */
.stTabs [data-baseweb="tab-list"]{gap:.4rem;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{border-radius:10px 10px 0 0;color:var(--mute)}
.stTabs [aria-selected="true"]{color:#fff!important}
.stTabs [data-baseweb="tab-highlight"]{background:linear-gradient(90deg,var(--violet),var(--cyan))!important}
.stMarkdown h1,.stMarkdown h2,.stMarkdown h3{font-family:'Bricolage Grotesque',sans-serif;letter-spacing:-.01em}
.stMarkdown p,.stMarkdown li{line-height:1.7;max-width:72ch}
section[data-testid="stSidebar"]{background:rgba(14,15,36,.85);border-right:1px solid var(--line)}
.err{border:1px solid rgba(255,92,147,.5);background:rgba(255,92,147,.08);border-radius:16px;padding:1rem 1.2rem}

@media (prefers-reduced-motion: reduce){*{animation-duration:.01ms!important;animation-iteration-count:1!important;transition:none!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
STEPS = [
    ("Scout", "Searches the web", "✦", "Scout is searching the web for fresh sources"),
    ("Reader", "Reads the best page", "☰", "Reader is opening the most relevant page"),
    ("Writer", "Drafts the report", "✎", "Writer is turning notes into a structured report"),
    ("Critic", "Reviews the draft", "◎", "Critic is scoring the report"),
]


def to_text(content) -> str:
    """Gemini can return a list of content blocks; OpenAI returns a string."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type", "text") == "text":
                parts.append(block.get("text", ""))
        return "".join(parts)
    return str(content)


def relay(active: int, times: dict, say: str = "") -> str:
    to = min(100, active / 3 * 100) if active < 4 else 100
    frm = max(0, (active - 1) / 3 * 100) if active < 4 else 100
    nodes = ""
    for i, (name, desc, icon, _) in enumerate(STEPS):
        state = "done" if i < active else "active" if i == active else "idle"
        mark = "✓" if state == "done" else icon
        t = f"{times[i]:.1f}s" if i in times else ""
        nodes += (
            f'<div class="node {state}"><div class="dot">{mark}</div>'
            f'<div class="nm">{name}</div><div class="ds">{desc}</div><div class="tm">{t}</div></div>'
        )
    html_ = (
        f'<div class="relay"><div class="track"><div class="fill" style="--from:{frm}%;--to:{to}%"></div></div>'
        f"{nodes}</div>"
    )
    if say:
        html_ += f'<div class="say"><i></i>{html.escape(say)}</div>'
    return html_


def extract_urls(*texts):
    seen, out = set(), []
    for t in texts:
        for u in re.findall(r"https?://[^\s)\]>\"'*]+", t or ""):
            u = u.rstrip(".,;")
            if u not in seen:
                seen.add(u)
                out.append(u)
    return out


def parse_feedback(fb: str):
    score = None
    m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", fb)
    if m:
        score = float(m.group(1))

    def section(title, stop):
        m = re.search(rf"{title}:?\s*\n(.*?)(?=\n\s*(?:{stop}):?|\Z)", fb, re.S | re.I)
        if not m:
            return []
        return [re.sub(r"^[-*•]\s*", "", l).strip() for l in m.group(1).splitlines() if l.strip()]

    strengths = section("Strengths", "Areas to Improve|One line verdict")
    improve = section("Areas to Improve", "One line verdict")
    v = re.search(r"One line verdict:?\s*\n?(.*)", fb, re.S | re.I)
    verdict = v.group(1).strip() if v else ""
    return score, strengths, improve, verdict


def ring_html(score: float) -> str:
    off = 352 * (1 - max(0, min(score, 10)) / 10)
    return (
        '<div class="ring"><svg width="132" height="132" viewBox="0 0 132 132">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#7C5CFF"/><stop offset="1" stop-color="#2DD4FF"/></linearGradient></defs>'
        '<circle class="bg" cx="66" cy="66" r="56" fill="none" stroke-width="10"/>'
        f'<circle class="fg" cx="66" cy="66" r="56" fill="none" stroke="url(#g)" stroke-width="10" style="--off:{off}"/>'
        f'</svg><b>{score:g}<small>/10</small></b></div>'
    )


def li(items):
    return "<ul>" + "".join(f"<li>{html.escape(i)}</li>" for i in items) + "</ul>"


def render_results(state: dict):
    score, strengths, improve, verdict = parse_feedback(state["feedback"])
    if score is not None:
        st.markdown(
            f'<div class="ring-wrap">{ring_html(score)}'
            f'<div class="verdict"><span>Critic’s verdict</span>{html.escape(verdict or "Review complete.")}</div></div>',
            unsafe_allow_html=True,
        )

    tab_report, tab_review, tab_src, tab_log = st.tabs(["Report", "Review", "Sources", "Agent notes"])

    with tab_report:
        st.markdown(state["report"])
        st.download_button(
            "Download report (.md)",
            state["report"],
            file_name=re.sub(r"\W+", "_", state["topic"]).strip("_")[:50] + "_report.md",
            mime="text/markdown",
        )

    with tab_review:
        if strengths or improve:
            st.markdown(
                f'<div class="cols"><div class="card good"><h4>What works</h4>{li(strengths)}</div>'
                f'<div class="card warn"><h4>What to improve</h4>{li(improve)}</div></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(state["feedback"])

    with tab_src:
        urls = extract_urls(state["search_results"], state["scraped_content"], state["report"])
        if not urls:
            st.info("No URLs were found in the research output.")
        for u in urls:
            host = urlparse(u).netloc.replace("www.", "")
            st.markdown(
                f'<a class="src" href="{html.escape(u)}" target="_blank" rel="noopener">'
                f'<img src="https://www.google.com/s2/favicons?domain={host}&sz=64" alt="">'
                f'<b>{html.escape(host)}</b><small>{html.escape(u)}</small></a>',
                unsafe_allow_html=True,
            )

    with tab_log:
        with st.expander("Scout: search results"):
            st.text(state["search_results"])
        with st.expander("Reader: scraped content"):
            st.text(state["scraped_content"])


def run_pipeline(topic: str, slot) -> dict:
    """Same four steps as pipeline.py, with live progress for the UI."""
    from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

    state, times = {"topic": topic}, {}

    def begin(i):
        slot.markdown(relay(i, times, STEPS[i][3]), unsafe_allow_html=True)
        return time.time()

    t = begin(0)
    res = build_search_agent().invoke(
        {"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]}
    )
    state["search_results"] = to_text(res["messages"][-1].content)
    times[0] = time.time() - t

    t = begin(1)
    res = build_reader_agent().invoke(
        {"messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}")]}
    )
    state["scraped_content"] = to_text(res["messages"][-1].content)
    times[1] = time.time() - t

    t = begin(2)
    research = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )
    state["report"] = to_text(writer_chain.invoke({"topic": topic, "research": research}))
    times[2] = time.time() - t

    t = begin(3)
    state["feedback"] = to_text(critic_chain.invoke({"report": state["report"]}))
    times[3] = time.time() - t

    slot.markdown(relay(4, times), unsafe_allow_html=True)
    return state


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []
if "current" not in st.session_state:
    st.session_state.current = None
if "topic" not in st.session_state:
    st.session_state.topic = ""

with st.sidebar:
    st.markdown("### Past research")
    if not st.session_state.history:
        st.caption("Your finished reports will show up here.")
    for idx, item in enumerate(reversed(st.session_state.history)):
        if st.button(item["topic"][:34], key=f"h{idx}", use_container_width=True):
            st.session_state.current = item
            st.rerun()

letters = "".join(
    f'<span class="{"x" if c == "X" else ""}" style="animation-delay:{0.07 * i:.2f}s">{c}</span>'
    for i, c in enumerate("ScholarX")
)
st.markdown(
    f'<div class="brand">{letters}<i class="cap">🎓</i></div>'
    '<div class="tag">Give it a topic. Four AI agents search, read, write and review, '
    "then hand you a sourced report with a quality score.</div>",
    unsafe_allow_html=True,
)

def _on_enter():
    st.session_state.run_now = True


c1, c2 = st.columns([5, 1.3], vertical_alignment="center")
with c1:
    st.text_input("topic", key="topic", placeholder="What do you want to research?",
                  label_visibility="collapsed", on_change=_on_enter)
with c2:
    clicked = st.button("Start research", type="primary", use_container_width=True)
go = clicked or st.session_state.pop("run_now", False)

examples = ["Solid-state batteries", "How CRISPR is used in agriculture", "India’s semiconductor mission"]
cols = st.columns(len(examples))
for col, ex in zip(cols, examples):
    col.button(ex, key=f"ex-{ex}", use_container_width=True, on_click=lambda e=ex: st.session_state.update(topic=e))

slot = st.empty()

if go:
    topic = st.session_state.topic.strip()
    if not topic:
        st.warning("Type a topic first, or pick one of the examples.")
    else:
        try:
            result = run_pipeline(topic, slot)
            st.session_state.history.append(result)
            st.session_state.current = result
        except Exception as e:  # missing keys, network, quota...
            slot.empty()
            msg = str(e)
            if "NOT_FOUND" in msg or "no longer available" in msg:
                hint = "This model name is retired. Change the model= value in agents.py to gemini-3.5-flash-lite."
            elif "API key" in msg or "API_KEY" in msg or "PERMISSION_DENIED" in msg:
                hint = "Check GOOGLE_API_KEY and TAVILY_API_KEY in your .env file."
            else:
                hint = "Check your internet connection, API quota, and that agents.py and tools.py sit next to app.py."
            st.markdown(
                f'<div class="err"><b>The pipeline stopped.</b><br>{html.escape(msg[:400])}<br><br>{html.escape(hint)}</div>',
                unsafe_allow_html=True,
            )

if st.session_state.current:
    if not go:
        slot.markdown(relay(4, {}), unsafe_allow_html=True)
    st.markdown(f"## {html.escape(st.session_state.current['topic'])}")
    render_results(st.session_state.current)
