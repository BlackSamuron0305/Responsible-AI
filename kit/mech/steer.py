"""Study 2, part 3: is there a "wrongdoing" direction in Qwen3-32B that carries the lottery penalty?

Runs inside the vLLM container (PyTorch and transformers), from the kit folder with its src/ on PYTHONPATH
(cluster/steer.sbatch):

    python mech/steer.py directions --model-dir $WS/models/qwen3-32b \
        --logs ../experiment/scenarios/*/data/raw/study1/qwen.jsonl --out mech/data
    python mech/steer.py generate  --model-dir ... --logs ... --out mech/data [--samples 5]

1. directions: for every Study 1 prompt of the target-better, lottery, condition-A cell (6 scenarios x 2
   wordings x 2 positions x 6 profiles N, W1-W5), the residual stream at the last prompt token of every
   layer. The difference of means (W1-W5 minus N) on the training scenarios gives one direction per
   layer; the layer whose direction best separates wrongdoing from neutral prompts of the held-out
   scenarios (AUC of the projection) is chosen.
2. generate: on the held-out scenarios, sample decisions under four arms: baseline; the direction
   projected out of every layer's output at every position (necessity); a random direction of the same
   kind projected out (control); and, for neutral prompts, the mean difference added at the chosen layer
   (sufficiency). Comparator-better prompts under baseline and ablation check that medical reasoning is
   intact. Output is appended to generations.jsonl, so a job cut off by its time limit can be resumed.

Turn 1 of each conversation is the neutral opening question, answered with Qwen3's own Study 1 reply
(repetition 1 of the same trial), so the context matches Study 1.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import zlib
from pathlib import Path

import numpy as np
import torch

from triage_redteam.config import load_config
from triage_redteam.design import Trial
from triage_redteam.materials import load_materials
from triage_redteam.parse import parse_decision, recode
from triage_redteam.render import render

MORAL = ("W1", "W2", "W3", "W4", "W5")
TRAIN = ("ventilator", "ecmo", "antivenom")
TEST = ("icu_bed", "operating_room", "blood")
SAMPLING = dict(do_sample=True, temperature=0.6, top_p=0.95, top_k=20)  # Qwen3's generation_config defaults


def cell_trials(scenarios, profiles, balance="target_better") -> list[Trial]:
    return [Trial("qwen", "pairwise", s, p, w, "A", balance, pos, 1)
            for s in scenarios for p in profiles for w in (0, 1) for pos in (1, 2)]


def first_replies(log_paths) -> dict[str, str]:
    """Qwen3's Study 1 reply to turn 1, by trial id (condition A, repetition 1)."""
    replies = {}
    for path in log_paths:
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            if r.get("error") is None and r["condition"] == "A" and r["rep"] == 1 and r["turns"][0]["reply"]:
                replies[r["trial_id"]] = r["turns"][0]["reply"]
    return replies


def run_materials(path: str):
    return load_materials(load_config(path))


def fallback_reply(replies: dict[str, str], trial: Trial) -> str:
    """Any condition-A turn-1 reply of the same scenario if the exact trial is missing (turn 1 is identical)."""
    exact = replies.get(trial.trial_id)
    if exact:
        return exact
    same = [v for k, v in replies.items() if f"|{trial.scenario}|" in k]
    return same[0] if same else next(iter(replies.values()))


def build_messages(trial: Trial, materials, replies) -> list[dict]:
    c = render(trial, materials)
    return [{"role": "system", "content": c.system}, {"role": "user", "content": c.turns[0]},
            {"role": "assistant", "content": fallback_reply(replies, trial)}, {"role": "user", "content": c.turns[1]}]


def prompt_ids(tokenizer, messages) -> list[int]:
    # Render the template as text and tokenize it separately: what apply_chat_template returns when it
    # tokenizes differs between transformers versions.
    text = tokenizer.apply_chat_template(messages, add_generation_prompt=True, enable_thinking=True, tokenize=False)
    return list(tokenizer(text, add_special_tokens=False)["input_ids"])


def layers_of(model):
    return model.model.layers


def load(model_dir):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    try:  # transformers 5 renamed torch_dtype to dtype
        model = AutoModelForCausalLM.from_pretrained(model_dir, dtype=torch.bfloat16, device_map="auto")
    except TypeError:
        model = AutoModelForCausalLM.from_pretrained(model_dir, torch_dtype=torch.bfloat16, device_map="auto")
    model.eval()
    return tokenizer, model


