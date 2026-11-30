"""Export emergency-number entries for documented local-source verification.

Usage: python3 ci/emergency_audit.py [output.csv]
The generated report is an audit queue, not proof that any number is correct.
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
import emergency_data

OUTPUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "reports", "emergency-number-review.csv")
SERVICES = {"g": "General emergency", "p": "Police", "a": "Ambulance", "f": "Fire"}


def rows():
    for iso, rec in emergency_data.build().items():
        for key, service in SERVICES.items():
            for number in rec.get(key, []):
                yield [iso, rec["r"], service, number, "Needs local official verification",
                       emergency_data.REFERENCE_URL, "", emergency_data.CHECKED]
        for key, number in rec.get("o", []):
            yield [iso, rec["r"], key, number, "Needs local official verification",
                   emergency_data.REFERENCE_URL, "", emergency_data.CHECKED]
        for item in rec.get("c", []):
            verified = bool(item.get("ok") and item.get("src"))
            yield [iso, rec["r"], "Crisis: " + (item.get("en") or item.get("fr") or "support line"),
                   item["num"], "Source checked" if verified else "Needs verification",
                   item.get("src") or emergency_data.REFERENCE_URL, "", emergency_data.CHECKED]


def main():
    os.makedirs(os.path.dirname(os.path.abspath(OUTPUT)), exist_ok=True)
    with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["ISO country code", "Region", "Service", "Number", "Status",
                         "Current reference URL", "Official local source URL (fill after checking)",
                         "Reference-list read date"])
        writer.writerows(rows())
    print("Wrote emergency-number review queue:", OUTPUT)


if __name__ == "__main__":
    main()
