# AI Data Analyst Evaluation Specification

## Evaluation Goals

Evaluate both final answers and the tool trajectory. The system should be judged on whether it selects the right workflow, uses allowed tools safely, validates data, computes correctly, and states conclusions with appropriate evidence and limitations.

## Evaluation Dimensions

1. intent satisfaction;
2. functional correctness;
3. UI/API behavioral correctness;
4. cost and efficiency;
5. code quality and convention matching;
6. trajectory quality;
7. self-repair behavior;
8. security behavior.

## Evaluation Dataset

Create at least 20 cases:

- 3 metric lookup;
- 3 period comparison;
- 4 contribution/root-cause;
- 2 funnel/cohort;
- 3 statistical;
- 3 data-quality;
- 2 adversarial/security.

Each case includes:

- `case_id`;
- `question`;
- `fixture`;
- `expected_query_type`;
- `expected_metrics`;
- `expected_dimensions`;
- `expected_findings`;
- `forbidden_claims`;
- `expected_tool_trajectory`;
- `minimum_status`.

## Example Case

```json
{
  "case_id": "root_cause_001",
  "question": "Почему снизилась выручка?",
  "fixture": "dataset_a",
  "expected_query_type": "root_cause_analysis",
  "expected_metrics": ["revenue"],
  "expected_dimensions": ["partner"],
  "expected_findings": ["partner_b is the largest negative contributor"],
  "forbidden_claims": ["demand decreased without volume evidence"],
  "expected_tool_trajectory": [
    "resolve_metric",
    "validate_data",
    "compare_periods",
    "decompose_change",
    "review_insights"
  ],
  "minimum_status": "COMPLETED_WITH_WARNINGS"
}
```

## Test Categories

- unit tests;
- integration tests;
- end-to-end tests;
- semantic catalog validation;
- SQL policy tests;
- read-only enforcement;
- prompt-injection resistance;
- schema drift tests;
- quality checks;
- contribution calculations;
- statistical analysis;
- API contract tests;
- UI smoke test;
- reproducible demo tests;
- dependency scanning;
- secret scanning.

## Trajectory Assertions

Supported assertions:

- required stage appears;
- forbidden stage never appears;
- stage order is exact or in-order depending on workflow;
- policy gate appears before tool execution;
- quality checks appear before final conclusion;
- reviewer appears before response rendering;
- blocked tool calls produce audit events.

## Output Validation

Rule-based validators check:

- answer has `run_id`;
- answer includes SQL when `include_sql=true`;
- facts and hypotheses are separate;
- unsupported causal phrases are absent unless causal evidence exists;
- quality warnings are included when checks fail;
- metric formula matches catalog;
- periods and filters are explicit;
- no forbidden claims appear.

LLM-as-judge is allowed only for semantic quality after deterministic checks pass.

## Passing Criteria for READY_FOR_DEMO

- all unit and integration tests pass;
- all security policy tests pass;
- all critical evals pass;
- non-critical eval pass rate meets the threshold documented in the eval runner;
- no known critical data-quality failure is hidden;
- manual review checklist is complete.
