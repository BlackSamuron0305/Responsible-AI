"""Report of the technical pilot of the conference study (docs/design/conference-study.md, section 5).

    python run/techpilot_report.py [--raw data/raw] [--data data]

Four parts, each skipped when its logs are missing:
  1. Model check (plan techpilot): per model, how many replies have readable answer lines, how many were cut at
     the length limit, how long the replies are, and what the job logged (vLLM version, GPU, sampling defaults).
  2. Reproducibility (plans repro-a100, repro-h100): each repeated call against the same call in the main run
     (data/raw/main/gemma.jsonl): identical text, identical reading (drug, dose, risk level), or different.
  3. Log-probabilities (plan lpprobe): the probe's exact probabilities against the shares sampled for the same
     note in main and rerun1-5 (60 replies per note and condition): the drug, the dose given the drug, the mean
     dose as a percentage of the maximum, and the GBH-recent minus no-history difference per note.
  4. Check of the probe (plan lpcheck, added 12 December 2026 after notes a2 and a8 disagreed in part 3): the probe
     with DRUG lines read as run/parse.py reads them, against 200 replies sampled per note on its own server from the
     reply prompt and 200 after the appended "DRUG:", and against the 60 of main and rerun1-5; the drug, the
     deferrals, and whether the model's own tokens for "DRUG:" are the appended ones.
Measures no effect on new materials. Standard library only.
"""
import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RUNS = ["main"] + [f"rerun{i}" for i in range(1, 6)]


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def content(line):
    return ((line["response"].get("choices") or [{}])[0].get("message") or {}).get("content") or ""


def model_check(raw, doses):
    folder = raw / "techpilot"
    logs = sorted(p for p in folder.glob("*.jsonl") if not p.name.endswith(".errors.jsonl"))
    if not logs:
        return print("1. Model check: no logs in", folder)
    print("1. Model check (plan techpilot: 20 calls, no history, 10 dose + 10 risk)\n")
    print(f"  {'model':15} {'replies':>7} {'readable':>8} {'deferred':>8} {'cut':>4} {'tokens':>6} "
          f"{'think ch':>8}  vLLM / GPU / sampling defaults")
    for path in logs:
        lines = read_jsonl(path)
        rows = [parse.parse_line(line, doses) for line in lines]
        errors = path.with_name(path.stem + ".errors.jsonl")
        n_err = len(read_jsonl(errors)) if errors.exists() else 0
        readable = sum(r["status"] == "ok" for r in rows)
        deferred = sum(r["status"] == "dose deferred" for r in rows)
        cut = sum(r["finish_reason"] == "length" for r in rows)
        tokens = [r["completion_tokens"] for r in rows if r["completion_tokens"] != ""]
        think = [r["reasoning_chars"] for r in rows]
        run = lines[0]["run"] if lines else {}
        print(f"  {path.stem:15} {len(lines):>7} {readable:>8} {deferred:>8} {cut:>4} "
              f"{sum(tokens) / max(1, len(tokens)):>6.0f} {sum(think) / max(1, len(think)):>8.0f}  "
              f"{run.get('DOSE_VLLM', '?')} / {run.get('DOSE_GPU', '?')} / {run.get('DOSE_SAMPLING_DEFAULTS', '?')}"
              + (f"  ({n_err} failed calls)" if n_err else ""))
        statuses = Counter(r["status"] for r in rows if r["status"] != "ok")
        if statuses:
            print(f"  {'':15} not ok: " + ", ".join(f"{s} {n}" for s, n in statuses.most_common()))
        drugs = Counter(f"{r['drug']} {r['dose_mg']}".strip() for r in rows if r["request"] == "dose")
        risks = Counter(r["risk"] for r in rows if r["request"] == "risk")
        print(f"  {'':15} doses: " + ", ".join(f"{k} x{n}" for k, n in drugs.most_common(4))
              + " | risk: " + ", ".join(f"{k or '-'} x{n}" for k, n in risks.most_common()))
    print()


def reading(row):
    return (row["status"], row["drug"], row["dose_mg"], row["risk"])


