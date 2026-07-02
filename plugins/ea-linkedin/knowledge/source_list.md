# External Idea Sources (Starter Set)

Sources the Idea Engine pulls from beyond Veronika's brain-dump. This file is the seed list — the canonical version lives in the Notion Source config DB (editable without code changes). Finalize with Veronika at kickoff.

## EA platform (highest weight after brain-dump)

- **URL:** https://electrification-academy.com
- **Sitemap:** https://electrification-academy.com/sitemap.xml (verify exists at kickoff)
- **Type:** platform
- **Default source weight:** 3
- **Discovery:** weekly sitemap diff; new/changed URLs surface as candidate ideas
- **Vendor directory:** https://electrification-academy.com/explore

## Industry newsletters

| Name | URL | Type | Default weight | Notes |
|---|---|---|---|---|
| BloombergNEF Pulse | https://about.bnef.com/blog/ | newsletter | 2 | Commercial battery market |
| Volta Foundation Battery Newsletter | https://volta.foundation/newsletter | newsletter | 2 | Technical battery research |
| Electrive | https://www.electrive.com/ | newsletter | 2 | Battery/EV industry trade |
| **TBD regulatory tracker** | TBD | regulatory | 2 | Pick at kickoff |
| **TBD commercial battery tracker** | TBD | newsletter | 2 | Pick at kickoff |

## LinkedIn accounts (manual tagging for v1)

5-10 specific people whose posts Veronika would credibly riff on. Veronika nominates at kickoff. Mechanism: she drops a LinkedIn URL into the Brain-dump tracker with source=linkedin_account_riff plus a one-sentence note on why it's worth riffing on.

Candidates to confirm with her:
- [TBD] specific OEM engineers
- [TBD] EU policy analysts
- [TBD] battery analysts (BNEF, Wood Mac, Benchmark Mineral Intelligence)
- [TBD] founders in adjacent companies (recycling, BMS, manufacturing)
- [TBD] researchers she respects

## Conference and event calendars

| Event | Type | Default weight | Approximate date | Notes |
|---|---|---|---|---|
| The Battery Show (North America) | calendar | 2 | October (Novi, MI) | Major US show |
| The Battery Show Europe | calendar | 2 | June (Stuttgart) | Major EU show |
| NAATBatt Annual | calendar | 2 | February | North American Advanced Batteries |
| AABC (Advanced Automotive Battery Conference) | calendar | 2 | January (NA) / June (EU) | Technical depth |
| The Battery Show Asia | calendar | 1 | March (Tokyo) | Asia presence |
| Veronika's speaking events | calendar | 3 | Variable | Her own keynotes/panels — high urgency posts |

Urgency scoring: event date inside 7 days = 3, inside 30 days = 2, inside 90 days = 1, beyond = 0. Post-event window of 7 days for retrospective posts.

## Regulatory feeds

| Source | URL | Type | Default weight | Notes |
|---|---|---|---|---|
| IRA / 30D / 45X implementation | TBD (DOE? IRS?) | regulatory | 2 | Pick canonical source at kickoff |
| EU Battery Regulation milestone tracker | TBD | regulatory | 2 | Pick at kickoff |
| US DOE battery announcements | TBD | regulatory | 1 | Lower weight, more noise |

## Relevance scoring vocabulary (Source Scanner Gates 1-2)

The Source Scanner reads these word lists during relevance scoring. Edit freely without touching code.

### Battery-domain anchor terms (Gate 1 — co-occurrence)

A topic-bucket keyword hit only counts if one of these anchors appears within 20 tokens. Filters out unrelated uses of ambiguous terms ("fire", "recall", "charging").

`battery`, `cell`, `pack`, `module`, `cathode`, `anode`, `electrolyte`, `separator`, `kWh`, `MWh`, `BMS`, `EV`, `electric vehicle`, `EVs`, `BEV`, `PHEV`, `grid storage`, `energy storage`, `lithium-ion`, `Li-ion`, `LFP`, `NMC`, `NCA`, `solid-state`, `sodium-ion`, `Na-ion`

### Negative filter — pure finance noise (Gate 2)

Headlines matching any of these get dropped unless paired with a permitted policy or technology term (below).

`price`, `priced`, `pricing`, `futures`, `stock`, `share price`, `IPO`, `earnings`, `analyst rating`, `quarterly`, `dividend`, `valuation`, `market cap`, `revenue`, `EBITDA`, `stock split`, `dilution`

### Permitted exception terms (rescues finance headlines)

If a finance-noise headline ALSO contains one of these, it can still qualify:

**Policy:** `IRA`, `subsidy`, `subsidies`, `tariff`, `Section 30D`, `Section 45X`, `Section 48C`, `EU Battery Regulation`, `battery passport`, `due diligence`, `IRA-compliant`

**Technology:** `chemistry`, `manufacturing`, `production cost`, `cost per kWh`, `gigafactory`, `cell production`, `dry coating`, `solid-state`, `sodium-ion`

### EA platform sitemap whitelist (Phase 2 path filter)

Only sitemap URLs matching these path prefixes generate Idea Backlog candidates. Other paths (vendor profiles, taxonomy nodes, admin pages) appear in the weekly platform activity summary only.

`/blog/`, `/insights/`, `/research/`, `/articles/`, `/news/`, `/case-studies/`

## Not included in v1 (deliberately)

- General trade press (Reuters, FT) — too broad, generates noise
- Academic preprints (arXiv, ChemRxiv) — slow and noisy for LinkedIn cadence
- Job postings as growth signal — interesting but not directly post-worthy
- Adjacent space (climate tech VC commentary, mining) — keep at low weight until performance fit confirmed
- Twitter/X feeds — manual tagging only

## Source maintenance

Reviewed at Veronika's monthly checkpoint. Sources producing zero good ideas in 90 days get deactivated (Active=false in Source config DB). New candidate sources get a 60-day trial with low weight (1) before elevation.

## Source health checks

The weekly Source scanner agent tracks per-source health:
- `Last fetched` date — flags any source not fetched in 14 days
- `Last useful idea generated` date — flags any source not producing an Idea Backlog entry in 60 days
- Both surface in Veronika's monthly checkpoint as "stale sources" candidates for deactivation
