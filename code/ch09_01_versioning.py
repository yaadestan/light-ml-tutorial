"""Chapter 09 / part 1: immutable shards, manifest + checksums, temporal split, frozen test set."""
import shutil

import ch09_lib as lib
import common

df = lib.load_sms()
print("rows after dedupe:", len(df), "| spam share: %.3f" % df.label.mean())

# ---- 1) v1: first 4000 rows as 1000-row shards, split by TIME (shard order) ----
folder = common.out_dir() / "ch09" / "dataset_v1"
if folder.exists():  # re-runnable demo: unlock read-only files, then delete
    for p in folder.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(folder)
v1 = df.iloc[:4000]
shards = lib.write_shards(v1, folder, shard_size=1000)
names = [s["file"] for s in shards]
splits = {"train": names[:2], "val": names[2:3], "test": names[3:]}  # oldest -> newest
v1_id = lib.write_manifest(folder, shards, splits, version="v1")
print("v1 version id:", v1_id[:16], "| shards:", names)
print("verify:", lib.verify_manifest(folder) or "OK")

for split in ("train", "val", "test"):
    part = lib.load_split(folder, split)
    print(f"{split:5s} rows={len(part):5d} ts=[{part.ts.min()}, {part.ts.max()}] spam={part.label.mean():.3f}")

# ---- 2) the frozen benchmark is read-only: writing to it fails ----
try:
    (folder / names[3]).write_text("oops")
except PermissionError:
    print("write to frozen shard -> PermissionError (good)")

# ---- 3) tampering is detected by the checksum ----
tamper = common.out_dir() / "ch09" / "dataset_v1_tampered"
if tamper.exists():
    for p in tamper.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(tamper)
shutil.copytree(folder, tamper)
victim = tamper / names[0]
victim.chmod(0o666)
victim.write_text(victim.read_text(encoding="utf-8").replace("free", "FREE", 1), encoding="utf-8")
print("tampered copy ->", lib.verify_manifest(tamper))

# ---- 4) v2 = v1 shards (untouched) + one new shard; a NEW manifest, old one unchanged ----
folder2 = common.out_dir() / "ch09" / "dataset_v2"
if folder2.exists():
    for p in folder2.glob("*"):
        p.chmod(0o666)
    shutil.rmtree(folder2)
shutil.copytree(folder, folder2)
new = lib.write_shards(df.iloc[4000:5000], folder2, shard_size=1000, start_index=4)
splits2 = {"train": names[:3], "val": [new[0]["file"]], "test": names[3:]}  # same frozen test shard
v2_id = lib.write_manifest(folder2, shards + new, splits2, version="v2")
print("v2 version id:", v2_id[:16], "| frozen test shard identical:",
      shards[3]["sha256"] == [s for s in shards + new if s["file"] == names[3]][0]["sha256"])
print("v1 still verifies:", lib.verify_manifest(folder) or "OK")