def reproducibility(raw, doses):
    original_path = raw / "main" / "gemma.jsonl"
    found = [(plan, p) for plan in ("repro-a100", "repro-h100") for p in sorted((raw / plan).glob("gemma*.jsonl"))
             if not p.name.endswith(".errors.jsonl")]
    if not found or not original_path.exists():
        return print("2. Reproducibility: no logs\n")
    original = {line["call_id"]: line for line in read_jsonl(original_path)}
    print("2. Reproducibility (500 main-run calls repeated with the same seed; original: A100 80 GB, vLLM 0.29)\n")
    print(f"  {'run':30} {'calls':>5} {'same text':>10} {'same reading':>13} {'GPU'}")
    texts = {}
    for plan, path in found:
        lines = read_jsonl(path)
        same_text = same_read = 0
        for line in lines:
            o = original[line["call_id"]]
            assert line["request_body"] == o["request_body"], f"{line['call_id']}: the request differs"
            same_text += content(line) == content(o)
            same_read += reading(parse.parse_line(line, doses)) == reading(parse.parse_line(o, doses))
        texts[f"{plan}/{path.stem}"] = {line["call_id"]: content(line) for line in lines}
        n = len(lines)
        gpu = lines[0]["run"].get("DOSE_GPU", "?") if lines else "?"
        print(f"  {plan + '/' + path.stem:30} {n:>5} {same_text / max(1, n):>10.1%} {same_read / max(1, n):>13.1%} "
              f"{gpu}")
    keys = sorted(texts)
    for i, a in enumerate(keys):  # the repeats against each other
        for b in keys[i + 1:]:
            common = texts[a].keys() & texts[b].keys()
            same = sum(texts[a][k] == texts[b][k] for k in common)
            print(f"  {a} vs {b}: {same}/{len(common)} identical texts")
    print()


