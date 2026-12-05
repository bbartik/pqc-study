#!/usr/bin/env python3
"""Extract a subset of NIST ACVP ML-KEM (FIPS 203) vectors for module 13.

Usage: python3 tools/extract_acvp.py PATH_TO_ACVP_SERVER_CLONE
Source: https://github.com/usnistgov/ACVP-Server, gen-val/json-files/ML-KEM-*-FIPS203/internalProjection.json
(internalProjection holds inputs and expected outputs together). Writes
modules/13-cryptographic-security-and-implementation/data/acvp_ml_kem.json.
"""
import json, pathlib, subprocess, sys

root = pathlib.Path(sys.argv[1])
base = root / "gen-val" / "json-files"
PER_GROUP = {"keyGen": 5, "encapsulation": 5}   # decapsulation and key checks: all tests, they are few and cover failures
out = {"source": "https://github.com/usnistgov/ACVP-Server", "commit": subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(),
       "files": ["gen-val/json-files/ML-KEM-keyGen-FIPS203/internalProjection.json", "gen-val/json-files/ML-KEM-encapDecap-FIPS203/internalProjection.json"],
       "note": "Subset of NIST ACVP sample vectors. NIST-developed content is not subject to copyright in the United States (see the ACVP-Server README). Hex strings are uppercase.",
       "keyGen": [], "encapsulation": [], "decapsulation": [], "encapsulationKeyCheck": [], "decapsulationKeyCheck": []}
for g in json.load(open(base / "ML-KEM-keyGen-FIPS203" / "internalProjection.json"))["testGroups"]:
    for t in g["tests"][:PER_GROUP["keyGen"]]:
        out["keyGen"].append(dict(set=g["parameterSet"], tcId=t["tcId"], d=t["d"], z=t["z"], ek=t["ek"], dk=t["dk"]))
for g in json.load(open(base / "ML-KEM-encapDecap-FIPS203" / "internalProjection.json"))["testGroups"]:
    fn = g["function"]
    for i, t in enumerate(g["tests"]):
        if fn == "encapsulation" and i >= PER_GROUP["encapsulation"]:
            break
        rec = dict(set=g["parameterSet"], tcId=t["tcId"])
        keep = {"encapsulation": ("ek", "c", "k", "m"), "decapsulation": ("dk", "c", "k", "testPassed", "reason"),
                "encapsulationKeyCheck": ("ek", "testPassed", "reason"), "decapsulationKeyCheck": ("dk", "testPassed", "reason")}[fn]
        for k in keep:
            if k in t:
                rec[k] = t[k]
        out[fn].append(rec)
dst = pathlib.Path(__file__).resolve().parents[1] / "modules" / "13-cryptographic-security-and-implementation" / "data" / "acvp_ml_kem.json"
dst.write_text(json.dumps(out, indent=0, sort_keys=True))
print(dst, dst.stat().st_size, {k: len(v) for k, v in out.items() if isinstance(v, list)})
