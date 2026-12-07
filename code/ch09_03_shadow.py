"""Chapter 09 / part 3: shadow deployment. The champion answers; the challenger only gets logged."""
import json

import joblib
import numpy as np

import ch09_lib as lib
import common

folder = common.out_dir() / "ch09" / "dataset_v1"
models = common.out_dir() / "ch09" / "models"
reg = json.loads((models / "registry.json").read_text())
champion = joblib.load(models / "champion.joblib")
challenger = joblib.load(models / "challenger.joblib")
thr = {h["version"]: h["threshold"] for h in reg["history"]}
thr.setdefault("challenger", 0.468)  # the challenger was never promoted; use its val threshold

# "Live traffic" = the validation shard, replayed message by message.
traffic = lib.load_split(folder, "val")
log = []  # in production: an append-only table, written AFTER the response is sent
for text, label in zip(traffic.text, traffic.label):
    p_champ = champion.predict_proba([text])[0, 1]
    answer = p_champ >= thr["champion"]          # <- the only thing the user ever sees
    try:                                         # shadow path must never break the main path
        p_chal = challenger.predict_proba([text])[0, 1]
        shadow = p_chal >= thr["challenger"]
    except Exception:
        shadow = None
    log.append((bool(answer), shadow, int(label)))

ans = np.array([r[0] for r in log])
sh = np.array([r[1] for r in log])
y = np.array([r[2] for r in log])
print("messages:", len(log))
print("disagreement rate: %.3f" % (ans != sh).mean())
print("champion-only spam flags:", int((ans & ~sh).sum()), "| challenger-only flags:", int((~ans & sh).sum()))
# When the labels arrive later, look ONLY at the disagreements: who was right?
d = ans != sh
print("on disagreements -> champion correct:", int((ans[d] == y[d]).sum()),
      "| challenger correct:", int((sh[d] == y[d]).sum()), "| of", int(d.sum()))
