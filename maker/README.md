# Adding books

This folder is everything needed to add a recap to the app. The site is served from the repo root, so a push to `main` puts it live.

1. `sh maker/setup.sh` installs the voice, icons and ffmpeg.
2. Write `maker/new.json` (format below), then run `python3 maker/add_books.py --check maker/new.json`.
3. `python3 maker/add_books.py maker/new.json` records and adds each book. It takes about two minutes per book, so run it in the background with a long time limit (at least 3 minutes per book). If it stops partway, run it again with `--resume`; finished books are kept.
4. `python3 maker/test.py` must end with `ALL OK`. Look at `/tmp/new-covers.png`: each title must be readable and its picture should suit the book.
5. Commit `library.json covers.json index.html sw.js audio maker` and push to `main`.

To change the app itself, edit `maker/page.html` and run `python3 maker/add_books.py --build`. Never edit `index.html` by hand.

`skipped.json` lists purchases that were deliberately left out, as `{"title","reason"}`. **This repo is public:** never commit email text, order numbers, addresses, prices or dates of purchase.

## new.json

```json
[{"title":"","author":"A & B","subject":"Leadership","icon":"main-picture","icon2":"small-picture",
  "gist":"two or three sentences","points":[{"t":"Short heading","x":"para one\n\npara two"}],"do":"one action for this week",
  "end":["one short sentence for each point, in order"],
  "say":"optional: how to say an odd title","thin":true}]
```

- `subject`: Business, Leadership, Sales & marketing, Money, Personal growth, Focus & habits, Relationships, Health, Thinking, Stories & world. Choose by what the book is about.
- `icon`, `icon2`: names from https://game-icons.net (the set is in `node_modules/@iconify-json/game-icons/icons.json`). Pick a concrete object that belongs to this book. The main one must not be used by another book.
- `thin`: set to true if no substantial account of the book's contents was found. The app then says so on the page.
- `title`: the short title without the subtitle.

## How recaps are written

- For a business owner who has already heard the book and wants its main points back.
- **Length follows the book (Greg's rule from December 24, 2026; it replaces the "four points, 200 to 350 words" in the scheduled job's own instructions).** One point for each main point the book really has, usually 4 to 6 and never more than 8, about 80 to 150 words each, so roughly a minute a point. Then one action small enough to do this week.
- **Every recording ends with "The main points again" (Greg's rule, December 24, 2026).** `end` holds one plain sentence of about 6 to 14 words for each point, in the same order; the numbers are added automatically.
- If only a little about the book can be supported, write 3 short points and set `thin`. Never pad and never invent to reach a length.
- Plain spoken English. It is read aloud: no lists, markdown, links, abbreviations in brackets or long dashes.
- Your own words. Never copy sentences from the book, a review or another summary.
- Only ideas you can support from sources about this book. Never invent an example, number or quote. If you can't tell which book it is, or can't find what it says, don't add it: put it in `skipped.json`.
- Say plainly where a health, money or political claim is disputed. For fiction, give the story's setup and its themes and don't spoil the ending.
- Never use the words unlock, effortless or elevate, in any form.

## Rewriting books that are already on the shelf

Put text files in `DIR/txt/` (`# book-id`, `@ gist`, `= Point heading`, paragraphs, `! action`) and the closing sentences in `DIR/end/` (`book-id | sentence | sentence`, one per point), then:
`python3 maker/rewrite.py check DIR`, `python3 maker/rewrite.py record DIR 0 2 & python3 maker/rewrite.py record DIR 1 2` (two workers; delete stale `DIR/out/*.lock` files without a matching `.json` before restarting), `python3 maker/rewrite.py apply DIR`, then `test.py`.

A rewritten book gets `v` (its version) and `f` (its recording's name, `audio/<id>-<v>.mp3`), so phones fetch the new recording instead of the saved old one. The app then clears the half-heard position for that book and keeps its "read" tick. Books without `f` use `audio/<id>.mp3`. `say.json` holds spoken forms of odd titles.

## Updating the copy inside Claude

The artifact refuses a publish that replaces files you haven't read in the same session. Read the page first, then read its `library.json` and `covers.json` with `paths`, check that the repo's versions contain everything they do, and only then publish. `test.py` needs nothing else running on port 8142.

That copy has a total size limit, so its recordings are 24 kbps. Always make its files with `python3 maker/claude_copy.py /tmp/claude <new book ids>` and send `index.html`, `library.json`, `covers.json`, `audio/intros.mp3` and the new recordings it made, never the ones in the repo's `audio/`. Recordings there are named by the book's place in the list (`audio/281.mp3`), and that folder's `library.json` already says so.

Tool names differ between sessions. If there is no `Artifact` tool, use the claude-artifacts tools: `list_files` first, then `publish_files` with `slug`, `base_version` and only the changed files from `/tmp/claude` (see above), leaving everything else in place. If there is no `add_repo` tool and the repo is already cloned, use that clone after `git pull`; a scheduled run was confirmed able to push from it.

`audio/intros.mp3` holds every spoken title ("From Traction.") one after another for the daily review; each book's `w` in `library.json` says where its own is. `add_books.py` keeps both in step. When updating the copy inside Claude, always send `audio/intros.mp3` along with the new recordings.
