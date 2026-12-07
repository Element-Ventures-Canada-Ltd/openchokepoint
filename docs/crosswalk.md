Handling: Unclassified — public

# Crosswalk to existing standards

How OpenChokepoint fields line up with three existing standards. Our reading, tier S, to verify against each standard's current text before relying on it. Status as at 6 Dec 2026: the mapping is documented only; no converter exists (Planned, undated).

| OpenChokepoint | FollowTheMoney | Beneficial Ownership Data Standard (BODS) | Legal Entity Identifier (LEI) |
|---|---|---|---|
| Entity (name, kind) | Company or Organization entity | Entity statement | Legal entity record (name) |
| incorporation_jurisdiction | jurisdiction property | incorporatedInJurisdiction | Legal jurisdiction field |
| controlling_jurisdiction | no direct field; closest is ownership chain to a parent | derived from ownership-or-control statements | derived from parent relationship records (direct and ultimate parent) |
| Identifier (when public) | registrationNumber, leiCode | identifiers | the LEI itself (20 characters) |
| Evidence grade, sources, as_of | source and date properties (grade has no equivalent) | source and publication details (grade has no equivalent) | validation status and dates (grade has no equivalent) |
| Capability, Facility, Component, SerialItem | no equivalent | no equivalent | no equivalent |

The last row is the point: existing standards describe who owns whom. They do not describe what a firm supplies, from which facility, or on what evidence grade. That is the gap this grammar fills, and why it maps to them instead of replacing them.
