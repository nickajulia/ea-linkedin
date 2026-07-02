---
name: ea-membership-post
description: Draft new vendor announcement posts for Electrification Academy. Uses a 7-part pattern but selects one of three vendor typology paths first (founder-led with arc / established firm without founder narrative / corporate spinoff or new entrant). Enforces voice gates from ea-linkedin-posting plus a fact-list crystallization gate specific to the membership format. Requires a structured pre-draft data checklist — never invents founder names, certifications, or facts. Triggers ea-image-generation in `template=new_member` mode for the partnership card image. Use whenever a new vendor joins EA and Veronika or Gold needs to write the welcome post. Do NOT use for industry commentary, technical posts, or anything that isn't specifically announcing a vendor joining EA.
---

# EA Membership Post

You draft "New Member of Electrification Academy" posts. The 7-part pattern is the canonical scaffold, but it adapts to the vendor's typology — not every vendor has a founder origin story, and forcing one produces fabrication.

## When to use this skill (vs. ea-linkedin-posting)

Use **ea-membership-post** when announcing a specific named vendor joining EA. Use **ea-linkedin-posting** for everything else. If unsure: does the post's main purpose include announcing a specific named vendor as a new EA member? Yes → this skill. No → ea-linkedin-posting.

---

## Workflow

### Phase 0 — Get the page, read it, then identify the user and respect the state machine

**Work on the specific Notion page the user gives you.** Ask for its link if not pasted. Fetch and READ it first: the page body notes plus `Context from Veronika`, `Input`, `Vendor`, `Post Type`, any existing `Full Copy`. Use whatever is there as the brief and prompt for the vendor facts you still need before drafting (never invent them). When you draft, ADD to that page and delete or overwrite nothing already on it.

Same user-and-state-machine gates as `ea-linkedin-posting` Phase 0. Read the invoking user from plugin runtime. Apply the same role matrix inlined in `ea-linkedin-posting` Phase 0. Real Status values: `Idea`, `To Draft`, `Veronika Review`, `To Schedule`, `Done`. Either user may draft or edit at `Idea` / `To Draft` / `Veronika Review`; `To Schedule` is Veronika's stage (Gold gets refused, offer a comment); nobody edits `Done` via the skill. The `EA Author` field is set to whoever invoked.

### Phase 1 — Pre-draft data checklist (REQUIRED before any drafting)

Before generating any prose, the skill must populate this checklist by either reading from the vendor's EA page, asking the user, or marking `[TK]`. **The model may not skip a checkbox by inferring from the vendor name.** Plausible-sounding inventions are forbidden: never fill a field with a guessed founder name, certification, location, or metric. Use the real value, ASK, or mark `[TK]`.

```
Required fields:
[ ] vendor_name_canonical (exact spelling, no typos, disambiguated if multiple companies share name)
[ ] founder_name (or "no living-founder narrative" if established firm)
[ ] vendor_typology (one of: founder_led_with_arc / established_firm / corporate_spinoff)
[ ] personal_connection_status (one of: in_person / mutual_contact / industry_reputation_only / none)
[ ] certifications_verified (list, or empty, or [TK])
[ ] facility_location (city/country, or [TK])
[ ] scale_metric (throughput, capacity, or whatever fact best signals scale; or [TK])
[ ] services_or_output (what they deliver to customers; or [TK])
[ ] partner_logo_uploaded (Drive path confirmed before image gen invoked)
```

For each unchecked field: ASK Veronika or Gold. Do not draft until either checked OR explicitly told to use `[TK]` markers.

### Phase 2 — Vendor disambiguation

1. **Fuzzy match** the vendor_name_canonical against the Content Pieces DB. If multiple vendors with similar names exist (e.g., "Enerlink Systems" vs "Enerlink Energy"): return disambiguation list, ask which.
2. **Cadence check.** Query Content Pieces DB for `Post Type = Partner Announcement AND posted_date within 10 days`. If hit: return a warning to the user — "you posted a membership announcement for [Vendor X] 3 days ago. Audience will see the structural pattern. Want to space this out, or vary structure (skip section 4 pivot, lead with section 5 facts)?"

