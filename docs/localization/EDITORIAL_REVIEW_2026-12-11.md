# English editorial review · December 11, 2026

The audit compared the 109 playable files from the original English localization with the same text slots in the pinned Spanish revision. It checked mission instructions, ship and outfit descriptions, the press archive, and recurring campaign text against the glossary and native display names. [Original English PR](https://github.com/adier15x/Battlestar-Cyrannus-English/pull/1) · [Spanish source](https://github.com/adier15x/Battlestar-Cyrannus/commit/a8e6fcde2c4ec2c169f17d3503897162fc813437) · [Glossary](GLOSSARY.md)

| Measure | Count |
| --- | ---: |
| Playable files compared | 109 |
| Inventoried entries in those files | 14,539 |
| Files with corrections | 108 |
| Corrected text occurrences | 1,865 |
| Individually revised source strings | 322 |
| Source strings corrected by rules tied to the Spanish text | 485 |
| Corrected occurrences containing substitution variables | 444 |

`CORRECCIONES.csv` from the audit package records the Spanish, original English, and revised English for each occurrence. The [coverage table](EDITORIAL_COVERAGE_2026-12-11.csv) lists the result for each playable file. `data/patrullas_orbitales.txt` contains four inventoried display aliases and required no editorial changes.

The corrections restore YT-1300 in both ship descriptions, use *starfighter* for the X-wing, and fix the plural *Evacuation Freighters*. Objectives now name the ships the player can actually find, distinguish cargo scanning from outfit scanning, and state boarding and assistance requirements where the translation omitted them. The press archive restores the original separators and gives dispatch headings consistent English wording. The translation memory and inventory were regenerated with the existing localizer.

## Validation

- The localization verifier reproduced the playable data from the pinned source and preserved the substitution markers. Five localization unit tests passed.
- The strict campaign audit reported 1,077 missions, 2,656 dependencies, and zero structural errors. The existing audit findings were identical before and after the edits.
- Endless Sky 0.11.4 on Linux loaded the plugin without errors. The engine exported identical ship and outfit statistics, and store catalogs contained the same items.
- The editor changed only player-facing string tokens. NPC ship names, saved log headings, asset references, and game logic retain their original values.

Coverage includes every inventoried playable file. Individual bilingual editing focused on high-priority and recurring issues. The resulting inventory still marks 8,866 gameplay entries as draft. Validation covered loading, the data model, and native exports on Linux. Full campaign playthroughs, older saves, and Android remain untested for this review.
