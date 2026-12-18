"""Streamlit UI for the AI Resume Analyzer."""
import html
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

# ---------------------------------------------------------------- styles
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

@property --num { syntax: '<integer>'; initial-value: 0; inherits: false; }

:root {
  --violet: #7c5cff; --pink: #ff7eb6; --mint: #3ddbb0; --sky: #4cc9f0;
  --peach: #ffb38a; --ink: #2d2a4a; --muted: #6f6a8f;
  --glass: rgba(255, 255, 255, 0.72); --border: rgba(124, 92, 255, 0.14);
}

html, body, [class*="css"], .stMarkdown, button, input, textarea {
  font-family: 'Poppins', sans-serif !important;
}

/* ---------- animated pastel background ---------- */
[data-testid="stAppViewContainer"] {
  background: linear-gradient(-45deg, #f5f0ff, #e8f7ff, #fff0f6, #eafff6);
  background-size: 400% 400%;
  animation: bgShift 18s ease infinite;
}
[data-testid="stAppViewContainer"]::before,
[data-testid="stAppViewContainer"]::after {
  content: ""; position: fixed; border-radius: 50%; filter: blur(70px);
  opacity: .55; z-index: 0; pointer-events: none;
}
[data-testid="stAppViewContainer"]::before {
  width: 420px; height: 420px; background: #d9ccff; top: -120px; right: -80px;
  animation: float 14s ease-in-out infinite;
}
[data-testid="stAppViewContainer"]::after {
  width: 360px; height: 360px; background: #c6f5e6; bottom: -120px; left: 10%;
  animation: float 17s ease-in-out infinite reverse;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { position: relative; z-index: 1; padding-top: 2rem; }

@keyframes bgShift { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
@keyframes float { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(40px,30px) scale(1.08)} }
@keyframes fadeUp { from{opacity:0; transform:translateY(24px)} to{opacity:1; transform:none} }
@keyframes pop { 0%{opacity:0; transform:scale(.6)} 80%{transform:scale(1.06)} 100%{opacity:1; transform:scale(1)} }
@keyframes shimmer { to { background-position: 200% center; } }
@keyframes ring { from { stroke-dashoffset: var(--circ); } to { stroke-dashoffset: var(--offset); } }
@keyframes count { from { --num: 0; } to { --num: var(--target); } }
@keyframes grow { from { width: 0; } }
@keyframes pulse { 0%,100%{box-shadow:0 0 0 0 rgba(124,92,255,.35)} 50%{box-shadow:0 0 0 10px rgba(124,92,255,0)} }
@keyframes wiggle { 0%,100%{transform:rotate(0)} 25%{transform:rotate(-8deg)} 75%{transform:rotate(8deg)} }

/* ---------- hero ---------- */
.hero { text-align: center; padding: 1rem 0 1.6rem; animation: fadeUp .8s ease both; }
.hero .badge {
  display: inline-block; padding: .35rem 1rem; border-radius: 999px; font-size: .8rem;
  font-weight: 600; color: var(--violet); background: rgba(124,92,255,.1);
  border: 1px solid var(--border); margin-bottom: .9rem;
}
.hero h1 {
  font-size: 3.1rem; font-weight: 800; margin: 0; line-height: 1.15;
  background: linear-gradient(90deg, #7c5cff, #ff7eb6, #4cc9f0, #7c5cff);
  background-size: 200% auto; -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent; animation: shimmer 6s linear infinite;
}
.hero h1 .icon { -webkit-text-fill-color: initial; display: inline-block; animation: wiggle 3s ease-in-out infinite; }
.hero p { color: var(--muted); font-size: 1.05rem; margin-top: .6rem; }
.pills { display: flex; gap: .6rem; justify-content: center; flex-wrap: wrap; margin-top: 1rem; }
.pills span {
  background: var(--glass); border: 1px solid var(--border); border-radius: 999px;
  padding: .35rem .9rem; font-size: .85rem; color: var(--ink);
  box-shadow: 0 4px 14px rgba(124,92,255,.08); animation: pop .6s ease both;
}
.pills span:nth-child(2){animation-delay:.1s} .pills span:nth-child(3){animation-delay:.2s} .pills span:nth-child(4){animation-delay:.3s}

/* ---------- glass cards (bordered containers) ---------- */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {
  background: var(--glass); backdrop-filter: blur(14px);
  border: 1px solid var(--border) !important; border-radius: 22px !important;
  box-shadow: 0 10px 40px rgba(124, 92, 255, .10);
  animation: fadeUp .7s ease both; transition: transform .3s ease, box-shadow .3s ease;
}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]):hover {
  transform: translateY(-3px); box-shadow: 0 16px 50px rgba(124, 92, 255, .16);
}
.card-title { font-weight: 700; font-size: 1.1rem; color: var(--ink); margin-bottom: .2rem; }
.card-sub { color: var(--muted); font-size: .85rem; margin-bottom: .6rem; }

/* ---------- inputs ---------- */
[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploader"] section {
  background: linear-gradient(135deg, #f7f3ff, #eefaff) !important;
  border: 2px dashed #c9b8ff !important; border-radius: 16px !important;
  transition: all .3s ease;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--violet) !important; transform: scale(1.01); }
.stTextArea textarea, .stTextInput input {
  border-radius: 14px !important; background: #fff !important;
  border: 1.5px solid #e4dcff !important; transition: all .25s ease;
}
.stTextArea textarea:focus, .stTextInput input:focus {
  border-color: var(--violet) !important; box-shadow: 0 0 0 4px rgba(124,92,255,.15) !important;
}

/* ---------- buttons ---------- */
.stButton > button {
  border: none !important; border-radius: 16px !important; padding: .8rem 1.4rem !important;
  font-weight: 700 !important; font-size: 1.05rem !important; color: #fff !important;
  background: linear-gradient(90deg, #7c5cff, #ff7eb6, #7c5cff) !important;
  background-size: 200% auto !important; animation: shimmer 4s linear infinite, pulse 2.4s ease infinite;
  box-shadow: 0 10px 30px rgba(124, 92, 255, .30); transition: transform .2s ease;
}
.stButton > button:hover { transform: translateY(-2px) scale(1.01); }
.stButton > button:active { transform: scale(.98); }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(243,238,255,.95), rgba(234,250,255,.95));
  border-right: 1px solid var(--border);
}
.steps { list-style: none; padding: 0; margin: .4rem 0 0; }
.steps li {
  display: flex; align-items: center; gap: .7rem; padding: .55rem .7rem; margin-bottom: .45rem;
  background: rgba(255,255,255,.75); border-radius: 12px; font-size: .88rem;
  border: 1px solid var(--border); animation: fadeUp .5s ease both; transition: transform .2s ease;
}
.steps li:hover { transform: translateX(4px); }
.steps .n {
  min-width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center;
  color: #fff; font-weight: 700; font-size: .8rem;
  background: linear-gradient(135deg, var(--violet), var(--pink));
}

