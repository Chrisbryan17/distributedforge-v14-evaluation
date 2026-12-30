# DistributedForge V14: admitted blind result — PASS

This is a bounded verified winner on the new V14 congestion-steering family. It is not a claim that V1–V13 passed, a production consensus implementation, or a benchmark against external SOTA. No previous heldout data, no public release, no GPU, no paid computation, no retraining or post-test model selection. Both frozen model seeds required.

Original train-calibration candidate archive SHA256 c420cad0302dad70951733c07017c25a09f5cc9a9a31b114f4883af328d3f5a9; embedded as provenance. Preregister SHA ef1f3f475ec485cbf88368a29efdfd747d73bd7f8e90fee5a1a8c06201642c2e. Parent admitted single CPU-only run on two untouched banks: A [770000,772048), B [780000,782048). All source and checkpoint hashes verified before any generation. Frozen engine SHA e10a6faa1be8ce9f9861d6b460f9ea637cf0a04285963fa31b1812d698c43e91; models 2027 SHA 2a88c3f7aec0db7b10ffdf2d25c92d2c6dab6e933b3cd1f8853a74d739bdadfd, 2029 SHA f96fe3a50dadf6b43c1a5210d6ece73a6087d971d9a6ac9fbf32b9dc1df25b92.

The raw blind evaluation was executed exactly once in this fresh namespace; deterministic trace/timing exports are expected matched replays, not exploratory resampling or training. Primary fixed strongest baseline from train calibration: public posterior 8-step MPC with 12 conditional forecast scenarios. Eight additional fixed controls. Four independent model-bank evidence endpoints, both seeds and both banks, all nine controls required positive paired lower 95% normal-approximation CI. All 36 comparisons pass.

| Bank | Model | MPC8 mean | Q mean | Paired reward gain | 95% CI |
|---|---:|---:|---:|---:|---|
| A | 2027 | 149.9438477 | 155.8344727 | 5.890625 | [4.641820,7.139430] |
| A | 2029 | 149.9438477 | 156.9555664 | 7.011719 | [5.808325,8.215112] |
| B | 2027 | 147.5122070 | 151.9584961 | 4.446289 | [3.238873,5.653705] |
| B | 2029 | 147.5122070 | 153.8388672 | 6.326660 | [5.170713,7.482608] |

Independent full replay: 45,056 concrete transaction/replica ledger episodes across 4,096 worlds and eleven fixed policies, 2,162,688 rounds, 24 trace mutations rejected, zero invalid transactions/quorum/deadline/resource/balance invariants. Every learned decision independently reconstructed by exact integer state and table ranking, all public heuristic choices independently reproduced, MPC independent ranking on first fixed 8 seeds per bank per policy (1,504 decisions), all MPC outcomes independently replayed. Lean abstract safety proofs kernel-check in fresh namespace; no C++ refinement claim. Crash-only durable quorum semantics, no Byzantine failures or cross-shard atomic transfers. Native core is a compressed event/count projection; scalar concrete replay tracks identities, balances and durable prefixes.

Matched five repeats complete 2,048-episode native workload median seconds (same CPU):
- A: MPC8 3.652697861, Q2027 .017686945, Q2029 .017430107.
- B: MPC8 3.793975117, Q2027 .017417896, Q2029 .017766432.
This is simulator compute time inclusive of generation and episode service, not customer network latency or external hardware claim.

Raw traces, policy scores, complete metrics, timing and independent replay receipts in A/B. Gate receipt blind-receipt.json SHA 0969ff05b0c0c8c8ed5d184c562b6ee780b4f35db2b9d4eb885a439b8a381349. All artifacts sealed; no future use of these banks for tuning.

## Reproduction
Verify MANIFEST.sha256 and retained source/checkpoint/preregister digests first. Do not overwrite this evidence. In a new working copy, compile engine.cpp/audit.cpp/test.cpp with g++ -O3 -std=c++17, reconstruct A/B directories containing both checkpoints, replay.py, blind_control_verify.py. The run-admitted.sh script refuses existing raw evidence and regenerates the deterministic admitted bank results in a clean copy. The replay's legacy filename calibration.csv denotes the native score tape, not a new training calibration. For the sealed evidence, run only OPENBLAS_NUM_THREADS=1 python verify-blind.py in a disposable copy if auditing, and inspect Lean proof log. Source archive also contains the train-only candidate manifest.