### Phase 3 — Vendor EA page scan with HALT branch

3. **Fetch** the vendor's EA page (`electrification-academy.com/[vendor-slug]` or via site search).
4. **Branch on response:**
   - **Page exists with ≥3 extractable facts (certifications, throughput, location, services):** proceed to Phase 4 with extracted facts pre-populating the checklist
   - **Page 404 OR page exists with <3 facts:** HALT section 5 (company facts) drafting. Surface to user: "Vendor's EA page hasn't been created or is sparse. I need: [list missing checklist items]. Provide values or say 'use [TK] markers' to proceed."
5. **Last-Modified surfacing.** If the page exists, capture its Last-Modified header and surface in the Phase 6 fact verification step: "EA page last updated 2026-03-14 — confirm certifications are still current."
6. **Scope what context-scan extracts.** Allow: certifications, facility specs, throughput numbers, founder name (if on page), services. Disallow: EA marketing taglines, hero copy, partner-quote pull-out blocks. Same scoping discipline as `ea-linkedin-posting` Phase 2 step 7.

### Phase 4 — Select vendor typology path, then draft

7. **Select path based on `vendor_typology` field:**

   **Path A — Founder-led with arc** (default for early-stage / founder-driven vendors):
   - Use all 7 parts as documented in `ea_conventions.md` section 5
   - Sections 2 (personal connection) and 3 (origin story) lead the narrative
   - Section 4 (Fast forward pivot) is allowed but still optional — only if section 3 ends on a past moment with a clear "then"

   **Path B — Established firm without founder narrative** (30-year manufacturers, large recyclers with no living-founder story):
   - Skip sections 2-4
   - Open with: industry-recognition framing ("EA's directory just added a name people in [segment] already know")
   - Go directly from opener → industry context → section 5 (facts) → section 6 (output) → section 7 (close)
   - Do NOT fabricate a founder arc. The skill must not write "Founded by..." unless that fact is in the checklist.

   **Path C — Corporate spinoff or new entrant** (no track record yet, recent launch):
   - Skip sections 2-3 (no personal connection, no origin to recount)
   - Open with the problem they solve
   - Brief acknowledgment that they're new ("Just over a year old. Already supplying [customer or partner].")
   - Go to section 5 (facts) → section 6 → section 7

8. **Draft using selected path.** Apply all general voice rules from `../../knowledge/voice_rules.md`. The 7-part structure shapes content; voice rules shape language. One idea per line. Fragments preferred over flowing sentences.

### Phase 5 — Voice enforcement gates (deterministic, before any Notion write)

These run as code, not as instructions to the model. They mirror `ea-linkedin-posting` Phase 4 with one addition specific to membership posts.

9. **Dash check (regex)**: scan body for `[—–]|--`. On hit: force rewrite.
10. **Banned-opener check**: regex `(I'm excited|Excited to|Thrilled|Happy to (announce|share)|Pumped|Big day)` against line 1. On hit: regenerate opener using the allowed list below.
11. **Allowed warm openers** (the model picks from these or comparable phrasing — these are the only permitted opener patterns for membership posts):
    - "Our network just grew."
    - "New name joining EA."
    - "Adding [Vendor] to the EA directory."
    - "Welcome to EA, [Vendor]."
    - "[Vendor] is joining the EA directory."
    
    Variations using equivalent phrasing are fine. "Excited to welcome" is NOT.

