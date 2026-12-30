# How to help

## Two rules first

1. **No real people.** Never send anything about a real resident, colleague or care home. We delete it at once and tell you.
2. **Your own work only.** Do not send your employer's forms or policies.

## Review a form (no code needed)

1. Open the website and choose a form.
2. Print it and fill it in for an invented resident.
3. Go to **Review a form** and answer the questions. It makes a Word file on your computer.
4. Email the file to sreepriya@priyalifescience.com.

We ask for comments by email, not on a public page, because someone must read each one first in case it holds a real person's details.

Please tell us if you work for a company that sells care software, forms or policies.

## Report something unsafe

Email sreepriya@priyalifescience.com with the form number and the word SAFETY in the subject. If you are worried about a resident, tell the nurse in charge. This project cannot help with care or complaints.

## Add your country or a translation

See [countries/README.md](countries/README.md). Give the official source for every rule, and the date you read it.

## Change a form (for people who edit the files)

1. Edit the form's file in `forms/` for a change in every country, or the country overlay in `countries/<CODE>/forms/` for one country. Do not edit `dist/`, because the build replaces it.
2. Raise the version (0.3 becomes 0.4), change the date and add a line at the top of `history`.
3. If you change a box, change the invented example too. It follows the same order.
4. Name the law or guidance if you add something it requires, and set `required` to `true` only then.
5. Run `python build/build.py` and the tests for each edition you changed.

## Pull requests

Keep one change per pull request. Say which forms and which editions it touches, and why. The checks on GitHub build every edition and run the tests.

Every form must fit on one page. For every box you add, ask which one can go.
