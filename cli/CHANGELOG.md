# Changelog — tabula (CLI)

Newest first. Add your changes under **Unreleased** as you go; when you bump the version in
`cli/pyproject.toml` and `cli/tabula/_version.py`, rename that heading to the new version and date.
The format follows [Keep a Changelog](https://keepachangelog.com/): Added, Changed, Fixed.

## Unreleased

### Added
- `scoring:` in a game's frontmatter (`winner`, `target`, `rounds`) and `score_app:` in `vault.yaml`: `tabula site` links each scored game to a score keeping app, with its name and scoring in the address. `tabula check` checks both.
- `about:` in `vault.yaml` (`text`, `links`): `tabula site` writes an About page and links it from the list of games.

## 0.39.0 — 2026-11-08

Fixes from the audit of 6 November 2026 (the rest).

### Fixed
- Code blocks are followed the same way everywhere: a block opened by ``` closes only with ```, and ~~~ only with ~~~. A ``` line inside a ~~~ block made `show` and `check` see the rest of the file as code (a following `![[deck]]` was shown as "!deck"), while the editors saw it right.
- `tabula show ndid` opened Bandido: a game was found by any part of its name, and `fmt` or `wish --for` could change the wrong game without saying so. A game is now found by its file name, its title, or the start of one of the words of its name (`eight` for crazy-eights); tabula says which game it took, and asks for more when several match.
- `tabula fmt` (without names) formatted the files in `.hidden/` and `_drafts/` folders, which no other command reads.
- A value by player count containing `|` (`{2p: a|b, "*": 3}`) was shown as written; check now reports it.
- The notice "has no 'de' version" is given by `export`, `cards` and `lookup` too, not only `show`.
- `tabula new bgg ID SLUG` accepted capitals and accents in the name; it takes the same names as `tabula new` now. The cover is only downloaded from an `https://` address, and saved with a picture's extension.
- The tests of the book no longer depend on the computer's language (epubcheck's messages).

### Changed
- One list of picture extensions (`.avif` symbols work) and one pattern for `code` in the whole tool.
- CI tests Python 3.10 (the oldest supported) and 3.13, checks Neovim's download against its SHA-256, and runs with read-only permissions.

## 0.38.0 — 2026-11-08

Fixes from the audit of 6 November 2026 (language server).

