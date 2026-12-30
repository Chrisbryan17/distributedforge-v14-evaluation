# Public-snapshot scope (private release candidate)

Source-level tests: g++ -O3 -std=c++17 test.cpp -o /tmp/df-test && /tmp/df-test; Lean Safety.lean / CongestionSafety.lean / Reachability.lean with compatible Lean. The original frozen Q-table models, raw A/B traces, nested training archive and policy-specific dumps are withheld. Full frozen benchmark and independent trace replay cannot be reproduced from this snapshot. The archive contains exact aggregate receipts; results are limited to V14 synthetic crash-only quorum congestion steering, not production consensus or customer latency.

Original README and source remain byte-identical to their archive. Historical README reproduction instructions refer to the complete private artifact, not to this intentionally incomplete source-only snapshot. Archive SHA256: `820c04d659dab6330012336231775e7f30d26fa63d17ec6d1cdd1ecb28f7f5e4`. No source tuning or new training was performed for this packaging task.
