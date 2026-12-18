"""LangGraph workflow: simple sequential nodes.

extract_text -> analyze_resume -> analyze_jd -> compare_skills -> calculate_score -> recommend -> END
"""
import io
import json
import re
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph
from pypdf import PdfReader

from llm import call_llm_json
from prompts import JD_SYSTEM, RECOMMEND_SYSTEM, RESUME_SYSTEM


class ResumeState(TypedDict, total=False):
    # inputs
    pdf_bytes: bytes
    job_description: str
    # outputs
    resume_text: str
    resume_info: dict[str, Any]
    jd_info: dict[str, Any]
    matched_required: list[str]
    missing_required: list[str]
    matched_preferred: list[str]
    missing_preferred: list[str]
    score_breakdown: dict[str, float]
    match_percentage: float
    recommendations: dict[str, Any]


# ---------------------------------------------------------------- helpers

# Common aliases so "JS" matches "JavaScript", etc.
ALIASES = {
    "js": "javascript", "ts": "typescript", "py": "python",
    "ml": "machine learning", "dl": "deep learning", "ai": "artificial intelligence",
    "nlp": "natural language processing", "cv": "computer vision",
    "k8s": "kubernetes", "gcp": "google cloud", "aws": "amazon web services",
    "postgres": "postgresql", "mongo": "mongodb", "sklearn": "scikit-learn",
    "reactjs": "react", "react.js": "react", "nodejs": "node", "node.js": "node",
    "llms": "llm", "large language models": "llm", "rest api": "rest apis",
    "restful apis": "rest apis", "genai": "generative ai", "gen ai": "generative ai",
}

DEGREE_LEVELS = {"phd": 4, "doctor": 4, "master": 3, "m.tech": 3, "mtech": 3, "msc": 3,
                 "m.s": 3, "mba": 3, "mca": 3, "bachelor": 2, "b.tech": 2, "btech": 2,
                 "b.e": 2, "bsc": 2, "b.s": 2, "bca": 2, "diploma": 1}


def normalize(skill: str) -> str:
    s = skill.lower().strip()
    s = re.sub(r"[^a-z0-9+#.\- ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" .-")
    return ALIASES.get(s, s)


def skill_matches(jd_skill: str, resume_skills: set[str], resume_text: str) -> bool:
    target = normalize(jd_skill)
    if not target:
        return False
    if target in resume_skills:
        return True
    # partial match: "python" vs "python 3", "docker" vs "docker compose"
    for rs in resume_skills:
        if len(target) > 2 and len(rs) > 2 and (target in rs.split() or rs in target.split()
                                                 or target == rs.replace(" ", "")):
            return True
    # fallback: whole-word search in raw resume text
    pattern = r"(?<![a-z0-9])" + re.escape(target) + r"(?![a-z0-9])"
    return re.search(pattern, resume_text.lower()) is not None


def degree_level(text: str) -> int:
    t = text.lower()
    return max((lvl for key, lvl in DEGREE_LEVELS.items() if key in t), default=0)


def ratio(matched: list, total: list) -> float:
    return len(matched) / len(total) if total else 1.0


# ---------------------------------------------------------------- nodes

def extract_text_node(state: ResumeState) -> ResumeState:
    reader = PdfReader(io.BytesIO(state["pdf_bytes"]))
    text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    if not text:
        raise ValueError("No text could be extracted. The PDF may be a scanned image.")
    return {"resume_text": text}


def analyze_resume_node(state: ResumeState) -> ResumeState:
    info = call_llm_json(RESUME_SYSTEM, f"RESUME TEXT:\n{state['resume_text'][:15000]}")
    return {"resume_info": info}


def analyze_jd_node(state: ResumeState) -> ResumeState:
    info = call_llm_json(JD_SYSTEM, f"JOB DESCRIPTION:\n{state['job_description'][:10000]}")
    return {"jd_info": info}


def compare_skills_node(state: ResumeState) -> ResumeState:
    resume_skills = {normalize(s) for s in state["resume_info"].get("skills", []) if s}
    text = state["resume_text"]
    jd = state["jd_info"]

    def split(skills):
        matched, missing = [], []
        for s in dict.fromkeys(skills or []):  # dedupe, keep order
            (matched if skill_matches(s, resume_skills, text) else missing).append(s)
        return matched, missing

    mr, xr = split(jd.get("required_skills"))
    mp, xp = split(jd.get("preferred_skills"))
    return {"matched_required": mr, "missing_required": xr,
            "matched_preferred": mp, "missing_preferred": xp}


def calculate_score_node(state: ResumeState) -> ResumeState:
    """Weighted score in pure Python: required 50, preferred 20, experience 20, education 10."""
    resume, jd = state["resume_info"], state["jd_info"]

    required = ratio(state["matched_required"], state["jd_info"].get("required_skills") or [])
    preferred = ratio(state["matched_preferred"], state["jd_info"].get("preferred_skills") or [])

    try:
        need_years = float(jd.get("min_experience_years") or 0)
        have_years = float(resume.get("total_experience_years") or 0)
    except (TypeError, ValueError):
        need_years, have_years = 0.0, 0.0
    experience = 1.0 if need_years <= 0 else min(have_years / need_years, 1.0)

    need_deg = degree_level(jd.get("required_education", "") + " " + " ".join(jd.get("qualifications") or []))
    have_deg = max((degree_level(e.get("degree", "")) for e in resume.get("education") or []
                    if isinstance(e, dict)), default=0)
    education = 1.0 if need_deg == 0 else min(have_deg / need_deg, 1.0)

    breakdown = {
        "Required skills (50%)": round(required * 50, 1),
        "Preferred skills (20%)": round(preferred * 20, 1),
        "Experience (20%)": round(experience * 20, 1),
        "Education (10%)": round(education * 10, 1),
    }
    return {"score_breakdown": breakdown, "match_percentage": round(sum(breakdown.values()), 1)}


def recommend_node(state: ResumeState) -> ResumeState:
    payload = {
        "candidate": state["resume_info"],
        "job": state["jd_info"],
        "match_percentage": state["match_percentage"],
        "matched_required_skills": state["matched_required"],
        "missing_required_skills": state["missing_required"],
        "missing_preferred_skills": state["missing_preferred"],
    }
    recs = call_llm_json(RECOMMEND_SYSTEM, json.dumps(payload, indent=2), temperature=0.4)
    return {"recommendations": recs}


# ---------------------------------------------------------------- graph

def build_graph():
    g = StateGraph(ResumeState)
    g.add_node("extract_text", extract_text_node)
    g.add_node("analyze_resume", analyze_resume_node)
    g.add_node("analyze_jd", analyze_jd_node)
    g.add_node("compare_skills", compare_skills_node)
    g.add_node("calculate_score", calculate_score_node)
    g.add_node("recommend", recommend_node)

    g.add_edge(START, "extract_text")
    g.add_edge("extract_text", "analyze_resume")
    g.add_edge("analyze_resume", "analyze_jd")
    g.add_edge("analyze_jd", "compare_skills")
    g.add_edge("compare_skills", "calculate_score")
    g.add_edge("calculate_score", "recommend")
    g.add_edge("recommend", END)
    return g.compile()


NODE_LABELS = {
    "extract_text": "Extracting text from PDF",
    "analyze_resume": "Analyzing resume with LLM",
    "analyze_jd": "Analyzing job description with LLM",
    "compare_skills": "Comparing skills",
    "calculate_score": "Calculating match percentage",
    "recommend": "Generating recommendations",
}
