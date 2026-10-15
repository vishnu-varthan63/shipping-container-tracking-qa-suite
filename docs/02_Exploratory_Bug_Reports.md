# Exploratory Testing Bug Reports (Ocean Cargo Tracking)
**Total Exploratory Bugs Found:** 8 (`2 P1 Blockers`, `4 P2 Majors`, `2 P3 Minors`)

| Bug ID | Area | Summary | Severity | Priority | Root Cause & Fix |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **EXP-01** | Milestone Sync | Delayed EDI webhook reverts container from `DISCHARGED` back to `LOADED_ON_VESSEL` | P1 (Blocker) | High | Enforced monotonic state-rank check before updating milestone |
| **EXP-02** | Webhook Idempotency | Duplicate `event_id` logs duplicate milestone rows on customer timeline | P1 (Blocker) | High | Added `processed_events` set check returning `DUPLICATE_IGNORED` |
| **EXP-03** | Timezone ETA | Transit duration prints negative hours when crossing `UTC+8` to `UTC+1` without UTC normalization | P2 (Major) | High | Normalized all port timestamps to UTC before computing duration |
| **EXP-04** | Container Search | Lowercase `mscu1234567` or leading/trailing spaces return `404 Not Found` | P2 (Major) | High | Normalized `.strip().upper()` before regex and lookup |
| **EXP-05** | Demurrage SLA | Day `5.0` boundary flagged as `DEMURRAGE_RISK` instead of Day `> 5` | P2 (Major) | Medium | Fixed comparison from `>= 5` to `> 5` |
| **EXP-06** | Customs Hold | Customs hold alert badge does not clear after `CUSTOMS_CLEARED` event | P2 (Major) | Medium | Reset `customs_hold = False` on `CUSTOMS_CLEARED` transition |
| **EXP-07** | Mobile UI (`375px`) | Vessel voyage table overflows horizontally on mobile screens | P3 (Minor) | Low | Added `overflow-x: auto` wrapper |
| **EXP-08** | Search UX | Empty search submit reloads page instead of showing inline validation prompt | P3 (Minor) | Low | Added `preventDefault()` + inline error label |
