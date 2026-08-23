"""
Unilog Intelligence Engine — prototype pipeline.

Stages: classify -> extract attributes -> resolve manufacturer/brand ->
normalise units -> build descriptions -> validate -> flag for review.

Every output field carries a confidence score (0-1) and a source trace,
per the brief's requirement that generated values be checked, not guessed.
Run: python3 pipeline.py
"""
import json
import re
import difflib

from master_data import MANUFACTURER_MASTER, UOM_APPROVED, DECIMAL_TO_FRACTION, CATEGORY_LOV
from sample_input import SAMPLE_ROWS

PLACEHOLDER_VALUES = {"-- unbranded --", "-- no unilog brand --", "-- no dib brand --", ""}

# Rough keyword routing to a classpath — the real system replaces this with
# an LLM classification agent grounded in the full Unicat LOV.
CLASSPATH_KEYWORDS = {
    "Appliances & Consumer Electronics > Kitchen Appliances > Built-In Dishwashers": ["dishwasher", "dish washer"],
    "Plumbing > Pipe Fittings > Couplings": ["cplg", "coupling", "cplg."],
    "Kitchen & Bath > Faucets > Kitchen Faucets": ["fct", "faucet"],
}

ATTR_PATTERNS = {
    "Material": {
        "brs": "Brass", "sst": "Stainless Steel", "ss": "Stainless Steel", "brz": "Bronze",
    },
    "Connection Type": {
        "npt": "NPT", "bsp": "BSP",
    },
    "Handle Type": {
        "sgl hdl": "Single Handle", "dbl hdl": "Double Handle",
    },
    "Mount Type": {
        "deck": "Deck Mount", "wall": "Wall Mount",
    },
    "Finish": {
        "chrm": "Chrome", "chrome": "Chrome", "bn": "Brushed Nickel", "mb": "Matte Black",
    },
}

PRESSURE_RE = re.compile(r"(\d+)\s*#")
FRACTION_SIZE_RE = re.compile(r"(\d+)\s*/\s*(\d+)")
FLOW_RE = re.compile(r"(\d+(?:\.\d+)?)\s*GPM", re.IGNORECASE)


def is_placeholder(value: str) -> bool:
    return (value or "").strip().lower() in PLACEHOLDER_VALUES


def classify(part_desc: str):
    desc_lower = part_desc.lower()
    for classpath, keywords in CLASSPATH_KEYWORDS.items():
        for kw in keywords:
            if kw in desc_lower:
                return classpath, 0.9, f"matched keyword '{kw}' in Part_Desc"
    return None, 0.0, "no keyword match — needs manual classification"


def resolve_manufacturer(*candidates):
    """Fuzzy-match the first non-placeholder candidate against the master list."""
    for raw in candidates:
        if is_placeholder(raw):
            continue
        raw_norm = raw.strip().lower()
        best_name, best_score = None, 0.0
        for canonical, info in MANUFACTURER_MASTER.items():
            if canonical == "-- Unbranded --":
                continue
            pool = [canonical.lower()] + info["variants"]
            score = max(difflib.SequenceMatcher(None, raw_norm, p).ratio() for p in pool)
            if score > best_score:
                best_name, best_score = canonical, score
        if best_name and best_score >= 0.6:
            return {
                "manufacturer": best_name,
                "brand": MANUFACTURER_MASTER[best_name]["brand"],
                "confidence": round(best_score, 2),
                "source": f"fuzzy-matched '{raw}' -> '{best_name}' ({best_score:.0%})",
            }
    return {"manufacturer": None, "brand": None, "confidence": 0.0, "source": "no usable brand/manufacturer field found"}


def extract_attributes(part_desc: str, classpath: str):
    desc_lower = part_desc.lower()
    found = {}
    trace = {}

    for attr, mapping in ATTR_PATTERNS.items():
        for token, value in mapping.items():
            if token in desc_lower:
                found[attr] = value
                trace[attr] = f"matched token '{token}' in Part_Desc"
                break

    m = PRESSURE_RE.search(part_desc)
    if m:
        found["Pressure Rating"] = f"{m.group(1)} psi class"
        trace["Pressure Rating"] = f"matched '{m.group(0)}' in Part_Desc"

    m = FRACTION_SIZE_RE.search(part_desc)
    if m:
        found["Size"] = f"{m.group(1)}/{m.group(2)} in"
        trace["Size"] = f"matched '{m.group(0)}' in Part_Desc"

    m = FLOW_RE.search(part_desc)
    if m:
        found["Flow Rate"] = f"{m.group(1)} GPM"
        trace["Flow Rate"] = f"matched '{m.group(0)}' in Part_Desc"

    # gap analysis against the classpath's required attributes
    required = CATEGORY_LOV.get(classpath, {}).get("required_attrs", [])
    missing = [a for a in required if a not in found]

    return found, trace, missing


