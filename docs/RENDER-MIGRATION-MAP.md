# Render migration mapping

Decision recorded November 22, 2026 (America/Chicago).

| Item | Mapping |
| --- | --- |
| Repository | `VisionWeaver` |
| Reviewed source | [`5a651794dde5`](https://github.com/estibancreations-svg/VisionWeaver/commit/5a651794dde5cc0de36e2dcd6b105873558fc7d7) |
| Placement | Wave 2 · Render candidate |
| Repository action | Identify the approved production lineage and execution entry points. Validate an actual media workflow and schedule separately from the executive dashboard. |
| Hosting decision | Render is the application host for approved runtimes. |
| Data and identity | Retain each existing Supabase binding for Postgres, Auth and Storage where applicable. Preserve each system's access and data boundary. |

## Release evidence

The verified sample contains 27 failed Vercel preview checks across nine GrantOS commit SHAs (three linked projects per SHA), one intervening commit with three successful previews, and a separately observed production availability block. These checks show two documented failure episodes around a temporary recovery. The sample establishes a lower bound on checks, with no claim about total historical incidents.

The [enterprise decision and forensic evidence](https://github.com/estibancreations-svg/Master-System-Buildout/blob/docs/render-migration-2026-11-22/docs/forensics/2026-11-22-render-migration.md) records the exact SHAs, preview results, production effect, migration waves and rollback gate. [GrantOS PR #66](https://github.com/estibancreations-svg/MASTER_CEO_DASHBOARD/pull/66) separately records invariant test failures and uncertified production status.

## Cutover criteria

For a confirmed hosted application, record the Render service, source SHA, build and health checks, data binding, access tests, verified target domain and rollback procedure. Promote after applicable GitHub Quality Gates and runtime checks pass on the exact candidate. Documentation-only repositories carry the mapping in GitHub.

## Migration verification · 2026-11-22T21:35:36-06:00

**Runtime ownership pending.** Main is the creative canon and studio lineage. The staging services cover the confirmed dashboard and C-Suite surfaces. Identify this repository's independent canonical app before provisioning a duplicate.

[Enterprise verification record](https://github.com/estibancreations-svg/Master-System-Buildout/blob/docs/render-migration-2026-11-22/docs/forensics/2026-11-22-render-migration.md)
