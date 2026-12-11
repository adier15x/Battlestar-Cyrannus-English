# Translation guidelines

The memory is keyed by exact Spanish text, with UTF-8 CSV quoting. Review the occurrences in `TRANSLATION_INVENTORY.csv` before changing a repeated source string. If an identical source needs different English by context, document the ambiguity and add a contextual override before rendering it.

Keep angle-bracket substitutions and `${...}` phrase substitutions byte-identical. A condition, conversation label, identifier, numerical value, sprite, sound, and named commodity stays in the Spanish source form used by the engine. Custom mission cargo captions can be translated because the game tracks them by mission. Special log categories stay stable. Log headings are paired with their removal keys where that syntax applies.

Use imperative verbs for orders, concise responses for choice buttons, and distinct Colonial and Cylon registers. Favor short objective descriptions. Check what a term refers to in context, particularly hull, commission, dispatch, deck, sortie, relay, and bridge. Do not introduce plot details or change a mission reward in prose. Every new proper name should match the dialogue, map, and objective text.

The memory tracks translated drafts, terminology-reviewed entries, unchanged English or names, and strings flagged for additional review. Review state should reflect the work actually performed.
