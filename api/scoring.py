# Deterministic scoring engine updated to handle PHQ-9, GAD-7 and IPAQ-short form.
from typing import Dict, Any, List

def safe_float(x, default=None):
    try:
        if x is None or x == "":
            return default
        return float(x)
    except Exception:
        return default

def clamp01(x):
    if x is None:
        return 0.0
    return max(0.0, min(100.0, x))

def score_phq9(responses: Dict[str, Any]) -> float:
    s = 0
    present = False
    for i in range(1, 10):
        v = safe_float(responses.get(f"phq9_q{i}"), 0)
        if v is not None:
            present = True
            s += max(0, min(3, v))
    if not present:
        return 75.0
    score = max(0.0, 100.0 - (s / 27.0) * 100.0)
    return score

def score_gad7(responses: Dict[str, Any]) -> float:
    s = 0
    present = False
    for i in range(1, 8):
        v = safe_float(responses.get(f"gad7_q{i}"), 0)
        if v is not None:
            present = True
            s += max(0, min(3, v))
    if not present:
        return 80.0
    score = max(0.0, 100.0 - (s / 21.0) * 100.0)
    return score

def score_ipaq(responses: Dict[str, Any]) -> float:
    vig_days = safe_float(responses.get("ipaq_vig_days"), 0) or 0
    vig_mins = safe_float(responses.get("ipaq_vig_mins"), 0) or 0
    mod_days = safe_float(responses.get("ipaq_mod_days"), 0) or 0
    mod_mins = safe_float(responses.get("ipaq_mod_mins"), 0) or 0
    walk_days = safe_float(responses.get("ipaq_walk_days"), 0) or 0
    walk_mins = safe_float(responses.get("ipaq_walk_mins"), 0) or 0
    total_met_min = (vig_days * vig_mins * 8.0) + (mod_days * mod_mins * 4.0) + (walk_days * walk_mins * 3.3)
    score = min(100.0, (total_met_min / 1000.0) * 100.0)
    return score

def compute_domain_scores(responses: Dict[str, Any]) -> Dict[str, float]:
    height = safe_float(responses.get("height_cm"))
    weight = safe_float(responses.get("weight_kg"))
    bmi_score = 50.0
    if height and weight:
        h_m = height / 100.0
        if h_m > 0:
            bmi = weight / (h_m * h_m)
            if 20 <= bmi <= 25:
                bmi_score = 100.0
            elif bmi < 20:
                bmi_score = max(0, 100 - (20 - bmi) * 5)
            else:
                bmi_score = max(0, 100 - (bmi - 25) * 5)
    chronic = responses.get("chronic_conditions", "").strip()
    chronic_penalty = 0 if chronic == "" else 20
    sleep = safe_float(responses.get("sleep_hours"))
    sleep_score = 100.0 if sleep and 7 <= sleep <= 9 else (50.0 if sleep else 30.0)
    physiological = clamp01((bmi_score * 0.5) + (sleep_score * 0.3) + ((100 - chronic_penalty) * 0.2))

    phq_score = score_phq9(responses)
    gad_score = score_gad7(responses)
    psychological = clamp01((phq_score * 0.6) + (gad_score * 0.4))

    diet = safe_float(responses.get("diet_quality"))
    diet_score = 50 if diet is None else (max(1, min(5, diet)) - 1) / 4 * 100
    alcohol = safe_float(responses.get("alcohol_weekly")) or 0.0
    alcohol_score = 100 if alcohol <= 7 else max(0, 100 - (alcohol - 7) * 5)
    smoke = (responses.get("smoke") or "").lower()
    smoke_score = 0 if "yes" in smoke else 100
    activity_score = score_ipaq(responses)
    lifestyle = clamp01((diet_score * 0.2) + (alcohol_score * 0.2) + (smoke_score * 0.15) + (activity_score * 0.45))

    social = 100.0 if (responses.get("social_support") or "").lower().startswith("y") else 40.0
    screen = safe_float(responses.get("screen_time_hours")) or 0.0
    screen_score = max(0, 100 - (screen * 5))
    routine = clamp01((social * 0.6) + (screen_score * 0.4))

    domains = {
        "physiological": round(physiological, 1),
        "psychological": round(psychological, 1),
        "lifestyle": round(lifestyle, 1),
        "routine": round(routine, 1)
    }
    return domains

def overall_score(domains: Dict[str, float]) -> float:
    w = {"physiological": 0.3, "psychological": 0.25, "lifestyle": 0.3, "routine": 0.15}
    s = 0.0
    for k, v in domains.items():
        s += v * w.get(k, 0)
    return round(s, 1)

def recommendations_from_domains(domains: Dict[str, float]) -> List[str]:
    recs = []
    if domains["physiological"] < 60:
        recs.append("Review physical health: consider consulting a primary care provider, review diet and activity.")
    if domains["psychological"] < 70:
        recs.append("Mental health: consider validated screening, talk to a mental health professional if symptoms persist.")
    if domains["lifestyle"] < 65:
        recs.append("Lifestyle: reduce alcohol and tobacco, increase moderate exercise and improve diet quality.")
    if domains["routine"] < 60:
        recs.append("Daily routine: increase social engagement and manage screen time; prioritize sleep hygiene.")
    if not recs:
        recs.append("Keep up the good work — maintain healthy habits and periodic check-ups.")
    return recs

def score_responses(responses: Dict[str, Any]) -> Dict[str, Any]:
    domains = compute_domain_scores(responses)
    overall = overall_score(domains)
    recs = recommendations_from_domains(domains)
    explanation = {k: f"{v}/100" for k, v in domains.items()}
    return {"domains": domains, "overall_score": overall, "recommendations": recs, "explanation": explanation, "model_version": "rule-v2"}
