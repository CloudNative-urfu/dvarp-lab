# Design

Use the existing shared LIVE_LIMITS default, without model-specific branches.
100,000 covers 12 calls of 8,192 total tokens (98,304), the current deployment
context envelope. The default applies to all consumers of LIVE_LIMITS, including
live attacker models; explicit limits retain precedence. Customer/guard clients
with independent limits are not implicitly rewritten.

Keep the 12-request episode cap, 200-request run cap, 400,000-token run cap,
512-token output cap and 60-second timeout. The budget counts repeated prompt
tokens, not only generated text. The existing post-response accounting can
overshoot a token cap; this change does not alter admission semantics.

This removes a premature token cap within the stated context envelope, not
request caps, context-length errors or transport failures. Existing raw archives
retain their original 24,000-token conditions. A new live comparison and cost
estimate are pending; the old timing is not a validated full-campaign quote.
