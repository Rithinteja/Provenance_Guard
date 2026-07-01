"""Generate sample submissions and test data for README documentation."""

import json
import urllib.request

BASE = "http://localhost:5000"

SAMPLES = [
    {
        "name": "clearly_ai",
        "creator_id": "demo-user-1",
        "text": (
            "Artificial intelligence represents a transformative paradigm shift in modern society. "
            "It is important to note that while the benefits of AI are numerous, it is equally "
            "essential to consider the ethical implications. Furthermore, stakeholders across "
            "various sectors must collaborate to ensure responsible deployment."
        ),
    },
    {
        "name": "clearly_human",
        "creator_id": "demo-user-2",
        "text": (
            "ok so i finally tried that new ramen place downtown and honestly? "
            "underwhelming. the broth was fine but they put WAY too much sodium in it and "
            "i was thirsty for like three hours after. my friend got the spicy version and "
            "said it was better. probably won't go back unless someone drags me there"
        ),
    },
    {
        "name": "borderline_formal",
        "creator_id": "demo-user-3",
        "text": (
            "The relationship between monetary policy and asset price inflation has been "
            "extensively studied in the literature. Central banks face a fundamental tension "
            "between their mandate for price stability and the unintended consequences of "
            "prolonged low interest rates on equity and real estate valuations."
        ),
    },
]


def post_json(path, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def get_json(path):
    with urllib.request.urlopen(path) as resp:
        return json.loads(resp.read().decode())


def main():
    results = []
    content_ids = []

    for sample in SAMPLES:
        resp = post_json(f"{BASE}/submit", {
            "text": sample["text"],
            "creator_id": sample["creator_id"],
        })
        results.append({"name": sample["name"], **resp})
        content_ids.append(resp["content_id"])
        print(f"\n=== {sample['name']} ===")
        print(json.dumps(resp, indent=2))

    if content_ids:
        appeal_resp = post_json(f"{BASE}/appeal", {
            "content_id": content_ids[0],
            "creator_reasoning": (
                "I wrote this myself from personal experience. I am a non-native English "
                "speaker and my writing style may appear more formal than typical."
            ),
        })
        print("\n=== APPEAL ===")
        print(json.dumps(appeal_resp, indent=2))

    log = get_json(f"{BASE}/log")
    print("\n=== AUDIT LOG ===")
    print(json.dumps(log, indent=2))

    with open("test_results.json", "w") as f:
        json.dump({"submissions": results, "log": log}, f, indent=2)


if __name__ == "__main__":
    main()
