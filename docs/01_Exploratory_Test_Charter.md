# Exploratory Test Charter — Ocean Cargo & Container Tracking Portal
**Charter ID:** `ETC-SHIP-2026-01` | **Role:** Application Test Engineer | **Domain:** Maritime Shipping & Logistics

## Mission
Explore and uncover high-risk functional, timezone, webhook, and input-validation defects across an ocean container tracking and Bill of Lading (`B/L`) portal using session-based exploratory testing.

## Test Areas & Heuristics
1. **Container & B/L Search Input (`SFDIPOT` Data & Boundaries):**
   - ISO 6346 container IDs (`MSCU1234567`: 4 uppercase letters + 7 digits), lowercase normalization, trailing whitespace, 10-char vs 12-char bounds, special characters.
2. **Cross-Timezone Vessel ETA Calculations:**
   - Origin port (`Shanghai UTC+8`), transshipment (`Singapore UTC+8`), destination (`Chennai UTC+5:30` / `Rotterdam UTC+1`). Verify ETA delta never turns negative across daylight-saving or dateline boundaries.
3. **AIS / EDI Milestone Webhook State Machine:**
   - Valid sequence: `BOOKED -> GATE_IN -> LOADED_ON_VESSEL -> TRANSSHIPMENT -> DISCHARGED -> CUSTOMS_CLEARED -> DELIVERED`.
   - Test duplicate `event_id` idempotency and reject out-of-order retrogressions (e.g., `LOADED` arriving after `DISCHARGED`).
4. **Demurrage Free-Time & Customs Hold Alerts:**
   - Verify free-time SLA (`<= 5 days` post-discharge = `ON_TIME`, `> 5 days` without gate-out = `DEMURRAGE_RISK`).
5. **Responsive Mobile (`375px`) & Slow-Network UX:**
   - Verify container milestone tables do not overflow horizontally and loading spinners appear cleanly on throttled connections.
