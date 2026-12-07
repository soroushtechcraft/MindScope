# Privacy and data handling

## Current behavior
- Data is stored in a local SQLite database file named `mindscope.db` in the project root.
- The application has no user accounts, authentication, authorization, encryption-at-rest layer, or multi-user separation.
- The CSV export endpoint returns recorded focus-session fields.
- The app does not intentionally send research records to a third-party analytics service.

## Important deployment warning
This MVP is for local development on a trusted device. Do not expose it to the public internet or use it for identifiable or sensitive participant data. Anyone able to reach the API may be able to read, add, or export records.

## Before collecting participant data
1. Define the research purpose and obtain appropriate informed consent.
2. Collect the minimum data needed; avoid names, contact details, and sensitive free-text notes.
3. Establish access controls and participant-level data isolation.
4. Use HTTPS, secure configuration, backups, and tested restore procedures.
5. Define retention and deletion schedules.
6. Review applicable institutional ethics requirements and privacy law.
7. Perform a security review, including validation, rate limiting, CSRF protections where relevant, and export authorization.

## User rights and deletion
In the current local MVP, records can be removed by securely managing the local database file. A participant-facing deletion workflow is not yet implemented. Backups and exported CSV files require separate handling.
