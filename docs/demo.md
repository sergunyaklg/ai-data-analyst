# Demo Script

1. Generate deterministic fixtures.

   ```powershell
   python scripts\generate_demo_data.py
   ```

2. Run a metric lookup.

   ```powershell
   $env:PYTHONPATH="src"
   python -m ai_data_analyst.cli "Сколько было выручки за июнь?" --current-period 2026-06
   ```

3. Run contribution/root-cause style analysis.

   ```powershell
   python -m ai_data_analyst.cli "Какие партнёры дали основной вклад в падение выручки?" --current-period 2026-06 --baseline-period 2026-05
   ```

4. Inspect `runs/<run_id>/answer.json`, `analysis_plan.json`, `quality_checks.json`, and `queries/*.sql`.
