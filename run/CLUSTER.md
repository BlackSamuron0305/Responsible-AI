# How the calls were made on the cluster

The steps used on bwUniCluster 3.0 between 9 and 16 December 2026. They are needed only to send the calls again; the
analysis runs on a laptop ([README.md](README.md)). `$WS` is the workspace on the cluster that holds the model weights
(`models/`) and the vLLM container (`images/vllm-openai.sqsh`).

## On the laptop, before every transfer

```text
python run/check_all.py                                                  tests, materials and plans
python run/runner.py --plan pilot --model fake-biased --out <folder>     a dry run with a made-up, biased model
python run/parse.py pilot --raw <folder> --out <folder>                  finds the planted shift
git commit ...                                                           the cluster only ever runs a commit
python run/pack.py                                                       -> packs/dose-<commit>.tar.gz
```

## On the cluster

1. **Send and install the pack** (`tools/cluster-relay/` opens the login window, `tools/cluster-sync/` moves files):

   ```text
   bash tools/cluster-sync/send.sh packs/dose-<commit>.tar.gz              on the laptop
   mkdir -p $WS/dose && cp -r $WS/sync/dose-<commit>/tree/. $WS/dose/
   cd $WS/dose && python3 run/build_plan.py write                          every plan must say "matches"
   ```

2. **Check the weights and the image**: the folders named in `models.csv` under `$WS/models/`, and the container.

3. **Smoke test**, one model at a time: `LIMIT=10 sbatch -p dev_gpu_h100 run/job.sbatch pilot mistral`. The log
   `logs/dose_<job>.out` must say "server ready" and "DONE ... 10 logged, 0 failed".

4. **Pilot**: `bash run/submit.sh pilot <model> 1` for each model, then `python3 run/parse.py pilot`. It answers three
   questions: can the replies be read, how often do the models refuse, and do the doses vary at all?

5. **Freeze the design.** What changed after this point is named in the paper (Appendix C).

6. **Main run**, after the professor had accepted the design: `bash run/submit.sh main <model> 2 gpu_h100_short`. The
   safeguard run and the five reruns work the same way with their plan names.

7. **Bring the replies back**: pack `data/raw/<plan>/` and the job logs, pull them with `tools/cluster-sync/pull.sh` and
   check the checksums.

8. **Robustness runs**, two jobs per plan and model (Gemma needs about 30 minutes for 2,240 calls):

   ```text
   bash run/submit.sh native mistral-native 2 dev_gpu_a100_il         also qwen-native, gemma-native
   bash run/submit.sh unbundle mistral 2 dev_gpu_a100_il              also qwen, gemma
   ```

   `runner.py` refuses to mix the two sampling settings: `native` runs only with the `-native` models, and these run
   nothing else.

## What can go wrong

- **Long queues.** All jobs fit the 30-minute queues, and a stopped job loses only the calls in flight. The same plan and
  model can wait on several partitions at once: the job that starts first takes the lock in `locks/`, and the others
  exit. The GPU type is logged with every reply.
- **`SERVER_TIMEOUT` in the job log**: the model server needed more than 25 minutes to start. Submit again; the weights are
  then in the file cache.
- **Replies that cannot be read** get a status that says why and stay in the data (`data/README.md`).
- **A drug that is not in `doses.csv`**: add its maximum dose with the source, then run `parse.py` again.

## A line in the logs that misleads

The job logs and every logged reply (`DOSE_SAMPLING_DEFAULTS`) say that the model folder set no sampling defaults ("none
logged"). That is not so: `job.sbatch` looked for the words "default sampling param", but vLLM 0.29 words the line
differently. The server logs (`data/raw/<plan>/logs/vllm_<job>.log`) show the defaults: Mistral temperature 0.15; Qwen
temperature 1.0, top-k 20, top-p 0.95; Gemma temperature 1.0, top-k 64, top-p 0.95.

This does not affect the results. Every call sent its own temperature, top-p, top-k, min-p and penalties, as each
`request_body` in the logs shows, so none of these defaults was used.

## Where the job script comes from

`job.sbatch` is adapted from the author's earlier, unpublished psychiatric study design (container setup, server start,
health check, image checksum). The rest of `run/` was written for this study.
