# Publishing

The source is at https://github.com/priyalifescience/open-care-forms, and the website is at https://priyalifescience.com/care-forms/. Both show drafts: the README, every form, the website and the handbook say so.

## Every change

1. Commits show a name and an email address forever. Use the project's identity, never a personal address: `git config user.name "Priya Life Science"` and `git config user.email "info@priyalifescience.com"`.
2. Edit, build, run every test, then look at `git status`. There must be no review sheets, no real names and no `dist/`.
3. Push. GitHub builds every edition and runs every test again.
4. Copy the new `dist/` to the website.

## A release

`git tag v0.4.0 && git push origin v0.4.0` builds everything and attaches the handbooks, the form packs, the Word forms, the workbooks and the whole website. It is marked as a pre-release while the forms are drafts.

## GitHub Pages (off)

The website is on priyalifescience.com, so GitHub Pages is off and there is only one copy. A fork can turn it on: Settings > Pages > Source: GitHub Actions, and add a repository variable `PAGES` with the value `true`.

## On any other website

The whole site is plain files in `dist/`. There is no database, no server code and no outside service.

1. Run `python build/build.py`, or take `website-all-editions.zip` from a release.
2. Copy everything in `dist/` into any folder of any website, for example `example.org/care-forms/`. All links are relative, so the folder can have any name.
3. Open `index.html` in that folder. Fonts and pictures come from the folder itself, and nothing is loaded from anywhere else.
4. Every page tells search engines to stay away (`noindex`) while the forms are drafts. Keep that until a nurse has reviewed them.
5. When the site is on more than one address, choose one as the main address and point the others to it, so that search engines do not see copies.
