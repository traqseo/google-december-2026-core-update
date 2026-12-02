# Credits

Parts of this skill's method are adapted from **RomeoSEO, "Query fan-out coverage" skill, v3.0.0**
(https://romeoseo.com/skills/query-fan-out-coverage), MIT License:
- the seen / tool / inferred evidence labels;
- the coverage statuses (answered, partial, buried, wrong page, duplicated, missing);
- the new-page gate, the 4-of-10 shared results rule, and the thin-page guards;
- the "retrieved but not cited is a passage problem" rule;
- the structure of `templates/cluster-report.md`.

That skill is published by RomeoSEO under the MIT License (declared in its front matter). We adapted its ideas and
structure in our own words and copied no text or code from it. If text is ever copied verbatim, include RomeoSEO's
copyright notice and the MIT permission notice with it.

Other skills reviewed on 2026-12-01 and not used:
- MetaMonster query-fan-out (needs the MetaMonster connector); its single-regex coverage check inspired `classify_gsc.py`.
- jbobbink/seo-gsc-wizard long-tail-analysis (needs the GSC Wizard MCP); its word-length buckets and "shown, positions 11-30" theme rule inspired `classify_gsc.py`.
- mxfschr/claude-code-seo (CC-BY-NC-SA, non-commercial: not usable for client work).
- AgriciDaniel/claude-seo `data/google-updates.json`: an update ledger. It already listed the December 2026 preannouncement, which is useful as a cross-check source.
