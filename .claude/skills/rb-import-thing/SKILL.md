---
name: rb-import-thing
description: Import a new Thingiverse design into rb-cases, or update one after it was republished, from a "Download All Files" ZIP; also add a design that is not on Thingiverse. Use when the user mentions a Thingiverse thing, a thing ID, a downloaded ZIP of STL files, or a new printed design for an RB product folder.
---

# Import a design

## From Thingiverse

1. The user downloads the ZIP with "Download All Files" on the Thing page. Treat it as untrusted;
   the script extracts to a temp dir and refuses absolute paths, `..` and symlinks.
2. `tools/import-thing.sh <zip> RB-xx [slug]`. The slug defaults to the title without "RB-0x" and
   "Avionics". A Thing ID that already has a folder is updated in place: `files/` and `images/` are
   replaced (removed parts disappear), and only the parts block of README.md is rewritten.
   Review `git status` and `git diff --stat`, and compare the printed Thingiverse summary with the README.
3. New design:
   - Replace the TODO description. Thingiverse strips line breaks: restore lists and paragraphs,
     keep the author's wording.
   - Add it to the root `README.md` designs table and to `RB-xx/README.md`.
   - License: XIAPROJECTS designs link `LICENSE.md`. Another author keeps `LICENSE.txt` and its own
     License row. Never relicense, and keep the author credit everywhere it is listed
     (CC BY-SA and CC BY-NC-SA cannot be narrowed; NC designs stay out of paid kits and RB-07).
   - Printable aircraft parts link `PRINTING.md`.
4. `tools/check.sh`: 0 failures. Thingiverse `README.txt` must not remain.
5. Remind the user to delete the ZIP. Never commit it.

## Not on Thingiverse

Create `RB-xx/<slug>/` (lowercase kebab-case, no spaces) with `files/`, `images/` and a README.md
that states author, license, units and material (sheet thickness for DXF), and links every file and
image. Then add both index entries and run `rb-finish`.