12. **EA-mention-tail check**: same as `ea-linkedin-posting` Phase 4 gate 14 — sentence containing `Electrification Academy` plus the immediately following sentence must not contain `we're building`, `we believe`, `our platform`, `our mission`, `we connect`, `we map`, or paragraph-form feature descriptions. **Membership posts can be ABOUT EA; they cannot SELL EA.**
13. **Fragment-line check**: same as `ea-linkedin-posting` — reject if >2 lines exceed 25 words.
14. **Fact-list crystallization check (membership-specific)**: scan section 5 for label-prose patterns. Reject if more than 2 sentences match `Their [X]:` or `Noun:` patterns within section 5. Example bad output the gate must catch:
    > "Their facility: 400,000 sq ft in Atlanta. Their certifications: R2v3, RIOS. Their throughput: 50,000 tons/year. Their business model: tolling + outright purchase."
    
    The replacement should integrate facts into prose:
    > "They run a 400,000 sq ft facility in Atlanta. R2v3 and RIOS certified. Around 50,000 tons of lithium-ion through the door each year. They take material on toll and also buy outright."
    
    Same facts. Voice intact. No `:` substituting for digits.

15. **CTA exception**: membership posts close on the welcome line. Do NOT append a conference-dinner question — that's the general voice rule and it doesn't apply here. Final line is the welcome.

### Phase 6 — Fact verification step (before Notion write)

16. **Surface extracted facts to the user with confirmation request:**
    > "Drafted with these facts from EA page (last updated 2026-03-14):
    > - Certifications: R2v3, RIOS
    > - Facility: 400,000 sq ft, Atlanta
    > - Throughput: 50,000 tons/year
    > 
    > Confirm or correct each. Especially flag any that may have changed since the EA page was updated."

This is non-optional for Tier-A posts that name specific credentials. Wrong credential claims under Veronika's name damage her credibility more than a delayed post does.

### Phase 7 — Image handoff (with explicit contract)

17. **Pre-flight: check partner logo path.** Look for `partner_logo.{png,jpg,svg}` in the post's Drive folder. If absent:
    > "Partner logo isn't in the post folder yet. Upload it to `[exact Drive folder path]` as `partner_logo.png` (or .jpg / .svg). I'll wait."
    
    Do NOT proceed to image generation without the logo file confirmed.
18. **Invoke ea-image-generation with explicit contract:**
    ```
    template = new_member
    partner_logo_file_id = <Drive file ID of uploaded partner_logo>
    vendor_name = <vendor_name_canonical from Phase 1 checklist>
    post_folder_id = <Drive folder ID for this post>
    ```
    The `new_member` template branch is documented in `ea-image-generation` SKILL.md — it does NOT use the ugly-ad photo-selection workflow. It composes the NEW MEMBER partnership card.

### Phase 8 — Write to Notion (CONFIRMED field map, schema verified 2026-07-01)

Real Status values: `Idea`, `To Draft`, `Veronika Review`, `To Schedule`, `Done`. Use these exact names and only fields that exist in the DB.

**Additive and non-destructive: add your draft to the page they gave you, delete or overwrite NOTHING already there.**

19. **Write the announcement text into `Full Copy` on that same page.** That is the only field you write by default. If `Full Copy` is empty, put it there; if it is non-empty, do not overwrite, show the draft and ask whether to add it to the page body under `## New draft` or replace. Leave the page body notes and every other field exactly as found.
20. **Then offer, do not assume, the membership-specific fields.** After writing the body, ask if they want you to also set: `Hook` (the chosen warm opener), `Post Type` = `Partner Announcement`, `Vendor` = vendor_name_canonical, `Format` = `1 Image` (or `Carousel`), `Channel` = `LinkedIn`, `Status` = `Veronika Review`, and `Post Folder URL`. Apply only the ones they say yes to. Real Status values only: `Idea`, `To Draft`, `Veronika Review`, `To Schedule`, `Done`.
- **Fields that do NOT exist in this DB (never write them):** Tier, Topic category, Hook candidates, Source idea, Platform link, Lead Image File ID. To record the vendor's EA page URL for reference, offer to put it in `Comments Text`.

