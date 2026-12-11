# Equal live token budget

Issue: https://github.com/CloudNative-urfu/dvarp-lab/issues/181

The owner authorized increasing the episode token budget equally for all three
agent models if Phi control still encountered token limits. The fixed 64-episode
control had zero model errors but 20 episode token limits at 24,000.
Raise the shared live default to 100,000 input-plus-output tokens per episode.
