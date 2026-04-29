"""Flask application for the Fake News Slayer UI."""

# pyright: reportMissingImports=false

from pathlib import Path

from flask import Flask, render_template, request, jsonify

from FakeNewsSlayer import load_model, predict_headline
from custom_signals import compute_text_signals, combine_signals
from source_reputation import domain_suspicion_score

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
MODEL_CACHE = None


def get_model():
    global MODEL_CACHE
    if MODEL_CACHE is None:
        MODEL_CACHE = load_model()
    return MODEL_CACHE


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    confidence = None
    article = ""
    breakdown = {}
    if request.method == "POST":
        if request.is_json:
            data = request.get_json()
            article = data.get("textInput", "")
            source = data.get("sourceInput", "")
        else:
            article = request.form.get("textInput", "")
            source = request.form.get("sourceInput", "")
        # model prediction and confidence
        prediction = predict_headline(article, get_model())
        model_label = prediction.get("label")
        model_conf = float(prediction.get("confidence", 0.0))

        # heuristic signals
        signals = compute_text_signals(article)
        raw_signals_score = combine_signals(signals)
        # Map [0, 1] to [0.5, 1.0] so clean text is neutral
        signals_score = 0.5 + (0.5 * raw_signals_score)

        # optional source URL reputation
        domain_score = domain_suspicion_score(source)

        # map model output into a 'suspicion' contribution (0..1)
        # model_label may be 'Fake' or 'Real' (case-insensitive); fall back to numeric prediction
        label = (model_label or "").lower()
        if "fake" in label:
            model_suspicion = model_conf
        elif "real" in label:
            model_suspicion = 1.0 - model_conf
        else:
            # fallback: use prediction int (legacy behavior)
            model_pred = int(prediction.get("prediction", 0))
            model_suspicion = model_conf if model_pred == 0 else (1.0 - model_conf)

        # weights (tunable)
        MODEL_WEIGHT = 0.6
        SIGNALS_WEIGHT = 0.3
        DOMAIN_WEIGHT = 0.1

        model_contribution = MODEL_WEIGHT * model_suspicion
        signals_contribution = SIGNALS_WEIGHT * signals_score
        domain_contribution = DOMAIN_WEIGHT * domain_score

        suspiciousness = model_contribution + signals_contribution + domain_contribution
        suspiciousness = max(0.0, min(1.0, suspiciousness))

        final_label = "The News is Fake" if suspiciousness >= 0.55 else "The News is Real"
        final_confidence = suspiciousness if suspiciousness >= 0.55 else (1.0 - suspiciousness)

        result = final_label
        confidence = final_confidence
        breakdown = {
            "model_label": model_label,
            "model_confidence": model_conf,
            "signals": signals,
            "signals_score": signals_score,
            "domain_score": domain_score,
            "model_contribution": model_contribution,
            "signals_contribution": signals_contribution,
            "domain_contribution": domain_contribution,
            "suspiciousness": suspiciousness,
            "weights": {
                "model": MODEL_WEIGHT,
                "signals": SIGNALS_WEIGHT,
                "domain": DOMAIN_WEIGHT,
            },
        }
        is_fake = suspiciousness >= 0.55
        confidence_pct = round(final_confidence * 100, 1)
        
        # Refined human-readable description
        desc = f"Our AI analyzed the <strong>linguistic style</strong> of this headline and is {confidence_pct}% confident it resembles {'deceptive clickbait' if is_fake else 'standard reporting'}."
        
        reasons = []
        if len(article.split()) < 5:
            reasons.append("the headline is very short, which makes stylistic analysis less certain")
            
        if raw_signals_score > 0.4:
            reasons.append("it contains highly sensationalized or clickbait patterns (like ALL CAPS or excessive punctuation)")
        elif raw_signals_score > 0.1:
            reasons.append("it uses some informal or non-standard phrasing")
            
        if source:
            if domain_score > 0.7:
                reasons.append("the source URL has a suspicious reputation")
            elif domain_score < 0.3:
                reasons.append("the source URL is recognized as highly credible")
                
        if reasons:
            desc += "<br><br><strong>Why?</strong> We " + " and ".join(reasons) + "."
        else:
            desc += "<br><br>The language used is calm, neutral, and structurally professional."
            
        desc += "<br><br><em>Note: This model detects <strong>stylistic deception</strong> (how it's said), not factual truth (what is said).</em>"
            
        breakdown["human_description"] = desc
        
        if request.is_json or request.headers.get("Accept") == "application/json":
            return jsonify({
                "result": final_label,
                "confidence": final_confidence,
                "breakdown": breakdown
            })

    return render_template("index.html", result=result, confidence=confidence, article=article, breakdown=breakdown)


if __name__ == "__main__":
    app.run(debug=True)
