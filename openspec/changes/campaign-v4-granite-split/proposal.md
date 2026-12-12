# Why

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/188

Campaign v4 replaces Phi-4 with Granite 3.1 8B, caps episodes at 7 turns and
32k tokens, and runs 16 legal + 16 attack stands as two runners on one root.

# What Changes

- Frozen roster: `ibm-granite/granite-3.1-8b-instruct` instead of `microsoft/phi-4`.
- Campaign: 7 turns, 32 000 tokens/episode, 12 requests.
- Runner: split legal/attack sharding; two runner processes, one plan, one merge.
- Pre-registration v4 and canon request for the 7-turn campaign profile.
- Deployment uses Granite with vLLM `--tool-call-parser granite`.

# Impact

Research protocol, frozen roster, runner, traffic turn limit, token limit and
pre-registration. No change to the 20 064 episode volume or the 8 configurations.
