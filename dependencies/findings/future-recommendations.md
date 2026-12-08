# Follow-up decisions

1. Define the supported independent operating mode first. Specify inference, auxiliary routes, cold installation, offline provisioning, updater ownership and which hosted features remain available.
2. Write separate configuration inventories for local-only, bring-your-own-provider, and managed modes. Identify which actions opt into data transfer, where credentials are stored, and what failure copy should say for each provider or service.
3. Plan a versioned docs index and local bundle before changing agent guidance. Keep attribution to original Hermes source and distinguish the current product's documents from upstream advice.
4. Decide which Portal-coupled product surfaces to retire, retain or replace. Account grants, billing, hosted machine identity, free inference and diagnostics need different contracts. Coordinate replacements with the applicable auth and security controls.
5. Design release ownership as a whole. Include signed installers, recovery paths, digest pins, channels, public feeds, platform entitlements and key rotation. Preserve integrity verification when changing origins.
6. Establish catalog and skill metadata ownership, recall freshness, and approval for third-party code execution. Pin repositories and review credentials and permissions independently of whether an entry is visible in a catalog.

## Evidence still needed outside this audit

- A consented representative session trace to confirm which tool and documented URL an observed self-help answer uses.
- Deployment-specific config and credential scopes to determine actual endpoints and mandatory scope.
- Runtime validation of offline startup, hosted route failure behavior, native platform packages and independent updates in a separately authorized phase.
- Publisher settings and current service contracts for OAuth clients, billing, hosted clouds, mirrors and signing. The source records defaults and client assumptions.
