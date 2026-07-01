"""Validate confidence scoring across test inputs with simulated and live LLM scores."""

from detection.stylometric_signal import analyze_stylometric_signal
from labels.transparency import generate_transparency_label
from scoring.confidence import compute_confidence

TEST_INPUTS = {
    "clearly_ai": (
        "Artificial intelligence represents a transformative paradigm shift in modern society. "
        "It is important to note that while the benefits of AI are numerous, it is equally "
        "essential to consider the ethical implications. Furthermore, stakeholders across "
        "various sectors must collaborate to ensure responsible deployment."
    ),
    "clearly_human": (
        "ok so i finally tried that new ramen place downtown and honestly? "
        "underwhelming. the broth was fine but they put WAY too much sodium in it and "
        "i was thirsty for like three hours after. my friend got the spicy version and "
        "said it was better. probably won't go back unless someone drags me there"
    ),
    "borderline_formal": (
        "The relationship between monetary policy and asset price inflation has been "
        "extensively studied in the literature. Central banks face a fundamental tension "
        "between their mandate for price stability and the unintended consequences of "
        "prolonged low interest rates on equity and real estate valuations."
    ),
    "borderline_edited_ai": (
        "I've been thinking a lot about remote work lately. There are genuine tradeoffs — "
        "flexibility and no commute on one side, isolation and blurred work-life boundaries "
        "on the other. Studies show productivity varies widely by individual and role type."
    ),
}

SIMULATED_LLM = {
    "clearly_ai": 0.95,
    "clearly_human": 0.12,
    "borderline_formal": 0.68,
    "borderline_edited_ai": 0.55,
}


def main():
    print("Confidence Scoring Validation\n" + "=" * 50)
    for name, text in TEST_INPUTS.items():
        stylo = analyze_stylometric_signal(text)["ai_likelihood"]
        llm = SIMULATED_LLM[name]
        result = compute_confidence(llm, stylo)
        label = generate_transparency_label(result["confidence"], result["attribution"])
        print(f"\n{name}:")
        print(f"  LLM score:          {llm}")
        print(f"  Stylometric score:  {stylo}")
        print(f"  Combined confidence:{result['confidence']}")
        print(f"  Attribution:        {result['attribution']}")
        print(f"  Label preview:      {label[:80]}...")


if __name__ == "__main__":
    main()
