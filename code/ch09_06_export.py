"""Chapter 09 / part 6: export a tiny model for a TypeScript service (JSON weights and ONNX)."""
import json
import time

import numpy as np
import pandas as pd
import onnxruntime as ort
from skl2onnx import to_onnx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline

import ch09_lib as lib
import common

SUBLINEAR = False  # set True to see the ONNX mismatch discussed in the chapter
folder = common.out_dir() / "ch09" / "dataset_v1"
train = lib.load_split(folder, "train")
val = lib.load_split(folder, "val")
test = lib.load_split(folder, "test")
fit = pd.concat([train, val], ignore_index=True)

# A model that is easy to port: lowercase -> tokens [a-z0-9]+ -> word 1-2 grams -> tf-idf -> LR.
vec = TfidfVectorizer(token_pattern=r"[a-z0-9]+", ngram_range=(1, 2), min_df=3, sublinear_tf=SUBLINEAR)
clf = LogisticRegression(C=10, max_iter=1000)
pipe = make_pipeline(vec, clf).fit(fit.text, fit.label)
p_test = pipe.predict_proba(test.text)[:, 1]
print("vocabulary size:", len(vec.vocabulary_), "| test average precision: %.3f" % average_precision_score(test.label, p_test))

# ---- 1) JSON export: everything the scorer needs, nothing else ----
artifact = {
    "version": "sms-tfidf-lr-1",
    "tokenPattern": "[a-z0-9]+",
    "ngramRange": [1, 2],
    "sublinearTf": SUBLINEAR,
    "vocab": {term: int(i) for term, i in vec.vocabulary_.items()},
    "idf": [float(x) for x in vec.idf_],
    "coef": [float(x) for x in clf.coef_[0]],
    "intercept": float(clf.intercept_[0]),
    "threshold": 0.5,
}
out = common.out_dir() / "ch09"
(out / "sms_model.json").write_text(json.dumps(artifact), encoding="utf-8")
print("sms_model.json size: %.1f KB" % ((out / "sms_model.json").stat().st_size / 1024))

# Golden samples: inputs + the probability Python produced. The TS test must reproduce them.
edge = ["", "   ", "FREE entry!!! Call 08001234567 NOW", "café İstanbul \U0001F600 win cash", "URGENT! you have won 1000"]
texts = edge + list(test.text.head(300))
golden = [{"text": t, "p": float(p)} for t, p in zip(texts, pipe.predict_proba(texts)[:, 1])]
(out / "sms_golden.json").write_text(json.dumps(golden), encoding="utf-8")
print("golden samples:", len(golden))

# ---- 2) ONNX export + check against scikit-learn ----
onx = to_onnx(pipe, np.array(["hello world"]), options={id(clf): {"zipmap": False}}, target_opset=17)
(out / "sms_model.onnx").write_bytes(onx.SerializeToString())
print("sms_model.onnx size: %.1f KB" % ((out / "sms_model.onnx").stat().st_size / 1024))
sess = ort.InferenceSession(str(out / "sms_model.onnx"), providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0]
print("onnx input:", inp.name, inp.shape, inp.type, "| outputs:", [o.name for o in sess.get_outputs()])
texts_arr = np.array(list(test.text.head(300)))
labels, probs = sess.run(None, {inp.name: texts_arr})
p_onnx = probs[:, 1]
p_skl = pipe.predict_proba(list(test.text.head(300)))[:, 1]
print("max |onnx - sklearn| on 300 messages: %.2e" % np.abs(p_onnx - p_skl).max())

# ---- 3) how fast is one message? (single-message latency, the service use case) ----
t0 = time.perf_counter()
for t in test.text.head(300):
    pipe.predict_proba([t])
t1 = time.perf_counter()
for t in test.text.head(300):
    sess.run(None, {inp.name: np.array([t])})
t2 = time.perf_counter()
print("per message: sklearn %.2f ms | onnxruntime %.2f ms" % ((t1 - t0) / 300 * 1e3, (t2 - t1) / 300 * 1e3))
