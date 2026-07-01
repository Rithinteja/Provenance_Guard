"""Test rate limiting by sending 12 rapid requests."""

import json
import urllib.request
import urllib.error

BASE = "http://localhost:5000/submit"
PAYLOAD = json.dumps({
    "text": "This is a test submission for rate limit testing purposes only.",
    "creator_id": "ratelimit-test",
}).encode()


def main():
    codes = []
    for i in range(12):
        req = urllib.request.Request(
            BASE,
            data=PAYLOAD,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                codes.append(resp.status)
        except urllib.error.HTTPError as e:
            codes.append(e.code)

    print("Rate limit test — HTTP status codes for 12 rapid requests:")
    print(codes)
    print(f"\n200 responses: {codes.count(200)}")
    print(f"429 responses: {codes.count(429)}")


if __name__ == "__main__":
    main()
