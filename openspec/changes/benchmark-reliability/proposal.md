# Benchmark reliability

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/181

The1000-episode run produced163 Phi transport failures. All occurred60.007–60.062
seconds after the preceding journal event, matching the60-second client timeout.
The server queue reached30 requests and the local runner swapped heavily.
The owner requested fixes before another rental. Preserve the failed dataset.

Add bounded error diagnostics, stop collection on detected model failures and
make resource checks enforceable for a lower-concurrency benchmark profile.