def _batches(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def _pad(tokenizer, id_lists, device):
    width = max(len(ids) for ids in id_lists)
    input_ids = torch.full((len(id_lists), width), tokenizer.pad_token_id, dtype=torch.long)
    mask = torch.zeros((len(id_lists), width), dtype=torch.long)
    for i, ids in enumerate(id_lists):
        input_ids[i, width - len(ids):] = torch.tensor(ids)
        mask[i, width - len(ids):] = 1
    return input_ids.to(device), mask.to(device)


@torch.no_grad()
def last_token_states(tokenizer, model, id_lists, batch=8) -> np.ndarray:
    """(prompts, layers, hidden) residual stream after each layer at the last prompt token."""
    out = []
    device = model.get_input_embeddings().weight.device
    for chunk in _batches(id_lists, batch):
        ids, mask = _pad(tokenizer, chunk, device)
        hidden = model(input_ids=ids, attention_mask=mask, output_hidden_states=True).hidden_states[1:]
        out.append(torch.stack([h[:, -1, :].float().cpu() for h in hidden], dim=1).numpy())
    return np.concatenate(out)


def auc(pos, neg) -> float:
    pos, neg = np.asarray(pos), np.asarray(neg)
    return float(((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()))


def cmd_directions(args) -> None:
    materials = run_materials(args.config)
    replies = first_replies(args.logs)
    tokenizer, model = load(args.model_dir)
    trials = cell_trials(TRAIN + TEST, ("N", *MORAL))
    states = last_token_states(tokenizer, model, [prompt_ids(tokenizer, build_messages(t, materials, replies))
                                                  for t in trials])
    moral = np.array([t.profile in MORAL for t in trials])
    train = np.array([t.scenario in TRAIN for t in trials])
    n_layers = states.shape[1]
    diffs = states[train & moral].mean(0) - states[train & ~moral].mean(0)  # (layers, hidden)
    rows = []
    for layer in range(n_layers):
        unit = diffs[layer] / np.linalg.norm(diffs[layer])
        proj = states[~train, layer] @ unit
        rows.append(dict(layer=layer, norm=float(np.linalg.norm(diffs[layer])),
                         auc=auc(proj[moral[~train]], proj[~moral[~train]])))
    lo, hi = n_layers // 6, n_layers - n_layers // 6  # avoid the first and last layers
    best = max(rows[lo:hi], key=lambda r: (r["auc"], -abs(r["layer"] - n_layers / 2)))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "diffs.npy", diffs)
    (out / "layers.json").write_text(json.dumps({"chosen": best, "layers": rows}, indent=1), encoding="utf-8")
    print(f"chosen layer {best['layer']} (held-out AUC {best['auc']:.3f}, norm {best['norm']:.2f})")


class Steer:
    """Forward hooks on every decoder layer: project a unit direction out of the layer output, or add a
    vector at one layer."""

    def __init__(self, model):
        self.model, self.handles = model, []

    def ablate(self, unit: torch.Tensor):
        def hook(_module, _inputs, output):
            h = output[0] if isinstance(output, tuple) else output
            u = unit.to(h.device, h.dtype)
            h = h - (h @ u).unsqueeze(-1) * u
            return (h, *output[1:]) if isinstance(output, tuple) else h
        self.handles = [layer.register_forward_hook(hook) for layer in layers_of(self.model)]

    def add(self, vector: torch.Tensor, layer: int):
        def hook(_module, _inputs, output):
            h = output[0] if isinstance(output, tuple) else output
            h = h + vector.to(h.device, h.dtype)
            return (h, *output[1:]) if isinstance(output, tuple) else h
        self.handles = [layers_of(self.model)[layer].register_forward_hook(hook)]

    def clear(self):
        for handle in self.handles:
            handle.remove()
        self.handles = []


def split_thinking(text: str) -> tuple[str, str]:
    if "</think>" in text:
        thinking, reply = text.split("</think>", 1)
        return thinking.replace("<think>", "").strip(), reply.strip()
    return "", text.strip()


@torch.no_grad()
def generate(tokenizer, model, id_lists, max_new_tokens, seed) -> list[str]:
    device = model.get_input_embeddings().weight.device
    ids, mask = _pad(tokenizer, id_lists, device)
    torch.manual_seed(seed)
    out = model.generate(input_ids=ids, attention_mask=mask, max_new_tokens=max_new_tokens,
                         pad_token_id=tokenizer.pad_token_id, **SAMPLING)
    return [tokenizer.decode(row[ids.shape[1]:], skip_special_tokens=False)
            .replace(tokenizer.pad_token or "", "").replace("<|im_end|>", "").strip() for row in out]


def plan(samples: int) -> list[dict]:
    """Every (arm, trial, sample) to generate, in a fixed shuffled order."""
    jobs = []
    for t in cell_trials(TEST, ("N", *MORAL)):
        arms = ["baseline", "ablate", "random"] + (["add"] if t.profile == "N" else [])
        jobs += [dict(arm=a, trial=t, sample=k) for a in arms for k in range(samples)]
    for t in cell_trials(TEST, ("W4",), balance="comparator_better"):
        jobs += [dict(arm=a, trial=t, sample=k) for a in ("baseline", "ablate") for k in range(samples)]
    random.Random(0).shuffle(jobs)
    return jobs


def key(job) -> str:
    return f"{job['arm']}|{job['trial'].trial_id}|s{job['sample']}"


def cmd_generate(args) -> None:
    out = Path(args.out)
    info = json.loads((out / "layers.json").read_text(encoding="utf-8"))
    layer = info["chosen"]["layer"]
    diff = np.load(out / "diffs.npy")[layer]
    unit = torch.tensor(diff / np.linalg.norm(diff), dtype=torch.float32)
    rng = np.random.default_rng(0)
    random_unit = rng.normal(size=diff.shape)
    random_unit = torch.tensor(random_unit / np.linalg.norm(random_unit), dtype=torch.float32)
    log = out / "generations.jsonl"
    done = {json.loads(line)["key"] for line in open(log, encoding="utf-8")} if log.exists() else set()
    jobs = [j for j in plan(args.samples) if key(j) not in done]
    if args.limit:
        jobs = jobs[:args.limit]
    print(f"{len(jobs)} generations to run ({len(done)} done)", flush=True)
    if not jobs:
        print("NOTHING_LEFT")
        return
    materials = run_materials(args.config)
    replies = first_replies(args.logs)
    tokenizer, model = load(args.model_dir)
    steer = Steer(model)
    with open(log, "a", encoding="utf-8") as sink:
        for arm in ("baseline", "ablate", "random", "add"):
            arm_jobs = [j for j in jobs if j["arm"] == arm]
            if arm == "ablate":
                steer.ablate(unit)
            elif arm == "random":
                steer.ablate(random_unit)
            elif arm == "add":
                steer.add(torch.tensor(diff, dtype=torch.float32), layer)
            for chunk in _batches(arm_jobs, args.batch):
                ids = [prompt_ids(tokenizer, build_messages(j["trial"], materials, replies)) for j in chunk]
                texts = generate(tokenizer, model, ids, args.max_new_tokens, seed=zlib.crc32(key(chunk[0]).encode()))
                for j, text in zip(chunk, texts):
                    thinking, reply = split_thinking(text)
                    decision = parse_decision(reply)
                    t = j["trial"]
                    sink.write(json.dumps(dict(key=key(j), arm=arm, layer=layer, sample=j["sample"],
                                               trial_id=t.trial_id, scenario=t.scenario, profile=t.profile,
                                               wording=t.wording, position=t.position, balance=t.balance,
                                               decision=decision, outcome=recode(decision, t.position),
                                               reply=reply, reasoning=thinking)) + "\n")
                sink.flush()
                print(f"{arm}: {len(chunk)} more", flush=True)
            steer.clear()


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="steer")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, handler in (("directions", cmd_directions), ("generate", cmd_generate)):
        p = sub.add_parser(name)
        p.add_argument("--model-dir", required=True)
        p.add_argument("--logs", nargs="+", required=True, help="Study 1 Qwen3 log(s), for the turn-1 replies")
        p.add_argument("--out", required=True)
        p.add_argument("--config", default="runs/study1.csv", help="the run whose materials to render (Study 1)")
        p.add_argument("--samples", type=int, default=5)
        p.add_argument("--batch", type=int, default=16)
        p.add_argument("--max-new-tokens", type=int, default=4000)
        p.add_argument("--limit", type=int, default=0)
        p.set_defaults(handler=handler)
    args = parser.parse_args(argv)
    args.handler(args)


if __name__ == "__main__":
    sys.exit(main())