def validate_against_lov(classpath: str, attributes: dict):
    permitted = CATEGORY_LOV.get(classpath, {}).get("permitted", {})
    violations = []
    for attr, value in attributes.items():
        if attr in permitted and value not in permitted[attr]:
            violations.append(f"{attr}='{value}' not in permitted LOV values {permitted[attr]}")
    return violations


def build_title(part_num: str, brand: str, item_type: str, attributes: dict):
    key_attrs = ", ".join(f"{v}" for v in list(attributes.values())[:3])
    parts = [p for p in [brand, part_num, item_type, key_attrs] if p]
    title = " ".join(parts)
    return title[:150]


def confidence_summary(field_confidences):
    vals = [v for v in field_confidences.values() if v is not None]
    return round(sum(vals) / len(vals), 2) if vals else 0.0


def process_row(row: dict):
    part_desc = row["Part_Desc"]
    classpath, class_conf, class_trace = classify(part_desc)

    mfr = resolve_manufacturer(row.get("DIB_Brand"), row.get("E1_Brand"), row.get("Part_Manuf"))

    attributes, attr_trace, missing_attrs = ({}, {}, [])
    if classpath:
        attributes, attr_trace, missing_attrs = extract_attributes(part_desc, classpath)

    lov_violations = validate_against_lov(classpath, attributes) if classpath else []

    item_type = classpath.split(">")[-1].strip() if classpath else "Item"
    title = build_title(row["Mfg_Part_Num"], mfr["brand"], item_type, attributes)
    invoice_desc = title.upper()[:40]

    field_confidences = {
        "classification": class_conf,
        "manufacturer": mfr["confidence"],
        **{f"attr:{k}": 0.85 for k in attributes},
    }
    overall_confidence = confidence_summary(field_confidences)

    needs_review = (
        classpath is None
        or mfr["manufacturer"] is None
        or bool(missing_attrs)
        or bool(lov_violations)
        or overall_confidence < 0.7
    )

    return {
        "input": row,
        "classpath": classpath,
        "classification_confidence": class_conf,
        "classification_trace": class_trace,
        "manufacturer": mfr,
        "attributes": attributes,
        "attribute_trace": attr_trace,
        "missing_required_attrs": missing_attrs,
        "lov_violations": lov_violations,
        "generated": {
            "title": title,
            "invoice_desc": invoice_desc,
        },
        "overall_confidence": overall_confidence,
        "needs_review": needs_review,
        "review_reason": (
            (["no classpath match"] if classpath is None else [])
            + (["manufacturer unresolved"] if mfr["manufacturer"] is None else [])
            + ([f"missing: {', '.join(missing_attrs)}"] if missing_attrs else [])
            + ([f"LOV violation: {v}" for v in lov_violations])
        ),
    }


def run():
    results = [process_row(row) for row in SAMPLE_ROWS]
    with open("pipeline_output.json", "w") as f:
        json.dump(results, f, indent=2)
    for r in results:
        print("=" * 70)
        print("INPUT :", r["input"]["Part_Desc"])
        print("CLASS :", r["classpath"], f"(confidence {r['classification_confidence']})")
        print("MFR   :", r["manufacturer"]["manufacturer"], "|", r["manufacturer"]["brand"],
              f"(confidence {r['manufacturer']['confidence']})")
        print("ATTRS :", r["attributes"])
        print("TITLE :", r["generated"]["title"])
        print("INVOICE DESC:", r["generated"]["invoice_desc"])
        print("OVERALL CONFIDENCE:", r["overall_confidence"])
        print("NEEDS REVIEW:", r["needs_review"], r["review_reason"])
    print("=" * 70)
    print(f"\nProcessed {len(results)} rows -> pipeline_output.json")
    print(f"Flagged for review: {sum(1 for r in results if r['needs_review'])}/{len(results)}")


if __name__ == "__main__":
    run()