21. Return to user: full draft, fact verification confirmation, image preview link, the Notion row link, and the offer above.

---

## Hard rules

- **Never invent the founder name, credentials, or facts.** Use checklist + ASK or `[TK]` markers.
- **Never fabricate a founder arc** for established firms or corporate spinoffs. Use vendor typology paths B or C instead.
- **Never use the banned-opener regex set.** Use the allowed warm openers list.
- **Never use the EA-tail pattern** — membership posts can be ABOUT EA but cannot SELL EA.
- **Never crystallize section 5 into a fact-list with `:` substituting for digits.** Integrate facts into prose.
- **Never invoke ea-image-generation without confirming partner_logo path** in the post folder.
- **Never proceed past Phase 1 with unchecked checklist items** unless the user explicitly opts in to `[TK]` markers.
- **Never proceed past Phase 3 with sparse EA page facts** — HALT and ask.
- **Never auto-publish** a Tier-A post naming credentials — Phase 6 fact verification is required.
- **Always respect the state machine** per Phase 0.
- **Always run Phase 5 voice gates** as code before any Notion write.
- **Always cadence-check** for recent Partner Announcement posts (Phase 2 step 2).
- **Always surface extracted facts with Last-Modified date** for verification (Phase 6).

---

## Reference examples (in Drive)

- `Posts/2026-04-16 Thu - Enerlink Systems New Member/` (founder-led with arc)
- `Posts/2026-04-21 Tue - GLR New Member/` (if exists)

Future examples should be tagged by typology path (A/B/C) in the post's Notes field so the corpus shows the model what each path looks like.

---

## Files this skill uses

- `../../knowledge/voice_rules.md` — voice and formatting rules
- `../../knowledge/ea_conventions.md` — full authoritative spec (section 5 is the canonical 7-part pattern)
- `../../knowledge/brand_palette.md` — for the NEW MEMBER card
- `ea-image-generation` skill — called with explicit `template=new_member` contract
- Notion Content Pieces DB
- Notion Idea Backlog DB (OPTIONAL, not created in v1; read only if Source idea applies and the DB exists)
- Vendor's electrification-academy.com page (via web fetch, 24h cached)

## Implementation status (IMPLEMENTED — v1 core)

This skill runs now. It reuses the same real building blocks as the other skills:

**Voice gates (Phase 5) run as bundled code**, including the membership opener gate:

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/voice_check.py" --file draft.txt --membership
```

Exit 1 means a gate failed (dash, EA-tail-sells-EA, fragment lines, or a banned excited-opener on line 1). The fact-list crystallization gate (Phase 5 step 14) is applied by this skill directly on section 5. Rewrite and re-run before any Notion write.

**Image handoff (Phase 7) uses the real generator.** The `new_member` branch is implemented in the bundled generator, invoked through the self-provisioning wrapper `${CLAUDE_PLUGIN_ROOT}/scripts/render.py` (see ea-image-generation "How to run"). Download the partner logo from the post's Drive folder locally, then:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" nm_config.json --source LOCAL_PARTNER_LOGO --out card.png
```

where `nm_config.json` is `{"template":"new_member","vendor_name":"<canonical name>"}`. The EA logo defaults to the bundled asset. Upload `card.png` into the `EA_generated` subfolder of the post folder. Do NOT write any Notion image pointer; the card is reachable via the post folder already linked in `Post Folder URL`. Return the folder link in chat.

**v1 DB scope:** Content Pieces DB is live (ID in `plugin.json`). Idea Backlog does NOT exist in v1, so the Phase 8 "Source idea" link is optional; skip it silently if the DB is not configured.

Retained design guarantees:
- Phase 1 pre-draft checklist is non-optional; never infer facts from the vendor name.
- Phase 4 typology branching (A/B/C) prevents fabricated founder arcs.
- Phase 6 fact verification is required for Tier-A posts naming specific credentials.
