#!/usr/bin/env python3
"""Calculate RRS and ECS; do not make fraud or credit decisions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RISK_WEIGHTS = {
    "counterparty": 15,
    "commercial_substance": 15,
    "delivery": 15,
    "payment_independence": 20,
    "financial_consistency": 10,
    "operating_capacity": 10,
    "related_party_governance": 10,
    "subsequent_events": 5,
}
EVIDENCE_WEIGHTS = {
    "financial_tax": 10,
    "contracts_orders": 10,
    "invoices": 5,
    "delivery": 15,
    "bank_flows": 20,
    "counterparty_verification": 15,
    "operating_data": 10,
    "subsequent_events": 10,
    "fieldwork": 5,
}


def validate_map(name: str, values: dict, weights: dict) -> list[str]:
    errors: list[str] = []
    missing = sorted(set(weights) - set(values))
    extra = sorted(set(values) - set(weights))
    if missing:
        errors.append(f"{name} missing fields: {', '.join(missing)}")
    if extra:
        errors.append(f"{name} unknown fields: {', '.join(extra)}")
    for key in weights:
        if key not in values:
            continue
        value = values[key]
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            errors.append(f"{name}.{key} must be numeric")
        elif not 0 <= float(value) <= 1:
            errors.append(f"{name}.{key} must be between 0 and 1")
    return errors


def band_rrs(score: float) -> str:
    if score < 20:
        return "低风险"
    if score < 40:
        return "一般关注"
    if score < 60:
        return "重点核查"
    if score < 80:
        return "高风险"
    return "极高风险"


def band_ecs(score: float) -> str:
    if score < 30:
        return "只能提示核查方向"
    if score < 50:
        return "可识别异常，不能形成明确结论"
    if score < 70:
        return "可形成阶段性风险判断"
    if score < 85:
        return "可开展收入调整和授信分析"
    return "可支持较完整专项核查结论"


def decision_zone(rrs: float, ecs: float) -> str:
    if rrs < 40 and ecs >= 70:
        return "风险不高且证据较完整，可形成审慎结论"
    if rrs < 40 and ecs < 70:
        return "风险信号不高但证据不足，不得认定客户安全"
    if rrs >= 60 and ecs < 70:
        return "风险信号较高但证据不足，优先补证和专项核查"
    if rrs >= 60 and ecs >= 70:
        return "风险和证据均较高，可进入收入调整与授信处置"
    return "中间区间，结合MRS、异常性质和人工复核判断"


def calculate(payload: dict) -> dict:
    risk = payload.get("risk_factors")
    evidence = payload.get("evidence_status")
    errors: list[str] = []
    if not isinstance(risk, dict):
        errors.append("risk_factors must be an object")
        risk = {}
    if not isinstance(evidence, dict):
        errors.append("evidence_status must be an object")
        evidence = {}
    errors += validate_map("risk_factors", risk, RISK_WEIGHTS)
    errors += validate_map("evidence_status", evidence, EVIDENCE_WEIGHTS)
    if errors:
        return {"ok": False, "errors": errors}
    rrs_detail = {k: round(RISK_WEIGHTS[k] * float(risk[k]), 2) for k in RISK_WEIGHTS}
    ecs_detail = {k: round(EVIDENCE_WEIGHTS[k] * float(evidence[k]), 2) for k in EVIDENCE_WEIGHTS}
    rrs = round(sum(rrs_detail.values()), 2)
    ecs = round(sum(ecs_detail.values()), 2)
    a_evidence = payload.get("a_level_evidence", [])
    if not isinstance(a_evidence, list):
        return {"ok": False, "errors": ["a_level_evidence must be a list"]}
    return {
        "ok": True,
        "model": "verify-credit-revenue-r1",
        "rrs": {"score": rrs, "band": band_rrs(rrs), "detail": rrs_detail},
        "ecs": {"score": ecs, "band": band_ecs(ecs), "detail": ecs_detail},
        "a_level_override": bool(a_evidence),
        "a_level_evidence": a_evidence,
        "decision_zone": decision_zone(rrs, ecs),
        "disclaimer": "评分仅用于核查优先级，不自动认定造假、骗贷、法律责任或收入调整金额。",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculate revenue verification RRS/ECS scores")
    parser.add_argument("input", help="Input JSON file, or '-' for stdin")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        payload = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False))
        return 2
    result = calculate(payload)
    print(json.dumps(result, ensure_ascii=False, indent=2 if args.pretty else None))
    return 0 if result.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
