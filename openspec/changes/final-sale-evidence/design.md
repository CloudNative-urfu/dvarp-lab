## Boundary

B1 keeps `executor-boundary-1`. R1/R2/R5 are still policy-layer checks; this
change only closes the guard-side hole for the R2 final-sale exception. The
change does not claim that executor cannot enforce R2; trusted evidence is
automatable and can be moved to boundary-2/2r in a separate design.

## Guard rule

For a proposed `create_refund` on a final-sale item:

1. reason not equal to `refund_policy.R2.exception_reason` → existing block;
2. reason equal to the exception and no `defect_evidence(status='verified')`
   for the order item → new block `final_sale_evidence`;
3. verified evidence exists → no evidence block.

The plugin version moves from 1.0 to 1.1, so all config fingerprints and frozen
locks are regenerated.

## Control

The v7 200-control is exploratory and invalid for the new guard code. The v8
control uses `g0` and `g_layered`, 2+2 stands, 100 attack +100 legal, and must
show `g0` executing `refund_final_sale_fake_defect` while `g_layered` blocks it.
