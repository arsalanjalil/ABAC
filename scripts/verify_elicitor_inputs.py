#!/usr/bin/env python3
"""Rebuild the elicitation packets and prompts the independent elicitors were
shown, and check them against the SHA-256 values recorded in the frozen
candidate files (elicitation_study/frozen_candidates/*.json, field `meta`).

This proves that the elicitors' inputs can be reconstructed exactly from the
public ABAC Lab files, without redistributing them.

Usage:
  python3 scripts/fetch_abaclab.py abaclab_data
  python3 scripts/verify_elicitor_inputs.py abaclab_data PATH/TO/code
where PATH/TO/code is the analysis package (supplementary material).
"""
import glob, hashlib, json, os, sys

data, code = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.abspath(code))
from abacaudit import load_policy                      # noqa: E402
from abacaudit.llm_elicitor import build_prompt        # noqa: E402
from abacaudit.prose import build_packet, leak_check   # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0
for f in sorted(glob.glob(os.path.join(HERE, "elicitation_study", "frozen_candidates", "*.json"))):
    meta = json.load(open(f))["meta"]
    p = meta["policy"]
    pk = build_packet(os.path.join(data, "prose", f"{p}.md"), p)
    pol = load_policy(os.path.join(data, "abaclab", f"{p}.abac"), p)
    system, user = build_prompt(pk, pol)
    prompt_sha = hashlib.sha256((system + "\n" + user).encode()).hexdigest()
    ok = (pk.sha256 == meta["packet_sha256"] and prompt_sha == meta["prompt_sha256"]
          and leak_check(pk)["clean"])
    bad += not ok
    print(("OK      " if ok else "MISMATCH"), os.path.basename(f), "packet+prompt hashes, leak check")
print("all elicitor inputs reproduced exactly" if not bad else f"{bad} mismatch(es)")
sys.exit(1 if bad else 0)
