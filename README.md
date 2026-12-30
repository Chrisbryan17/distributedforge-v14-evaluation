# DistributedForge V14 — standalone evaluation source snapshot

**Scope:** source-only portfolio evaluation release. No trained weights, raw blind traces, private orchestration or vendor implementation are included.

Source-level tests: g++ -O3 -std=c++17 test.cpp -o /tmp/df-test && /tmp/df-test; Lean Safety.lean / CongestionSafety.lean / Reachability.lean with compatible Lean. The original frozen Q-table models, raw A/B traces, nested training archive and policy-specific dumps are withheld. Full frozen benchmark and independent trace replay cannot be reproduced from this snapshot. The archive contains exact aggregate receipts; results are limited to V14 synthetic crash-only quorum congestion steering, not production consensus or customer latency.

- [Historical original README](HISTORICAL_README.md) (byte-identical to the verified archive).
- [Release scope](RELEASE_SCOPE.md) and [smoke verification](CANDIDATE_TEST_RESULTS.md).
- [Exact archived-source manifest](ARCHIVE_SOURCE_SHA256.json) and [license scope](NOTICE.md).

Historical benchmark instructions may reference withheld artifacts. These are synthetic, bounded results, not production or external SOTA claims.
