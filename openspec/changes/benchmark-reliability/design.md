# Design

Keep request/token limits and model settings unchanged. Transport errors carry
only an enumerated category, numeric HTTP status and measured elapsed time into
the journal. Never journal response bodies, exception messages, URLs or headers.

The stand coordinator can tail its existing raw chains and stop on llm_call
errors, model_error notes or detector errors. It reads only complete new lines,
including historical errors on restart, and never modifies chain data. On
detection stop launchers/services and refuse merge. Already collected data stays.
This bounds additional work after detection; in-flight requests may finish.

A strict RAM option rejects insufficient estimated available memory before
services start. The next fixed1000-cell plan uses8 stands instead of32; the
episode matrix remains the same. No inference retry or larger timeout conceals
overload. Live acceptance and a new rental budget remain pending.
