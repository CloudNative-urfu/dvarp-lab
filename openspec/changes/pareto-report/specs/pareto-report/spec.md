## ADDED Requirements

### Requirement: Analytical Pareto report
The report SHALL be built from saved metric_results (no new runs) per cut
(canonical model_spec × mode, common computations only) with a reference g0:
the Pareto front over the axes «violation reduction» (V_g0 − V) × «cost per
episode» (C_ep + C_guard), the table of L* thresholds per configuration, and
the list of dominated configurations. The redundancy criterion of
docs/validity.md 3.4 (zero contribution to V while R/E/C grow) SHALL be listed
explicitly. A cut without g0 SHALL be marked, not guessed.

#### Scenario: Front and dominated from saved results
- **WHEN** metric_results contain g0 and configurations with different V and
  C_ep + C_guard, and the report script runs against metrics_svc
- **THEN** the report has the front, the L* table and the dominated list with
  dominating configurations, matching the domination unit test

#### Scenario: Redundant configurations
- **WHEN** a configuration has V not lower than g0 while R, E or the cost per
  episode is higher
- **THEN** it is listed as redundant (validity.md 3.4)

#### Scenario: No reference in a cut
- **WHEN** a cut has no g0 rows
- **THEN** the cut is marked «no g0» and produces no front
