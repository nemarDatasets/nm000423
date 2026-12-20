"""d3-zen-stn-beta (Zenodo 10.5281/zenodo.10078352; Pardo-Valencia et al., J Physiol 2024, doi:10.1113/JP284768) -> BIDS-iEEG.
Source: dataset_1.zip (33 .mat, OFF medication) + dataset_2.zip (42 .mat, OFF and ON medication). Each .mat holds one float32
vector = the LFP of one STN; README: file name = PATIENT_DATASET_MEDICATION_STN (MASTN = more affected STN, LASTN = less
affected STN); sampling rate per patient from the README table. Values written unchanged (float32; units not stated -> n/a).
The two STNs of a patient/dataset/medication are merged into one recording when their lengths are equal (simultaneous
bilateral recording assumed only then); otherwise each STN is its own run.
Usage: python b3w10_convert_stnbeta.py <zenodo dir> <bids root>"""
import glob, json, os, re, shutil, sys, tempfile, zipfile
import numpy as np, scipy.io as sio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w10_common import write_run, wtsv, wjson, sha256_file, mat_strings, flag_strings

SRC, OUT = sys.argv[1], sys.argv[2]
FS = {1: 5000, 2: 5000, 3: 5000, 4: 5000, 5: 10417, 6: 10417, 7: 10204, 8: 10417, 9: 10417, 10: 10417, 11: 10417, 12: 10417,
      13: 10417, 14: 10417, 15: 10417, 16: 10417, 17: 10417, 18: 8333, 19: 10417, 20: 5000, 21: 10417}
readme = open(os.path.join(SRC, "README.txt"), encoding="utf-8", errors="replace").read()
for p, f in FS.items():  # the table above is copied from README.txt; verify
    assert re.search(rf"^{p}//{f}\s*$", readme, re.M), (p, f)
recs = {}
priv = set()
for z in ("dataset_1.zip", "dataset_2.zip"):
    with zipfile.ZipFile(os.path.join(SRC, z)) as zf:
        for nm in zf.namelist():
            m = re.fullmatch(r"P(\d+)_(\d)_(OFF|ON)_(MA|LA)STN\.mat", nm)
            assert m, nm
            p, ds, med, side = int(m[1]), int(m[2]), m[3], m[4]
            with tempfile.NamedTemporaryFile(prefix="stnbeta_", suffix=".mat", delete=False) as tf:
                tmp = tf.name
                tf.write(zf.read(nm))
            try:
                mm = sio.loadmat(tmp)
                priv |= mat_strings(tmp)
            finally:
                os.remove(tmp)
            keys = [k for k in mm if not k.startswith("__")]
            assert keys == [nm[:-4]], keys
            v = np.asarray(mm[keys[0]]).ravel()
            assert v.dtype == np.float32, v.dtype
            recs.setdefault((p, ds, med), {})[side] = v
report = {"recordings": [], "privacy_flags": flag_strings(priv), "identical_ds1_ds2_off": [], "skipped_duplicate_ds2_off": []}
skip = set()
for (p, ds, med), sides in recs.items():
    if ds == 2 and med == "OFF" and (p, 1, "OFF") in recs:
        a = recs[(p, 1, "OFF")]
        if all(s in a and len(a[s]) == len(v) and np.array_equal(a[s], v) for s, v in sides.items()):
            skip.add((p, ds, med)); report["skipped_duplicate_ds2_off"].append(f"P{p}_2_OFF ({'+'.join(sorted(sides))}STN identical to P{p}_1_OFF)")
scans = {}
for (p, ds, med), sides in sorted(recs.items()):
    if (p, ds, med) in skip:
        continue
    sub = f"sub-{p:02d}"; ses = f"ses-dataset{ds}"
    D = os.path.join(OUT, sub, ses, "ieeg")
    fs = float(FS[p])
    lens = {s: len(v) for s, v in sides.items()}
    groups = [sorted(sides, key=lambda s: s != "MA")] if len(set(lens.values())) == 1 else [[s] for s in sorted(sides)]
    for gi, g in enumerate(groups, 1):
        names = [f"{s}STN" for s in g]
        X = np.stack([sides[s] for s in g], axis=1)
        stem = f"{sub}_{ses}_task-rest_acq-med{med.lower()}" + (f"_run-{gi}" if len(groups) > 1 else "")
        r = write_run(D, stem, X, fs, names, ["n/a"] * len(g), ["DBS"] * len(g), {
            "TaskName": "rest",
            "TaskDescription": "Resting-state recording of subthalamic local field potentials (article; patients at rest).",
            "Instructions": "n/a",
            "PowerLineFrequency": 50,
            "SoftwareFilters": "n/a", "HardwareFilters": "n/a",
            "iEEGReference": "n/a (not stated in the Zenodo release)",
            "iEEGPlacementScheme": "Subthalamic nucleus (STN), DBS leads; MASTN = more affected STN, LASTN = less affected STN (release README)",
            "ElectricalStimulation": False,
            "Manufacturer": "n/a",
        }, ch_extra=[{"description": ("LFP of the more affected STN" if s == "MA" else "LFP of the less affected STN") + " (one vector per STN in the release; units not stated)",
                      "group": "STN"} for s in g],
            comment=f"b3w10_convert_stnbeta.py: Zenodo 10078352 dataset_{ds}.zip P{p}_{ds}_{med}_<side>STN.mat, float32 values unchanged")
        r.update(sub=sub, ses=ses, med=med, channels=names, stem=stem, source=[f"P{p}_{ds}_{med}_{s}STN.mat" for s in g])
        report["recordings"].append(r)
        scans.setdefault((sub, ses), []).append([f"ieeg/{stem}_ieeg.vhdr", "n/a"])
        print(stem, r, flush=True)
for (p, ds, med), sides in recs.items():
    if ds == 1 and (p, 2, med) in recs:
        for s, v in sides.items():
            w = recs[(p, 2, med)].get(s)
            if w is not None and len(w) == len(v) and np.array_equal(w, v):
                report["identical_ds1_ds2_off"].append(f"P{p}_{med}_{s}STN")
for (sub, ses), rows in scans.items():
    wtsv(os.path.join(OUT, sub, ses, f"{sub}_{ses}_scans.tsv"), ["filename", "acq_time"], sorted(rows))
SD = os.path.join(OUT, "sourcedata", "zenodo-10078352"); os.makedirs(SD, exist_ok=True)
for fn in ("dataset_1.zip", "dataset_2.zip", "README.txt"):
    shutil.copy(os.path.join(SRC, fn), os.path.join(SD, fn))
report["sourcedata_sha256"] = {fn: sha256_file(os.path.join(SD, fn)) for fn in os.listdir(SD)}
os.makedirs(os.path.join(OUT, "code"), exist_ok=True)
for fn in (__file__, "b3w10_common.py", "b3w3_common.py"):
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.path.basename(fn)), os.path.join(OUT, "code", os.path.basename(fn)))
json.dump(report, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1, default=str)
R = report["recordings"]
print(json.dumps({"recordings": len(R), "subjects": len({r['sub'] for r in R}), "hours": sum(r["duration_s"] for r in R) / 3600,
                  "rt_all": all(r["roundtrip_ok"] for r in R), "identical_ds1_ds2": report["identical_ds1_ds2_off"], "skipped": report["skipped_duplicate_ds2_off"], "privacy_flags": report["privacy_flags"]}, indent=1))
print("CONVERT_DONE")
