# Validation report

**Spanish baseline** `a8e6fcde2c4ec2c169f17d3503897162fc813437` on `main`. Its tree `07acd8d3749315b0347eb574dc1a0f5fcbb1f962` became the initial English `main`. All **1,512** files were imported with their history.

## Localization coverage

109 playable data files and the plug-in metadata were translated. The English README is maintained separately. The inventory contains **14,543** slots. **11,858** have a translated source string and **21** are native display-name overrides. **2,661** are unchanged English, names, or deliberately retained labels. Three are empty. There are no unassigned slots in the inventory. The status column distinguishes manually reviewed entries, targeted technical edits, and passages awaiting editorial review.

Dynamic replacements are checked for exact spelling and multiplicity. This includes `<...>`, `${...}`, and `&[format@condition]`. Press dates and command-control summaries retain their original condition expressions. Credit numbers were reviewed separately from the statistical export. No numerical game attribute, mission payment, requirement, reference, or logical node was edited. The renderer also checks that two distinct log headings never translate to the same key within a category. The projected localized files matched the translation memory and pinned source exactly.

## Executed checks

| Check | Result |
| --- | --- |
| Parse and resource load in Endless Sky 0.11.4 on Linux | Passed |
| Campaign dependency audit | 1,077 missions, 2,656 dependencies, zero structural errors |
| Native ship and outfit export comparison | Identical to the Spanish edition, with 1,139 ship rows and 1,174 outfit rows including base-game content |
| Colonial and Cylon starts | Both bought a first ship and accepted the first assignment with the expected conditions |
| Electronic Warfare 02 outfitter | Bought, installed, sold, and replaced DRADIS units. The native capacity restriction prevented the incompatible purchase |
| Military rank awards | In a directed Colonial save, landing at Caprica at 18 marks did not trigger Ensign in either edition. Later promotions and full service progression remain unverified |
| The Dark Forest and Jano dependencies | Both preludes, Jano's before-and-after gate, occupation, containment and reload, and return after sealing passed |
| Beyond the Frontier | Frost discovery, Cylon closure, and save reload passed |
| Janus Uprising | Cylon recovery and the closure save passed. Colonial Settlement timed out during departure from Lantern Anchorage at the same step in English and the pinned Spanish edition |
| Press archive | Replayed the archived dispatch imports and verified their original saved conditions |
| Localization regression suite | Five tests passed, including replacement markers and collision prevention for logbook headings |
| Original resources and archives | No tracked asset, sound, license, credit, or historical archive changes |

## Reproduce

Mount a clean checkout of the Spanish source, then run the following from the English repository.

```sh
python docs/localization/localize.py verify --source /path/to/spanish-snapshot --repo . --base a8e6fcde2c4ec2c169f17d3503897162fc813437
python docs/localization/test_localize.py
python docs/campaign_evolution/auditar.py --repo . --vanilla /path/to/engine-resources --out /tmp/cyrannus-en-audit --strict
bash docs/campaign_evolution/probar_motor.sh /path/to/endless-sky /path/to/engine-resources
python docs/combat_evolution/comprobar_motor.py --repo . --engine /path/to/endless-sky --source /path/to/endless-sky-v0.11.4-source --resources /path/to/engine-resources --out /tmp/cyrannus-en-ew shop
python docs/zhakor/probar_motor.py /path/to/endless-sky /path/to/engine-resources --repo . --out /tmp/cyrannus-en-zhakor --case colonial_prelude --case cylon_prelude --case sealed_return --case janus_before --case janus_after --case occupation --case contained
```

For native statistical comparisons, install one edition at a time in an otherwise empty profile and compare `--ships --loaded --variants` and `--outfits --all` on the same engine and resource path. The checks run in isolated pilot profiles. They do not establish full Android, layout, or old-save compatibility.
