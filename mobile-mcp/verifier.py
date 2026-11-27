"""Deterministic, bounded JSON acceptance checks. No code execution or persistence."""
import hashlib
import json
import math
import re
from typing import Any

MAX_BYTES = 131072
MAX_RULES = 50
MAX_DEPTH = 24
OPS = {"exists", "equals", "nonempty", "min", "max", "length", "unique"}
RULE_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z")
MISSING = object()

class InvalidInput(ValueError):
    pass

def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode()

def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()

def bounded(value: Any, depth=0):
    if depth > MAX_DEPTH:
        raise InvalidInput("JSON nesting exceeds 24 levels")
    if isinstance(value, dict):
        for k, v in value.items():
            if not isinstance(k, str):
                raise InvalidInput("Object keys must be strings")
            bounded(v, depth+1)
    elif isinstance(value, list):
        for v in value:
            bounded(v, depth+1)
    elif value is not None and type(value) not in (str, int, float, bool):
        raise InvalidInput("Only JSON values are accepted")
    elif isinstance(value, float) and not math.isfinite(value):
        raise InvalidInput("Non-finite numbers are not supported")

def pointer_parts(pointer: str):
    if not isinstance(pointer, str) or len(pointer) > 1024:
        raise InvalidInput("JSON pointer must be a string of at most 1024 characters")
    if pointer == "":
        return []
    if not pointer.startswith("/") or re.search(r"~(?![01])", pointer):
        raise InvalidInput("Use an RFC 6901 JSON pointer, such as /total or /rows/0/id")
    return [p.replace("~1", "/").replace("~0", "~") for p in pointer[1:].split("/")]

def resolve(doc, pointer):
    for token in pointer_parts(pointer):
        if isinstance(doc, dict):
            doc = doc.get(token, MISSING)
        elif isinstance(doc, list) and re.fullmatch(r"0|[1-9][0-9]{0,8}", token):
            i = int(token)
            doc = doc[i] if i < len(doc) else MISSING
        else:
            return MISSING
        if doc is MISSING:
            break
    return doc

def number(v):
    return type(v) in (int, float)

def validate_rules(rules):
    if not isinstance(rules, list) or not 1 <= len(rules) <= MAX_RULES:
        raise InvalidInput("Supply 1-50 explicit acceptance rules")
    seen = set()
    for r in rules:
        if not isinstance(r, dict):
            raise InvalidInput("Each rule must be an object")
        rid, op = r.get("id"), r.get("op")
        if not isinstance(rid, str) or not RULE_ID.fullmatch(rid) or rid in seen:
            raise InvalidInput("Rule IDs must be unique identifiers of at most 64 characters")
        seen.add(rid)
        if not isinstance(op, str) or op not in OPS:
            raise InvalidInput("Unsupported operation")
        pointer_parts(r.get("path"))
        expected = {"id", "path", "op"} | ({"value"} if op in {"equals", "min", "max", "length"} else set())
        if set(r) != expected:
            raise InvalidInput("Rule has missing or unexpected fields")
        if op in {"min", "max"} and not number(r["value"]):
            raise InvalidInput("Numeric bounds require a JSON number")
        if op == "length" and (type(r["value"]) is not int or r["value"] < 0):
            raise InvalidInput("Length requires a nonnegative integer")

def check_one(doc, rule):
    v = resolve(doc, rule["path"])
    op = rule["op"]
    if v is MISSING:
        return False, "path_missing"
    if op == "exists":
        return True, "present"
    if op == "equals":
        ok = canonical(v) == canonical(rule["value"])
    elif op == "nonempty":
        ok = (isinstance(v, str) and bool(v.strip())) or (isinstance(v, (list, dict)) and bool(v))
    elif op in ("min", "max"):
        if not number(v):
            return False, "expected_number"
        ok = v >= rule["value"] if op == "min" else v <= rule["value"]
    elif op == "length":
        ok = isinstance(v, (str, list, dict)) and len(v) == rule["value"]
    elif op == "unique":
        if not isinstance(v, list):
            return False, "expected_array"
        ok = len({canonical(x) for x in v}) == len(v)
    else:
        raise InvalidInput("Unsupported operation")
    return bool(ok), "criterion_met" if ok else "criterion_not_met"

def verify(artifact: Any, rules: list[dict]) -> dict:
    """Check only the exact JSON supplied; never claim external source validity."""
    try:
        bounded(artifact)
        bounded(rules)
        if len(canonical(artifact)) + len(canonical(rules)) > MAX_BYTES:
            raise InvalidInput("Combined artifact and rules exceed 128 KiB")
        validate_rules(rules)
        results = []
        for r in rules:
            ok, reason = check_one(artifact, r)
            results.append({"id":r["id"], "path":r["path"], "op":r["op"], "passed":ok, "reason":reason})
        passed = sum(r["passed"] for r in results)
        return {"status":"PASS" if passed == len(results) else "FAIL",
                "passed":passed, "total":len(results), "results":results,
                "artifact_sha256":digest(artifact), "rules_sha256":digest(rules),
                "scope":"Supplied JSON only; no independent provenance, external actions, or test adequacy verified.",
                "receipt_version":"grf-json-v1"}
    except (InvalidInput, ValueError, TypeError, RecursionError, OverflowError) as e:
        return {"status":"INVALID_INPUT", "reason":str(e) if isinstance(e,InvalidInput) else "Invalid JSON value", "scope":"No verification performed"}

def compare(baseline: Any, candidate: Any, paths: list[str]) -> dict:
    """Compare protected values against an explicit supplied baseline."""
    try:
        bounded(baseline)
        bounded(candidate)
        bounded(paths)
        if len(canonical(baseline))+len(canonical(candidate))+len(canonical(paths)) > MAX_BYTES:
            raise InvalidInput("Combined baseline, candidate and paths exceed 128 KiB")
        if not isinstance(paths,list) or not 1 <= len(paths) <= MAX_RULES:
            raise InvalidInput("Supply 1-50 protected paths")
        for path in paths:
            pointer_parts(path)
        if len(set(paths)) != len(paths):
            raise InvalidInput("Protected paths must be unique")
        rules = []
        for n, path in enumerate(paths,1):
            value = resolve(baseline,path)
            if value is MISSING:
                raise InvalidInput("A protected path is missing from the baseline")
            rules.append({"id":f"preserve-{n}", "path":path, "op":"equals","value":value})
        result=verify(candidate,rules)
        if result["status"] in ("PASS","FAIL"):
            result["baseline_sha256"]=digest(baseline)
        return result
    except (InvalidInput, ValueError, TypeError, RecursionError, OverflowError) as e:
        return {"status":"INVALID_INPUT","reason":str(e) if isinstance(e,InvalidInput) else "Invalid JSON value","scope":"No verification performed"}
