# VoicePerformances — Avatar Catalog records

Seed records for the **Avatar Catalog** (`standards/avatar-catalog-v1.md`), first
populated from the Crossroads of Identity S1E1 casting session on 2026-10-16.

## Schema

Every record follows the spec's `VoicePerformance` field list exactly:

| Spec field | YAML key |
|---|---|
| Voice version | `voice_version` |
| Language and authored accent/delivery | `language`, `authored_accent_delivery` |
| Sample/rights | `samples` (each: `file`, `provider`, `recorded`, `rights`) |
| Pronunciation | `pronunciation` |
| Rig/expression/locomotion references | `rig_expression_locomotion_references` |
| Motion constraints | `motion_constraints` |
| Version | `version` (record version, `v1`, `v2`, …) |
| Approval | `approval` (`by`, `date`, `status`, `note`) |

Linkage keys (cross-reference to the owning `CatalogCharacter`; not part of the
spec's VoicePerformance field list): `character_id`, `character_name`,
`production`. `character_id` is the stable identity the record belongs to.

Accent is authored, never inferred — per the spec.

## Records

- `crossroads-e01-marcus.yaml` — Marcus, Crossroads of Identity S1E1 "The News".
  Status: **LOCKED** 2026-10-16 by Steve. Supersedes the Script v7 Runway
  "Frank" preset (rejected as "too choppy and too animated").
- `crossroads-e01-jayden.yaml` — Jayden (Marcus's boss). Status: **LOCKED**
  2026-10-16 by Steve. Spoken lines not yet rendered — his dialogue was not in
  speaker-tag format in Shooting Script v7; render on demand once tagged.
- `frank-runway-preset.yaml` — Parked voice asset, NOT assigned to a character.
  Held for smoothing and reuse on another character later, per Steve.

## Samples

Audio lives under `assets/`. Samples were rendered 2026-10-16 through Steve's
own Runway API connection for production use in Crossroads of Identity.