/* ---------- results ---------- */
.section-title {
  font-size: 1.8rem; font-weight: 800; color: var(--ink); margin: 1.6rem 0 1rem;
  animation: fadeUp .6s ease both;
}
.score-wrap { display: flex; flex-direction: column; align-items: center; animation: fadeUp .7s ease both; }
.score-ring { position: relative; width: 190px; height: 190px; }
.score-ring svg { transform: rotate(-90deg); }
.score-ring .track { stroke: #eee8ff; }
.score-ring .bar {
  stroke-linecap: round; stroke-dasharray: var(--circ); stroke-dashoffset: var(--offset);
  animation: ring 1.8s cubic-bezier(.22,1,.36,1) both;
}
.score-ring .val {
  position: absolute; inset: 0; display: grid; place-items: center;
  font-size: 2.6rem; font-weight: 800; color: var(--ink);
}
.score-ring .val span { counter-reset: num var(--num); animation: count 1.8s cubic-bezier(.22,1,.36,1) both; }
.score-ring .val span::before { content: counter(num) "%"; }
.verdict {
  margin-top: .8rem; padding: .4rem 1.1rem; border-radius: 999px; font-weight: 700;
  font-size: .95rem; animation: pop .6s ease .9s both;
}
.role { color: var(--muted); font-size: .9rem; margin-top: .4rem; text-align: center; }

.stat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }
.stat {
  border-radius: 18px; padding: 1.1rem 1.2rem; animation: fadeUp .6s ease both;
  border: 1px solid rgba(255,255,255,.8); box-shadow: 0 8px 24px rgba(45,42,74,.06);
  transition: transform .25s ease;
}
.stat:hover { transform: translateY(-4px); }
.stat:nth-child(2){animation-delay:.1s} .stat:nth-child(3){animation-delay:.2s}
.stat .k { font-size: .8rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }
.stat .v { font-size: 1.9rem; font-weight: 800; color: var(--ink); }
.stat .s { font-size: .8rem; color: var(--muted); }

