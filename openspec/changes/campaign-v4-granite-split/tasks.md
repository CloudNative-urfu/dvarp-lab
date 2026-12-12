# Tasks

## Implementation

- [x] Replace Phi with Granite 3.1 8B in frozen roster and lock.
- [x] Set campaign budget to 7 and legal `MAX_TURNS` to 7.
- [x] Raise live episode token budget to 32 000.
- [x] Add split-leg planning and two-runner flags to `scripts/stands.py`.
- [x] Add split-leg sharding test.
- [x] Update pre-registration to v4.
- [x] Add canon request for the 7-turn campaign profile.
- [x] Add openspec delta.

## Validation

- [x] Targeted pytest for stands/campaign/traffic.
- [x] Full pytest: 659 passed, 11 skipped, 22 subtests.
- [x] `openspec validate --all`: 78 passed.
- [ ] 600 server control on the new profile (200/model: 100 attack + 100 legal).
- [ ] Freeze tag after 600 control.
