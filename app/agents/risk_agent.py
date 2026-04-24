def analyze_risk(vision_result: dict, llm_result: dict):
    score = 0.0
    reasons = []

    detected_objects = vision_result.get("detected_objects", [])
    labels = [obj.get("label", "").lower() for obj in detected_objects]

    text = llm_result.get("input", "").lower()

    # -----------------------------
    # 1. Object-based signals
    # -----------------------------
    if "person" in labels:
        score += 0.2
        reasons.append("Human detected")

    if "car" in labels or "vehicle" in labels:
        score += 0.2
        reasons.append("Vehicle detected")

    # Sports / harmless context (reduce risk)
    if "sports ball" in labels or "tennis racket" in labels:
        score -= 0.25
        reasons.append("Sports context detected (likely safe)")

    # -----------------------------
    # 2. Text-based signals
    # -----------------------------
    suspicious_keywords = [
        "suspicious",
        "threat",
        "danger",
        "weapon",
        "unauthorized",
        "intrusion",
        "attack",
    ]

    for word in suspicious_keywords:
        if word in text:
            score += 0.3
            reasons.append(f"Keyword detected: {word}")

    # -----------------------------
    # 3. Combined logic (context awareness)
    # -----------------------------
    if "person" in labels and ("car" in labels or "vehicle" in labels):
        score += 0.2
        reasons.append("Person + vehicle combination")

    # If only harmless objects → reduce risk
    if set(labels).issubset({"sports ball", "tennis racket"}):
        score = 0.0
        reasons.append("Only sports-related objects detected")

    # -----------------------------
    # 4. Normalize score
    # -----------------------------
    score = max(0.0, min(score, 1.0))

    if score < 0.3:
        level = "LOW"
    elif score < 0.7:
        level = "MEDIUM"
    else:
        level = "HIGH"

    return {
        "agent": "Risk Agent",
        "risk_score": round(score, 2),
        "risk_level": level,
        "reasons": reasons or ["No significant risk indicators"],
    }