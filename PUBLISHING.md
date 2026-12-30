# Publishing on GitHub

The project is ready to go on GitHub as **priyalifescience/open-care-forms**. Nothing is published yet. These are the steps, in order. Steps 1 and 6 need the owner.

## Before the first push

1. **Owner's go.** The forms are drafts: the README, every form, the website and the handbook say so. Publishing drafts in the open is how the review forum and the country maintainers can find them. Decide that this is wanted now, or after the first nurse review.
2. **Commit identity.** Commits show a name and an email address forever. Use the project's identity, never a personal Gmail:
   ```
   git config user.name  "Priya Life Science"
   git config user.email "info@priyalifescience.com"
   ```
3. **Check for private things.** Run `git status` and read the list. There must be no inspection-report findings folder, no review sheets, no real names, and no `dist/` (it is built on GitHub).

## First push

4. Make the repository (empty, no README) under the priyalifescience organisation:
   ```
   gh repo create priyalifescience/open-care-forms --public --description "Free, open care forms for care homes in the EU. Drafts: not yet reviewed by a nurse." --homepage "https://priyalifescience.github.io/open-care-forms/"
   ```
5. Push:
   ```
   git remote add origin https://github.com/priyalifescience/open-care-forms.git
   git push -u origin main
   ```

## After the push

6. **Settings > Pages > Source: GitHub Actions.** The next push to `main` publishes the website. Until a form is released, every page carries `noindex`, so search engines leave it alone.
7. Add topics: `care-home`, `nursing-home`, `long-term-care`, `forms`, `open-source`, `european-union`, `healthcare`.
8. Turn on **Discussions** if the review forum will use them, and set the issue templates' rules (no real people) as the first pinned post.
9. **First release:** `git tag v0.4.0 && git push origin v0.4.0`. The release workflow builds everything and attaches the handbooks (PDF and Word), the form packs, the Word forms and the field lists for each edition, marked as a pre-release.

## Every later change

Edit, build, test, commit, push. Pull requests run every test for every edition automatically.
