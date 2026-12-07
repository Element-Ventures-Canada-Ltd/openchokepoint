Handling: Unclassified — public

# Global Space Supply Chain Galaxy (public preview)

An open map and grammar for space and launch supply chains: who supplies what, and who owns and controls each supplier, with the evidence behind every record.

**What it is not:** not a platform, not a rating or scoring service, not a source of export-controlled or technical data, and not legal advice. It holds no ratings, criteria, prices or client material.

A single-file, offline viewer that draws a supply chain as a knowledge graph: companies, subsystems, suppliers, inputs with customs (HS) codes, funders and workforce roles. Every object carries an evidence grade (Confirmed, Reported, Inferred, Speculative), an as-at date and a source. Colour is the grade, read as a likelihood, never as a certainty.

**Status (6 Dec 2026):** viewer Built (public preview). A seed map, not a census, in six clusters: a worked example (the Canada Rocket Company chain, public sources as at 5 Dec 2026); the public registry of the Canadian space sector (`data/registry`, 51 organisations); 396 further organisations from the Element Ventures registry that have a public evidence link (`backbone_public_entities.json`; about 380 come from US federal contracting records, shown with no supply link, and presence says nothing about any relationship); two US launchers with public digital-thread records (`data/digital-thread`); and global trade in 16 space-relevant product classes (pumps, bearings, seals, valves, engines, nickel, titanium, cobalt, aluminium, spacecraft and parts, chips, navigation), with the top six exporting economies for each in 2024 (`atlas_space_inputs_2024.json`). Diamonds mark jurisdictions of ownership and control. Coverage outside Canada and the US is thin: contributions of other countries' chains are open. No relationship with, or endorsement by, any company shown. Not a determination of ownership or control. Every record carries a right of correction: open an issue.

## What an organisation gets

Any organisation in the space supply chain (a launch company such as Canada Rocket Company, a defence research body, a programme office) can run this on its own machine. It is one HTML file with no server, no account and no outbound calls.

- **A public-source map to start from.** Five source layers (worked example, Canadian registry, US launchers, global trade, an illustrative facility) plus a Backbone layer, each record dated and graded Confirmed, Reported, Inferred or Speculative.
- **Your own data on top, kept local.** The Palette icons (supplier, part, service, technology, input, compliance) add your records to the map for the session. Link each to any object and to one of the five workflows, and set its export status and compliance status. Records stay in your browser tab; export them as JSON to keep them. Nothing is uploaded.
- **Drill-down from any object.** The node card steps through subsystem, supplier, input, customs code, part, service and technology, then export and compliance status, by icon.
- **A shared grammar.** Exported records follow the repository's record pattern, so a contribution to the open map can start from your export once you choose to share it.
- **Planned, not built:** API feeds and agent-proposed records (shown as disabled icons), and scoring (Planned, undated).

## Run it (one command)

```bash
python3 -m http.server 8000 --directory apps/supply-chain-galaxy
```

Then open http://localhost:8000. Or open `index.html` directly in any browser. No install, no network calls. Use "Download data (JSON)" to export the graph in an open format.

## What is in the map

| Layer | Content | Status |
|---|---|---|
| Company, subsystems | Public descriptions of the company and its subsystems | Built |
| Organisations | Named suppliers, candidates, funders and partners, with ownership-and-control notes and "To verify" where unchecked | Built |
| Inputs | Input categories with customs (HS) codes, mappings marked "to verify"; Atlas of Economic Complexity data (CC0, HS92 4-digit, 2024, retrieved 6 Dec 2026): complexity index, top exporters with shares, Canada's rank | Built |
| Jurisdictions | Each organisation linked to the jurisdiction that owns and controls it; foreign parents ringed | Built |
| Other countries' chains | Contribute under `data/` with a provenance file | Planned (undated) |
| Workforce roles | Public job-board roles, including the Supply Chain and Procurement Manager role | Built |
| Home lenses | Capital, Critical input, Supply node, Value at risk, Time. Value at risk shows only an observable fact (foreign parent on record); no scores | Built (scoring Planned) |
| Explorer loop | Sense, Make sense, Decide, Act, Learn are clickable. Sense opens the cluster picker; Make sense opens a node card; Decide shows the Build, Partner or Buy position on record; Act and Learn describe their Planned steps | Sense and Make sense Built; Decide In build; Act and Learn Planned |
| Modelled capital ranges | Yearly capital ranges and FID, COD and launch milestones, placed by date on the Time lens. They are Element Ventures estimates (evidence tier S, speculative), not company statements and not forecasts of any firm's spending. The stated public capital need (about C$500M over 5 to 10 years, tier AS, to verify at source) is shown separately | Built (as at 6 Dec 2026) |
| Illustrative facility | An automotive and space R&D and manufacturing site with a workforce training and simulation facility and 19 synthetic competency models from `apps/workforce-efile`. Not a real pilot; no company named | Built (tier S) |
| Role views | Procurement, chief-of-staff and executive-objectives views (illustrative) | Built (preview) |
| Alerts, what-if scenarios, record editing | | Planned (undated) |
| Privacy-preserving contribution route | An optional way for organisations to contribute evidence without handing over raw records. Interface stub only; no method published | Planned (undated) |

## Naming a company

Real public names appear because the map records public facts with citations. A name is never a finding. Where a firm is only a candidate, the text says "no supply relationship asserted". To correct or remove a record, open an issue or write to the address in SECURITY.md.

## What is not here, by design

Ratings, scales and criteria, risk scores, prices, client material, technical data on how any part is designed, made or performs (see CONTRIBUTION-SCOPE.md), and any trade dataset whose licence does not allow redistribution.

## Open and closed

Open (Apache-2.0 code, OGL-Canada-2.0 data): grammar, schema, validator, this viewer, mapping data. Closed: evidence engine and criteria, the decision platform, ratings, prices, client work. See LICENSING.md.

## Data licences

| Material | Licence |
|---|---|
| Viewer code | Apache-2.0 |
| Registry and digital-thread records | OGL-Canada-2.0, public sources cited per record |
| Trade context (product complexity, Canada export value and comparative advantage) | Harvard Growth Lab, Atlas of Economic Complexity, CC0 1.0, HS92 4-digit, 2024, retrieved 6 Dec 2026. Cite as: Growth Lab at Harvard University, The Atlas of Economic Complexity |
| Other trade datasets | Not included. Licences differ and are not cleared for redistribution here |

The code and the data licences are separate. See NOTICE and LICENSING.md. The code has no AGPL dependency: it is plain JavaScript in one file.

## Crosswalk

See [docs/crosswalk.md](../../docs/crosswalk.md) for how records map to FollowTheMoney, the Beneficial Ownership Data Standard and the Legal Entity Identifier.

## Contributing

Contributions arrive as structured records, each with an ID, a public source, an as-of date and an evidence grade, and pass maintainer review (the pattern used by open supply-map projects). Read CONTRIBUTING.md and CONTRIBUTION-SCOPE.md. Sign the CLA on your first pull request. Export-control questions follow EXPORT-CONTROL.md. A contribution never carries ratings, criteria or client material. No steering committee exists yet. Useful first contributions: a public citation for a record, a customs-code check, a missing public supplier, a translation of a source.

---

© 2026 Element Ventures (Canada) Ltd. Code under Apache-2.0 (see LICENSE); data under OGL-Canada-2.0. This is a mapping of public sources, not a determination of ownership or control. Records are as at the dates shown, and every record has a right of correction: open an issue. Not legal or investment advice.