### Fixed
- `tabula --vault DIR lsp` (and VS Code's `tabula.vault` setting) was ignored: problems and completion used the vault found from the file's folder, the preview the one set. The server now uses it.
- Problems were published on the file's real path: a vault behind a symlink (`/tmp` on macOS, a synced folder), or a Windows path written `c%3A`, showed no problems in the open file. They now go to the URI the editor opened, and so do go to definition and links.
- Closing a file left its problems in the Problems panel; they are now cleared.
- The server got slower with the size of the file (pygls splits the whole text at every access): a 20,000-line file took 36 s for its first problems, now 0.6 s.
- The outline of a file that isn't open (`tabula/outline` on any URI) was kept in memory for ever, and any readable file could be outlined; only `.game` and `.sheet` files are read, and only open ones are kept.

### Security
- Hovers no longer download pictures from the web (`image:: https://…`): the picture of a card loaded each time the mouse passed over it, which can track who reads the rules. Pictures of the vault are still shown.

## 0.37.0 — 2026-11-08

Fixes from the audit of 6 November 2026 (security).

### Security
- `[text](game:…)` took anything after `game:`, so `game:javascript:…` made a `javascript:` link in exported pages, books and the Neovim preview. `game:` now takes a game's file name only (`game:crazy-eights`); anything else is shown as text.
- Links to `//host` and `\\host` (and `/\host`) are shown as text: they left the vault while looking like paths. Write `https://host`.
- A cover found in `media/` (`<slug>_cover.png`) that is a symlink leading out of the vault was published by `tabula site`. It is now ignored like any other file outside the vault, and `tabula check` reports it.
- Fragments including each other many times (9 files, each including the next 10 times) froze check, the site and the language server. The fragments of a game now add at most 20,000 lines; check reports the include where it stops.
- YAML aliases (`*name`) in a frontmatter, `vault.yaml` or `wishlist.yaml` are refused (8 levels of aliases froze show and export for more than 20 s).
- `rounds:` in a `.sheet` is limited to 100 and the player columns to 100 (`rounds: 99999999` used 2 GB); check warns about larger values.
- `tabula book -l` must be a language code (it went into the book's XHTML).
- The language server checks files in a separate thread, so a long check (or downloading the spelling dictionary) no longer stops completion and hovers, and gives up after 30 s. `tabula.addWord` only adds one word (no line breaks or `#`).

### Changed
- `tabula check` reports links that are shown as text (`javascript:`, `//host`, `game:` without a game's file name).
- Spec 1.3: these limits are part of the format.

## 0.36.0 — 2026-10-25

### Added
- `needs` can name another game (spec 1.2): any name that isn't one of the game's variants or extensions, e.g. a play mode `needs: [Bandido]`. `tabula show` says "+amoureux needs the game Bandido". When the game is in the vault (by its title in any language, or its file name), the exported page, the site and the book link to it; otherwise its name is shown as written.

### Changed
- `tabula check` no longer reports a name in `needs` that isn't a variant or extension (it's another game), unless it looks like a misspelt one ("did you mean 'troublemaker'?"). Names in `excludes` must still be declared.

### Fixed
- `tabula show` listed the variants without their details (year, players, needs…), unlike the extensions.

## 0.35.0 — 2026-10-23

### Added
- The rules summary (spec 1.1): give the section that sums up the rules the role `#summary` (`## En bref {#summary}`). `tabula show GAME --summary` and `tabula export GAME --summary [--paper a5]` give that section, then the key rules and key sections found anywhere else; with `--turn` too, the `#turn` section follows it. `tabula site` adds a "Règles en bref" / "Quick rules" page (`summary.html`) to games that have one. `#summary` is a suggested role (`tabula check` suggests it for a misspelling).

## 0.34.0 — 2026-10-23

### Changed
- Python 3.9 is no longer supported: tabula needs Python 3.10 or newer (CI tests 3.13).

### Fixed
- `tabula check` compared a group's count in the components with only the listed cards that have a definition. A card listed in the group but not yet defined was left out, which reported a wrong mismatch (24 in the components, "13" listed). Listed cards now count whether they are defined or not.

## 0.33.0 — 2026-10-23

### Added
- `tabula lsp`: a language server (LSP over stdin/stdout) that keeps the open files in memory and answers editors with tabula's own parser: problems as you type, completion, hovers, go to definition, references, rename, quick fixes (and "add to words.txt"), formatting, symbols, folding, links, inline hints and use counts. It needs the optional pygls package (`pipx inject tabula pygls`, or the `lsp` extra). VS Code and Neovim use it; so can any editor with an LSP client.

## 0.32.0 — 2026-10-23

### Added
- `tabula outline FILE --json [--stdin]`: everything an editor needs about a file (headings, definitions with their fields, totals and hover text, components, references and includes with their columns, values, symbols, inline hints, paths, TODOs, the fragments' and the default-language file's terms). The VS Code extension and the Neovim plugin read it instead of parsing the format themselves; without `--json`, a readable outline.

### Changed
- A file that isn't saved yet (or isn't in a folder with `vault.yaml`) finds its vault by the folder with `_shared/`, like the editors did.

## 0.31.0 — 2026-10-22

### Fixed
- `![[deck#Jokers]]` lost the condition of the section's heading (`## Jokers {+jokers}`): its content showed even with the variant off. The condition now applies to what is included.
- Two games with one name (`x.game` and `x/x.game`) made `tabula site` fail after it had emptied the folder; the second is ignored and `tabula check` reports it.
- A `vault.yaml` that isn't `key: value` settings (a list…) made every command fail; check reports it.
- `players: 2-99999999` (a typo) made the export and the site run for ever; menus stop at 100 players and check warns.
- A `<!--` inside a code block (or `` `<!--` ``) was read as a comment and hid the rest of the file; a code block that is never closed is now reported.
- A frontmatter closed with `...` (as `fmt` and the editors accept) is read too.
- An empty value showed "Deal None cards"; it shows nothing and check reports it.
- `check` matched references accent-sensitively, unlike the export and the editors; plurals of words of three letters (`dés` = `dé`) are matched, as the spec says.
- `tabula wish remove` left a lone `-` behind when an entry starts with `-` alone on its line.
- `tabula check x.sheet` failed when the file doesn't exist.
- Score sheets default to the vault's language (they defaulted to French).
- `tabula lookup GAME -e x TERM` (options before the term) and `newline=` failed on Python 3.9 to 3.11; CI now tests 3.9 and 3.13.

## 0.30.0 — 2026-10-22

### Fixed
- Security: a game could make the exported page, the site, the book and score sheets embed any file of the computer (`![x](/etc/passwd)`, `image:: ../../.ssh/id_rsa`, `cover:`, a symbol). Only files inside the vault are read now, and `tabula check` reports the others ("outside the vault").
- Security: `[x](javascript:…)` (and `data:`, `vbscript:`…) links ran scripts in the pages; only web, mail and phone addresses, `game:` links and relative paths are links now. The same for a wish's `link:`.
- Security: `language:` was put in pages and file names as it was; it must be a language code now (check reports it, the vault's language is used instead).
- `![[../../x]]` included a file from anywhere: fragments are names in `_shared/` only.
- `tabula new bgg ID ../x` wrote outside the vault: a game's name can't be a path.
- A NUL character in a file made the export, the site, the book and the VS Code preview run forever; it is dropped, with a warning.
- `tabula fmt` rewrote files that aren't UTF-8 (Latin-1…) and lost their accents for good; it leaves them as they are now, and `tabula check` says the file isn't UTF-8 instead of failing.

## 0.29.0 — 2026-10-22

### Added
- `tabula check` warns when a group's count in the components (`- 10x [[Attaque]]`) differs from the counts of the cards it lists added up, in the base game, with every extension and variant, or with one of them.

## 0.28.0 — 2026-10-22

### Added
- `tabula cards` and the catalog table list a group's cards under it, indented, and mark the group with Σ; groups aren't counted as cards. `cards --json` adds `kind` (card or group) and a group's `cards`.

## 0.27.0 — 2026-10-22

### Added
- Totals: a field left empty in a definition that lists cards (`avec::` above `- [[Attaque 2x]]`, `- {+barking} [[…]]`) is the sum of that field on those cards, for the chosen extensions and player count. It updates on the interactive page, and works in `show`, `lookup`, `cards`, the exports and JSON.

### Changed
- `tabula check` no longer warns about an empty field that is a total; it says so when nothing listed has that field.

## 0.26.0 — 2026-10-22

### Added
- Your own frontmatter keys (`series:`, `bought_at:`…) are shown as "Label: value" on the exported page, in the book and in `tabula show`.
- `year:` is shown: on the game's page (next to the credits), in `tabula show`, on the site's game cards and in `list --json`.
- Extensions and variants can have a `year` and your own details; they are listed with their details in the page's header ("Extensions and variants"), in the checkbox tooltips and in `tabula show`.
- `tabula check` warns about a `year` that isn't a year.

### Changed
- An unknown extension or variant detail is no longer an error: it is your own. Only one that looks like a typo of a known detail gets a warning.

## 0.25.0 — 2026-10-22

### Added
- Paragraphs and lists inside callouts and notes: a `>` line alone separates paragraphs, `> - …` makes a list (items continue on indented lines). Conditions work on each paragraph or item.

## 0.24.0 — 2026-10-22

### Added
- Wishlist packs: `in: "Pack name"` on a wish that is also in another one; the pack is listed with its parts ("or separately") in `tabula wish`, on the site and in VS Code, and removing it removes its parts. `tabula wish add --in PACK`.

### Changed
- A wish's `for:` can be the game's title as well as its slug (case and accents ignored).
- A YAML error about `: ` in a value says to add quotes.

## 0.23.0 — 2026-10-22

### Added
- `tabula list --json`: the games with their paths, translations, score sheets and cover (used by the VS Code panel).

## 0.22.0 — 2026-10-22

### Added
- `tabula export --lines` marks each block with its line in the file (used by the VS Code preview to follow the cursor).

## 0.21.1 — 2026-10-22

### Fixed
- Spell check skips `image::` values and file paths (`media/cards/gift.png`).
- A card without a picture is no longer a warning (pictures are optional; a missing file is still an error).
- Callouts and notes sit beside a card's picture instead of under it.

## 0.21.0 — 2026-10-22

### Added
- Wishlist: `wishlist.yaml` at the vault's root (name, `for:` an extension's game, priority, price, link, note).
- `tabula wish` lists it; `tabula wish add "Name" --for GAME --priority N` and `tabula wish remove "Name"` change it.
- `tabula check` checks the wishlist; `tabula site` writes a wishlist page and links games to their wished extensions.

## 0.20.0 — 2026-10-21

### Added
- Extension and variant details: `players`, `duration`, `needs`, `excludes`.
- `-p 10 -e pandora` works when the extension adds player counts; `list -p` and the site's filter find the game.
- `needs` turns the other option on; `excludes` refuses both together. `check` reports invalid details.

## 0.19.0 — 2026-10-21

### Added
- Turn summary: the `#turn` role; `tabula show/export GAME --turn`; a "Résumé du tour" page on the site.
- `tabula export --paper a4|a5|a6|letter` sets the printed page size.

## 0.18.0 — 2026-10-21

### Added
- Card pictures: an `image::` field, drawn on the card (site, export, book) and in the catalog table.

## 0.17.0 — 2026-10-21

### Added
- Score sheets: `.sheet` files next to a game; `{player}` columns, `{r}` rounds, `//` shaded and `<` `^` merged cells.
- `tabula sheet GAME [-p N]` writes print-ready pages the size of the paper; `check`, `fmt` and `site` support sheets.

## 0.16.0 — 2026-10-21

### Added
- Callouts: `> [!exemple] Title`, `[!attention]`, `[!astuce]`, `[!précision]`, `[!question]`… drawn by family.

## 0.15.0 — 2026-10-21

### Added
- Symbols: `:gold:`, defined in `vault.yaml` or a game's frontmatter (text or image).

### Fixed
- Symbols right after a number (`3:gold:`).

## 0.14.0 — 2026-10-21

### Added
- Values: `{=main}`, defined in `vault.yaml` or the frontmatter, by player count or option.
- Choices in player-table cells are shown for their column's player count.

### Fixed
- A `|` inside an inline choice no longer splits table cells.

## 0.13.0 — 2026-10-21

### Added
- `tabula fmt`: tidy files (blank lines, aligned tables, spaces) without ever changing what they say.

### Fixed
- A `|` inside `[[a|b]]` no longer splits table cells or choices; `\|` is a literal `|` in a cell.
- `fmt --stdin` and `export -o -` on Windows: no blank line after every line.

## 0.12.0 — 2026-10-21

### Added
- `tabula check --spell`: Hunspell spell check in each file's language (optional `spylls` package).
- Warnings for a misspelt frontmatter key or role (`durantion:`, `#cartes`).

## 0.11.0 — 2026-10-21

### Added
- `tabula export --interactive` and `--stdin` (used by the VS Code preview); a translation is exported in its language.

## 0.10.0 — 2026-10-21

### Added
- `tabula book`: games as an EPUB book.

## 0.9.1 — 2026-10-21

### Changed
- Consecutive `!` lines make one key rule.

## 0.9.0 — 2026-10-21

### Added
- Site: choose players and extensions on a game's page.

## 0.8.2 — 2026-10-21

### Added
- The cover is found by its name: `media/cover.*` or `media/<slug>_cover.*`.

## 0.8.1 — 2026-10-21

### Added
- Card fields can continue on indented lines.

## 0.8.0 — 2026-10-20

### Added
- Shared fragments: `![[deck-52]]` includes `_shared/deck-52.game`.

## 0.7.0 — 2026-10-20

### Changed
- The single `tabula.py` script became a package of modules. Earlier versions: see the git history.