.bd-row { margin: .75rem 0; animation: fadeUp .5s ease both; }
.bd-head { display: flex; justify-content: space-between; font-size: .9rem; color: var(--ink); font-weight: 500; }
.bd-track { height: 12px; background: #efeaff; border-radius: 999px; overflow: hidden; margin-top: .35rem; }
.bd-fill {
  height: 100%; border-radius: 999px; animation: grow 1.4s cubic-bezier(.22,1,.36,1) both;
  background: linear-gradient(90deg, var(--violet), var(--pink));
}

/* chips */
.chip-group { margin-bottom: 1.2rem; }
.chip-label { font-weight: 700; font-size: .95rem; margin-bottom: .5rem; color: var(--ink); }
.chips { display: flex; flex-wrap: wrap; gap: .45rem; }
.chip {
  padding: .35rem .85rem; border-radius: 999px; font-size: .85rem; font-weight: 500;
  animation: pop .45s ease both; transition: transform .2s ease;
}
.chip:hover { transform: translateY(-2px) scale(1.05); }
.chip.good { background: #dcfbef; color: #0f8a65; border: 1px solid #b4f0da; }
.chip.bad  { background: #ffe4ee; color: #c0386b; border: 1px solid #ffc6da; }
.chip.warn { background: #fff1e0; color: #b8661a; border: 1px solid #ffdcb3; }
.chip.info { background: #ece6ff; color: #5b3fd6; border: 1px solid #d9ccff; }
.empty { color: var(--muted); font-style: italic; font-size: .9rem; }

/* list items */
.item {
  background: rgba(255,255,255,.8); border: 1px solid var(--border); border-left: 4px solid var(--violet);
  border-radius: 14px; padding: .75rem 1rem; margin-bottom: .6rem; font-size: .92rem;
  color: var(--ink); animation: fadeUp .5s ease both; transition: transform .2s ease;
}
.item:hover { transform: translateX(4px); }
.item.mint { border-left-color: var(--mint); } .item.pink { border-left-color: var(--pink); }
.item.sky { border-left-color: var(--sky); } .item.peach { border-left-color: var(--peach); }
.item .meta { color: var(--muted); font-size: .82rem; }
.note {
  background: linear-gradient(135deg, #f1ecff, #e9f8ff); border-radius: 16px; padding: 1rem 1.2rem;
  color: var(--ink); margin-bottom: 1rem; border: 1px solid var(--border); animation: fadeUp .5s ease both;
}
.h4 { font-weight: 700; font-size: 1.05rem; margin: 1.1rem 0 .55rem; color: var(--ink); }

/* tabs */
[data-baseweb="tab-list"] {
  gap: .4rem; background: rgba(255,255,255,.6); padding: .35rem; border-radius: 16px;
  border: 1px solid var(--border);
}
[data-baseweb="tab"] {
  border-radius: 12px !important; padding: .5rem 1rem !important; transition: all .25s ease;
}
[data-baseweb="tab"][aria-selected="true"] {
  background: linear-gradient(90deg, #7c5cff, #ff7eb6) !important; color: #fff !important;
}
[data-baseweb="tab"][aria-selected="true"] p { color: #fff !important; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }
[data-baseweb="tab-panel"] { animation: fadeUp .45s ease both; padding-top: 1rem; }

[data-testid="stExpander"] details { border-radius: 16px !important; border: 1px solid var(--border) !important; background: rgba(255,255,255,.6); }
[data-testid="stStatusWidget"], [data-testid="stExpander"] { border-radius: 16px; }

@media (max-width: 800px) { .stat-grid { grid-template-columns: 1fr; } .hero h1 { font-size: 2.2rem; } }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


def render(markup: str) -> None:
    """Render HTML; strip indentation so Markdown never treats it as a code block."""
    st.markdown("".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


def chips(items, kind: str, empty: str = "None") -> str:
    if not items:
        return f'<div class="empty">{esc(empty)}</div>'
    return '<div class="chips">' + "".join(
        f'<span class="chip {kind}" style="animation-delay:{i * 0.04:.2f}s">{esc(s)}</span>'
        for i, s in enumerate(items)) + "</div>"


def items(lines, color: str = "") -> str:
    if not lines:
        return '<div class="empty">Nothing to show.</div>'
    return "".join(f'<div class="item {color}" style="animation-delay:{i * 0.06:.2f}s">{ln}</div>'
                   for i, ln in enumerate(lines))


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    render('<div class="card-title">⚙️ Settings</div>')
    key = st.text_input("Groq API key", value=os.getenv("GROQ_API_KEY", ""), type="password",
                        help="Read from .env if set. Get one at console.groq.com")
    if key:
        os.environ["GROQ_API_KEY"] = key
    st.markdown("---")
    render('<div class="card-title">🧭 Workflow (LangGraph)</div>')
    steps = ["Extract PDF text", "Analyze resume", "Analyze JD", "Compare skills",
             "Calculate match %", "Recommendations"]
    render('<ul class="steps">' + "".join(
        f'<li style="animation-delay:{i * 0.08:.2f}s"><span class="n">{i + 1}</span>{s}</li>'
        for i, s in enumerate(steps)) + "</ul>")

from graph import NODE_LABELS, build_graph  # noqa: E402  (import after env is set)


@st.cache_resource
def get_graph():
    return build_graph()


# ---------------------------------------------------------------- hero
render("""
<div class="hero">
  <div class="badge">✨ AI-powered career insights</div>
  <h1><span class="icon">📄</span> AI Resume Analyzer</h1>
  <p>Upload your resume, paste a job description, and get a match score with tailored advice.</p>
  <div class="pills"><span>🎯 Match score</span><span>🧩 Skill gaps</span>
  <span>✍️ Resume tips</span><span>🎤 Interview prep</span></div>
</div>
""")

# ---------------------------------------------------------------- inputs
col1, col2 = st.columns(2, gap="large")
with col1:
    with st.container(border=True):
        render('<div class="card-title">📎 Your resume</div><div class="card-sub">PDF format works best</div>')
        resume_file = st.file_uploader("Upload resume (PDF)", type=["pdf"], label_visibility="collapsed")
        if resume_file:
            render(f'<div class="chips"><span class="chip good">✓ {esc(resume_file.name)}</span></div>')
with col2:
    with st.container(border=True):
        render('<div class="card-title">💼 Job description</div><div class="card-sub">Paste the full posting</div>')
        jd_text = st.text_area("Job description", height=180, label_visibility="collapsed",
                               placeholder="Paste the full job description here...")

st.write("")
if st.button("🚀  Analyze my resume", type="primary", use_container_width=True):
    if not resume_file:
        st.error("Please upload a resume PDF.")
    elif len(jd_text.strip()) < 50:
        st.error("Please paste a fuller job description (at least 50 characters).")
    elif not os.getenv("GROQ_API_KEY"):
        st.error("Please provide a Groq API key in the sidebar or .env file.")
    else:
        state = {"pdf_bytes": resume_file.getvalue(), "job_description": jd_text}
        try:
            with st.status("✨ Running analysis...", expanded=True) as status:
                for update in get_graph().stream(state, stream_mode="updates"):
                    for node, output in update.items():
                        state.update(output or {})
                        st.write(f"✅ {NODE_LABELS.get(node, node)}")
                status.update(label="🎉 Analysis complete", state="complete", expanded=False)
            st.session_state["result"] = state
            st.balloons()
        except Exception as exc:  # show any node failure to the user
            st.error(f"Analysis failed: {exc}")

# ---------------------------------------------------------------- dashboard
result = st.session_state.get("result")
if result:
    resume, jd, recs = result["resume_info"], result["jd_info"], result.get("recommendations", {})
    pct = result["match_percentage"]

    render('<div class="section-title">📊 Your results</div>')

    if pct >= 75:
        verdict, vstyle, color = "Strong match", "background:#dcfbef;color:#0f8a65", "#3ddbb0"
    elif pct >= 50:
        verdict, vstyle, color = "Moderate match", "background:#fff1e0;color:#b8661a", "#ffb38a"
    else:
        verdict, vstyle, color = "Weak match", "background:#ffe4ee;color:#c0386b", "#ff7eb6"

    circ = 2 * 3.14159 * 80
    offset = circ * (1 - min(max(pct, 0), 100) / 100)

    left, right = st.columns([1, 2], gap="large")
    with left:
        with st.container(border=True):
            render(f"""
<div class="score-wrap">
  <div class="score-ring" style="--circ:{circ:.2f};--offset:{offset:.2f}">
    <svg width="190" height="190" viewBox="0 0 190 190">
      <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#7c5cff"/><stop offset="100%" stop-color="{color}"/>
      </linearGradient></defs>
      <circle class="track" cx="95" cy="95" r="80" fill="none" stroke-width="16"/>
      <circle class="bar" cx="95" cy="95" r="80" fill="none" stroke="url(#g)" stroke-width="16"/>
    </svg>
    <div class="val"><span style="--target:{int(round(pct))}"></span></div>
  </div>
  <div class="verdict" style="{vstyle}">{verdict}</div>
  <div class="role">for <b>{esc(jd.get('job_title') or 'this role')}</b></div>
</div>
""")
    with right:
        req_total = len(jd.get("required_skills") or [])
        pref_total = len(jd.get("preferred_skills") or [])
        render(f"""
<div class="stat-grid">
  <div class="stat" style="background:linear-gradient(135deg,#ece6ff,#f8f5ff)">
    <div class="k">Required skills</div>
    <div class="v">{len(result['matched_required'])}/{req_total}</div><div class="s">matched</div></div>
  <div class="stat" style="background:linear-gradient(135deg,#dcfbef,#f2fffa)">
    <div class="k">Preferred skills</div>
    <div class="v">{len(result['matched_preferred'])}/{pref_total}</div><div class="s">matched</div></div>
  <div class="stat" style="background:linear-gradient(135deg,#ffe9dc,#fff7f2)">
    <div class="k">Experience</div>
    <div class="v">{esc(resume.get('total_experience_years', 0))} yrs</div>
    <div class="s">needs {esc(jd.get('min_experience_years', 0))} yrs</div></div>
</div>
""")
        st.write("")
        with st.container(border=True):
            render('<div class="card-title">🔍 Score breakdown</div>')
            rows = []
            for i, (label, value) in enumerate(result["score_breakdown"].items()):
                weight = float(label.split("(")[1].rstrip("%)"))
                frac = min(value / weight, 1.0) if weight else 0
                rows.append(
                    f'<div class="bd-row" style="animation-delay:{i * 0.1:.1f}s">'
                    f'<div class="bd-head"><span>{esc(label)}</span><span><b>{value}</b> / {weight:g}</span></div>'
                    f'<div class="bd-track"><div class="bd-fill" style="width:{frac * 100:.1f}%;'
                    f'animation-delay:{0.3 + i * 0.15:.2f}s"></div></div></div>')
            render("".join(rows))

    st.write("")
    tab_skills, tab_cand, tab_jd, tab_recs = st.tabs(
        ["🧩 Skill match", "👤 Candidate profile", "📋 Job requirements", "💡 Recommendations"])

    with tab_skills:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            with st.container(border=True):
                render('<div class="chip-group"><div class="chip-label">✅ Matched required</div>'
                       + chips(result["matched_required"], "good") + "</div>"
                       + '<div class="chip-group"><div class="chip-label">✅ Matched preferred</div>'
                       + chips(result["matched_preferred"], "good") + "</div>")
        with c2:
            with st.container(border=True):
                render('<div class="chip-group"><div class="chip-label">❌ Missing required</div>'
                       + chips(result["missing_required"], "bad", "None 🎉") + "</div>"
                       + '<div class="chip-group"><div class="chip-label">⚠️ Missing preferred</div>'
                       + chips(result["missing_preferred"], "warn", "None 🎉") + "</div>")

    with tab_cand:
        with st.container(border=True):
            contact = " · ".join(esc(x) for x in [resume.get("email"), resume.get("phone")] if x)
            out = (f'<div class="card-title" style="font-size:1.5rem">{esc(resume.get("name") or "Candidate")}</div>'
                   f'<div class="card-sub">{contact}</div>')
            if resume.get("summary"):
                out += f'<div class="note">{esc(resume["summary"])}</div>'
            out += '<div class="h4">🛠️ Skills</div>' + chips(resume.get("skills"), "info", "—")
            out += '<div class="h4">🎓 Education</div>' + items(
                [f"<b>{esc(e.get('degree', ''))}</b><div class='meta'>{esc(e.get('institution', ''))} "
                 f"{esc(e.get('year', ''))}</div>" for e in resume.get("education") or []], "sky")
            exp = []
            for e in resume.get("experience") or []:
                hl = "".join(f"<li>{esc(h)}</li>" for h in e.get("highlights") or [])
                exp.append(f"<b>{esc(e.get('title', ''))}</b> at {esc(e.get('company', ''))}"
                           f"<div class='meta'>{esc(e.get('duration', ''))}</div>"
                           + (f"<ul style='margin:.4rem 0 0'>{hl}</ul>" if hl else ""))
            out += '<div class="h4">💼 Experience</div>' + items(exp)
            proj = []
            for p in resume.get("projects") or []:
                tech = p.get("technologies") or []
                proj.append(f"<b>{esc(p.get('name', ''))}</b><div>{esc(p.get('description', ''))}</div>"
                            + (f"<div style='margin-top:.4rem'>{chips(tech, 'info')}</div>" if tech else ""))
            out += '<div class="h4">🚀 Projects</div>' + items(proj, "pink")
            out += '<div class="h4">🏅 Certifications</div>' + items(
                [esc(c) for c in resume.get("certifications") or []], "mint")
            render(out)
        with st.expander("Raw extracted text"):
            st.text(result["resume_text"])

    with tab_jd:
        with st.container(border=True):
            out = f'<div class="card-title" style="font-size:1.5rem">{esc(jd.get("job_title", ""))}</div>'
            out += (f'<div class="card-sub">🕒 Minimum experience: <b>{esc(jd.get("min_experience_years", 0))} years</b>'
                    f' &nbsp;·&nbsp; 🎓 Education: <b>{esc(jd.get("required_education") or "—")}</b></div>')
            out += '<div class="h4">⭐ Required skills</div>' + chips(jd.get("required_skills"), "info", "—")
            out += '<div class="h4">➕ Preferred skills</div>' + chips(jd.get("preferred_skills"), "warn", "—")
            out += '<div class="h4">📌 Qualifications</div>' + items(
                [esc(q) for q in jd.get("qualifications") or []], "sky")
            out += '<div class="h4">🧭 Responsibilities</div>' + items(
                [esc(r) for r in jd.get("responsibilities") or []], "peach")
            render(out)

    with tab_recs:
        with st.container(border=True):
            out = ""
            if recs.get("overall_assessment"):
                out += f'<div class="note">🧠 {esc(recs["overall_assessment"])}</div>'
            out += '<div class="h4">💪 Strengths</div>' + items(
                [esc(s) for s in recs.get("strengths") or []], "mint")
            out += '<div class="h4">📚 How to close skill gaps</div>' + items(
                [f"<b>{esc(r.get('skill', ''))}</b><div class='meta'>{esc(r.get('how_to_acquire', ''))}</div>"
                 for r in recs.get("missing_skill_recommendations") or []], "pink")
            out += '<div class="h4">✍️ Resume improvements</div>' + items(
                [esc(r) for r in recs.get("resume_improvements") or []])
            out += '<div class="h4">🎤 Interview tips</div>' + items(
                [esc(t) for t in recs.get("interview_tips") or []], "sky")
            render(out)
