# vocabdeck-anki-export

A small script that gets VocabDeck's vocabulary cards (pulled off a real
KOReader device's `koreader/vocabdeck/<Language>.sqlite3` databases) out to
Anki. VocabDeck itself has no export path in this direction — this is a
one-shot migration script, not ongoing sync.

Looking for the VocabDeck → Crossbill (direct API) push instead? That's a
separate script, now living at
[`jdbway/ereader-customizations`'s `scripts/vocabdeck-crossbill-push/`](https://github.com/jdbway/ereader-customizations/tree/main/scripts/vocabdeck-crossbill-push)
— split out from here since it's a different destination and a different
concern from the Anki export below.

## `export.py` — VocabDeck → Anki (`.apkg`)

Builds a real Anki deck (one sub-deck per language) via
[genanki](https://github.com/kerrickstaley/genanki), with a custom note type
mapping every VocabDeck enrichment field (pronunciation, word type, meaning,
synonyms, sentence context, AI-generated memory hook) onto a two-sided
recall card. Fixed model/deck IDs, so re-running after adding more VocabDeck
words updates the same Anki deck on import instead of duplicating it.

```
python3 -m venv venv
./venv/bin/pip install genanki
./venv/bin/python3 export.py
```

Reads from `data/vocabdeck/*.sqlite3` (gitignored — pull your own off the
device first, e.g. `scp`/`ssh ... tar` the `koreader/vocabdeck/` directory
down). Writes `vocabdeck.apkg` (also gitignored — it's your personal vocab
data, not something to commit).

## Where this fits in a bigger picture

See [jdbway/koreader-joplin-sync](https://github.com/jdbway/koreader-joplin-sync)
for the confirmed VocabDeck schema and the AI-note-vs-stock-note classifier
this reuses, and the broader question of building a proper two-way-synced
study guide system rather than one-off scripts like these.
