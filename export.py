#!/usr/bin/env python3
"""
Exports VocabDeck's per-language SQLite card data (pulled from the Kindle
into data/vocabdeck/) into a single .apkg Anki deck, one sub-deck per
language. Intended as the first hop in VocabDeck -> Anki -> Crossbill
(via Crossbill's own anki-addon).
"""
import html
import sqlite3
from pathlib import Path

import genanki

ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / "data" / "vocabdeck"
OUT_PATH = ROOT / "vocabdeck.apkg"

# Fixed IDs so re-running this script updates the same deck/model in Anki
# instead of creating duplicates on import.
MODEL_ID = 1786900001
DECK_ID_BASE = 1786900100

MODEL = genanki.Model(
    MODEL_ID,
    "VocabDeck Card",
    fields=[
        {"name": "Word"},
        {"name": "Pronunciation"},
        {"name": "WordType"},
        {"name": "Meaning"},
        {"name": "Synonym"},
        {"name": "Sentence"},
        {"name": "MemoryHelper"},
        {"name": "UserNote"},
    ],
    templates=[
        {
            "name": "Recall",
            "qfmt": (
                '<div style="font-size:28px; text-align:center;">{{Word}}</div>'
                '{{#Sentence}}<div style="font-size:15px; color:#666; margin-top:1em; '
                'text-align:center;"><i>{{Sentence}}</i></div>{{/Sentence}}'
            ),
            "afmt": (
                '{{FrontSide}}<hr id="answer">'
                '<div style="text-align:center;">'
                '{{#Pronunciation}}<div style="color:#888;">/{{Pronunciation}}/ '
                '<i>{{WordType}}</i></div>{{/Pronunciation}}'
                '<div style="font-size:18px; margin-top:0.5em;">{{Meaning}}</div>'
                '{{#Synonym}}<div style="margin-top:0.5em;"><b>Synonyms:</b> {{Synonym}}</div>{{/Synonym}}'
                '{{#MemoryHelper}}<div style="margin-top:0.5em; color:#555;">{{MemoryHelper}}</div>{{/MemoryHelper}}'
                '{{#UserNote}}<div style="margin-top:0.5em; color:#555;"><b>Note:</b> {{UserNote}}</div>{{/UserNote}}'
                "</div>"
            ),
        },
    ],
)


def deck_id_for(language):
    return DECK_ID_BASE + (hash(language) % 10000)


def esc(s):
    return html.escape(s or "", quote=False)


def main():
    package_decks = []
    total = 0

    for db_path in sorted(DB_DIR.glob("*.sqlite3")):
        language = db_path.stem
        if language == "vocabdeck":
            continue  # legacy/empty fallback db

        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM cards").fetchall()
        conn.close()
        if not rows:
            continue

        deck = genanki.Deck(deck_id_for(language), f"VocabDeck::{language}")
        for row in rows:
            note = genanki.Note(
                model=MODEL,
                fields=[
                    esc(row["phrase"]),
                    esc(row["pronunciation"]),
                    esc(row["word_type"]),
                    esc(row["meaning"]),
                    esc(row["synonym"]),
                    esc(row["sentence"]),
                    esc(row["ai_memory_helper"]),
                    esc(row["user_note"]),
                ],
                tags=[t for t in [language, "known" if row["known"] else None] if t],
                guid=genanki.guid_for(language, row["phrase"]),
            )
            deck.add_note(note)
            total += 1

        package_decks.append(deck)
        print(f"{language}: {len(rows)} cards")

    if not package_decks:
        print("No cards found in data/vocabdeck/*.sqlite3 -- nothing to export.")
        return

    genanki.Package(package_decks).write_to_file(str(OUT_PATH))
    print(f"\nWrote {total} cards across {len(package_decks)} deck(s) to {OUT_PATH}")


if __name__ == "__main__":
    main()