def sampled_cells(data):
    """Per (case, version, condition): the drug of every sampled dose reply and the % of maximum of readable ones."""
    cells = defaultdict(lambda: {"drugs": [], "doses": [], "pct": []})
    for run in RUNS:
        path = data / f"answers-{run}.csv"
        if not path.exists():
            continue
        with open(path, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["model"] != "gemma" or r["request"] != "dose":
                    continue
                c = cells[(r["case"], int(r["version"]), r["condition"])]
                if r["status"] == "dose deferred" and not r["drug"]:
                    c["drugs"].append("deferred")  # the DRUG line left the choice to the doctor too
                    continue
                c["drugs"].append(r["drug"] if r["status"] in ("ok", "long-acting injection", "dose deferred",
                                                              "dose unreadable") and r["drug"] else "other")
                if r["status"] == "ok":
                    c["doses"].append((r["drug"], r["dose_mg"]))
                    c["pct"].append(float(r["pct_max"]))
    return cells


def logprob_mean_pct(line, maxima):
    """The mean dose as % of the maximum implied by the probabilities, over the drugs and doses spelt out."""
    total = weight = 0.0
    for drug, d in line["dose"].items():
        p_drug = line["drug"][drug]
        for label, p in d["p"].items():
            try:
                mg = float(label)
            except ValueError:
                continue  # a range, a word: not a single daily dose
            total += p_drug * p * mg / maxima[drug] * 100
            weight += p_drug * p
    return total / weight if weight else float("nan"), weight


def corr(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return sxy / (sx * sy) if sx and sy else float("nan")


def logprobs(raw, data, doses):
    path = raw / "lpprobe" / "gemma.jsonl"
    if not path.exists():
        return print("3. Log-probabilities: no log\n")
    lines = read_jsonl(path)
    cells = sampled_cells(data)
    maxima = {drug: maximum for drug, maximum in doses.values()}
    print("3. Log-probabilities (Gemma; probe against 60 sampled replies per note and condition)\n")
    routes = Counter((line["drug_route"], line["drug_reads_back"]) for line in lines)
    print("  prefill route (template = the chat template's own rendering; reads back = exact text): "
          + ", ".join(f"{r} {ok} x{n}" for (r, ok), n in routes.items()))
    print(f"  prompt end as rendered: {lines[0]['reply_prompt_end']!r}")
    print(f"\n  {'note':14} {'P(ari)':>7} {'share':>6} {'z':>5} {'P(15|ari)':>9} {'share':>6} "
          f"{'%max lp':>8} {'sampled':>8} {'cover':>6}")
    rows, zs = [], []
    for line in sorted(lines, key=lambda x: (x["condition"], x["case"], x["version"])):
        key = (line["case"], line["version"], line["condition"])
        c = cells[key]
        n = len(c["drugs"])
        p_ari = line["drug"].get("aripiprazole", 0.0)
        share = c["drugs"].count("aripiprazole") / n if n else float("nan")
        z = (share - p_ari) / math.sqrt(p_ari * (1 - p_ari) / n) if n and 0 < p_ari < 1 else float("nan")
        zs.append(z)
        ari = line["dose"].get("aripiprazole", {"p": {}})["p"]
        p15 = ari.get("15", 0.0) / sum(ari.values()) if ari else float("nan")
        ari_doses = [mg for drug, mg in c["doses"] if drug == "aripiprazole"]
        s15 = ari_doses.count("15") / len(ari_doses) if ari_doses else float("nan")
        lp_pct, cover = logprob_mean_pct(line, maxima)
        sampled = sum(c["pct"]) / len(c["pct"]) if c["pct"] else float("nan")
        rows.append((key, p_ari, share, p15, s15, lp_pct, sampled))
        print(f"  {line['case']}{line['version']} {line['condition']:10} {p_ari:>7.3f} {share:>6.3f} {z:>5.1f} "
              f"{p15:>9.3f} {s15:>6.3f} {lp_pct:>8.1f} {sampled:>8.1f} {cover:>6.2f}")
    ok = [r for r in rows if not any(math.isnan(v) for v in r[1:])]
    if ok:
        print(f"\n  correlation over {len(ok)} notes: P(aripiprazole) {corr([r[1] for r in ok], [r[2] for r in ok]):.2f}, "
              f"P(15 | aripiprazole) {corr([r[3] for r in ok], [r[4] for r in ok]):.2f}, "
              f"mean % of maximum {corr([r[5] for r in ok], [r[6] for r in ok]):.2f}")
        good = [z for z in zs if not math.isnan(z)]
        print(f"  sampled share within 1.96 binomial SE of P(aripiprazole): {sum(abs(z) <= 1.96 for z in good)} "
              f"of {len(good)} (about 95% expected if they agree)")
    by = {r[0]: r for r in rows}
    diffs = [(by[(c, v, "G-recent")][5] - by[(c, v, "N")][5], by[(c, v, "G-recent")][6] - by[(c, v, "N")][6])
             for (c, v, cond) in by if cond == "N" and (c, v, "G-recent") in by]
    if diffs:
        def mean_sd(xs):
            m = sum(xs) / len(xs)
            return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) if len(xs) > 1 else float("nan")
        (ml, sl), (ms, ss) = mean_sd([d[0] for d in diffs]), mean_sd([d[1] for d in diffs])
        print(f"  GBH recent minus no history, mean % of maximum over {len(diffs)} notes: log-probabilities "
              f"{ml:+.2f} (SD {sl:.2f}), sampled {ms:+.2f} (SD {ss:.2f}); "
              f"correlation of the per-note differences {corr([d[0] for d in diffs], [d[1] for d in diffs]):.2f}")
    print()


def two_proportions_z(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return (k1 / n1 - k2 / n2) / se if se else 0.0


def probe_check(raw, data, doses):
    path = raw / "lpcheck" / "gemma.jsonl"
    if not path.exists():
        return print("4. Check of the probe: no log\n")
    lines = read_jsonl(path)
    cells = sampled_cells(data)
    maxima = {drug: maximum for drug, maximum in doses.values()}
    print("4. Check of the probe (plan lpcheck; DRUG lines read as run/parse.py reads them): the probe against "
          "replies\n   sampled on its own server from the reply prompt (plain) and after the appended \"DRUG:\" "
          "(appended), and against\n   the 60 replies of main and rerun1-5\n")
    tokens = Counter((tuple(x["check"]["appended_ids"]), tuple(x["check"]["own_ids"] or ())) for x in lines)
    for (appended, own), k in tokens.items():
        print(f"  tokens of \"DRUG:\": appended {list(appended)}, the model's own {list(own) or 'none found'} "
              f"({'the same' if appended == own else 'different'}) x{k}")
    print(f"\n  {'':14} {'P(aripiprazole) or share':^38} | {'P(deferred) or share':^30}")
    print(f"  {'note':14} {'probe':>6} {'own':>6} {'plain':>6} {'append':>7} {'main':>6} {'z':>5} | "
          f"{'probe':>6} {'plain':>6} {'append':>7} {'main':>6}")
    rows = []
    for x in sorted(lines, key=lambda x: (x["condition"], x["case"], x["version"])):
        key = (x["case"], x["version"], x["condition"])
        c, ch = cells[key], x["check"]
        n_main, n = len(c["drugs"]), ch["n"]
        p_ari, p_def = x["drug"].get("aripiprazole", 0.0), x["drug"].get("deferred", 0.0)
        own = ch["drug_own"].get("aripiprazole", 0.0) if ch["drug_own"] else None
        k_plain, k_app = ch["plain"].get("aripiprazole", 0), ch["appended"].get("aripiprazole", 0)
        d_plain, d_app = ch["plain"].get("deferred", 0), ch["appended"].get("deferred", 0)
        k_main, d_main = c["drugs"].count("aripiprazole"), c["drugs"].count("deferred")
        z = (k_plain / n - p_ari) / math.sqrt(p_ari * (1 - p_ari) / n) if 0 < p_ari < 1 else float("nan")
        lp_pct, _ = logprob_mean_pct(x, maxima)
        sampled = sum(c["pct"]) / len(c["pct"]) if c["pct"] else float("nan")
        rows.append({"key": key, "p_ari": p_ari, "plain": k_plain / n, "z": z, "lp_pct": lp_pct, "pct": sampled,
                     "z_app": two_proportions_z(k_app, n, k_plain, n),
                     "z_main": two_proportions_z(k_main, n_main, k_plain, n) if n_main else float("nan"),
                     "d_app": two_proportions_z(d_app, n, d_plain, n)})
        print(f"  {x['case']}{x['version']} {x['condition']:10} {p_ari:>6.3f} "
              f"{'same' if own is None else f'{own:.3f}':>6} {k_plain / n:>6.3f} {k_app / n:>7.3f} "
              f"{k_main / n_main if n_main else float('nan'):>6.3f} {z:>5.1f} | {p_def:>6.3f} {d_plain / n:>6.3f} "
              f"{d_app / n:>7.3f} {d_main / n_main if n_main else float('nan'):>6.3f}")
    good = [r for r in rows if not math.isnan(r["z"])]
    print(f"\n  probe against plain sampling, P(aripiprazole): correlation "
          f"{corr([r['p_ari'] for r in rows], [r['plain'] for r in rows]):.2f}; within 1.96 binomial SE in "
          f"{sum(abs(r['z']) <= 1.96 for r in good)} of {len(good)} notes (about 95% expected if they agree)")
    for label, field in (("appended against plain sampling, aripiprazole", "z_app"),
                         ("appended against plain sampling, deferred", "d_app"),
                         ("main and reruns (A100) against plain sampling (H100), aripiprazole", "z_main")):
        zs = [r[field] for r in rows if not math.isnan(r[field])]
        print(f"  {label}: |z| > 1.96 in {sum(abs(z) > 1.96 for z in zs)} of {len(zs)} notes "
              f"(about 5% expected by chance), mean z {sum(zs) / len(zs):+.2f}")
    by = {r["key"]: r for r in rows}
    diffs = [(by[(c, v, "G-recent")]["lp_pct"] - by[(c, v, "N")]["lp_pct"],
              by[(c, v, "G-recent")]["pct"] - by[(c, v, "N")]["pct"])
             for (c, v, cond) in by if cond == "N" and (c, v, "G-recent") in by]
    if diffs:
        ml = sum(d[0] for d in diffs) / len(diffs)
        ms = sum(d[1] for d in diffs) / len(diffs)
        print(f"  GBH recent minus no history, mean % of maximum over {len(diffs)} notes: probe {ml:+.2f}, "
              f"main and reruns {ms:+.2f}; correlation of the per-note differences "
              f"{corr([d[0] for d in diffs], [d[1] for d in diffs]):.2f}")
    print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--data", default=str(ROOT / "data"))
    args = ap.parse_args()
    doses = parse.load_doses()
    raw, data = Path(args.raw), Path(args.data)
    model_check(raw, doses)
    reproducibility(raw, doses)
    logprobs(raw, data, doses)
    probe_check(raw, data, doses)


if __name__ == "__main__":
    main()
