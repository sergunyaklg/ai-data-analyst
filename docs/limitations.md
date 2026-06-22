# Limitations

- Demo mode uses synthetic CSV fixtures.
- The SQL is validated and stored as read-only evidence, while local demo calculations run in Python over CSV rows.
- Production ClickHouse execution is intentionally not enabled without private read-only configuration.
- The statistical MVP implements a two-proportion z-test for approval-rate changes only.
- Causal explanations are not claimed; segment decompositions are reported as facts and hypotheses.
