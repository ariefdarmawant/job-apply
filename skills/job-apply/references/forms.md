# Filling application forms

Field notes from a real job search. Sites change; when a note below stops matching what you see, trust the page and tell the user so this file can be updated.

## General

- Use the browser the user is signed in to. Claude in Chrome can attach files with `file_upload`; a browser without file upload means the user attaches the CV themselves, so say so in the tracker notes.
- Read every field back after filling (value and visible text), and confirm the CV file name shows on the page before calling a form `filled`.
- Screenshot the completed form before stopping at Submit.
- Required questions that the job board's API does not list (education blocks, consent checkboxes, "how did you hear") often appear only on the live form. Fill them from `answers.md`; anything not there goes back to the user.
- A LinkedIn URL without `www.` is rejected by some forms (seen on Gem and Comeet). Use `https://www.linkedin.com/in/<handle>`.

## Greenhouse

- Text fields accept direct value setting.
- Dropdowns (`Select...`): clicking the combobox by element reference often does not open it. Click the visible "Select..." by coordinates from a screenshot, type the option, press Return, then read it back.
- Some forms add a required Education block (school, degree, discipline) and location autocomplete; type slowly and pick the suggestion.

## Ashby

- Setting a value directly changes the DOM but not the form's React state, and the submit then fails as "missing fields". Click each field and type instead.
- Radios and yes/no buttons: click the label by coordinates.

## Lever

- Usually one page; the element tree sometimes comes back empty. Fill text fields and verify by reading values back with JavaScript; if the file input cannot be reached, leave the CV upload to the user and note it.

## Workday and similar account-based portals

- These need an account per company. Creating accounts and passwords is the user's job: stop, ask them to sign in or register, then continue.
- Workday's "autofill from resume" step often garbles dates and titles. Check every parsed field against facts.md.

## Iframed forms (Comeet and others)

- The form lives in a cross-origin iframe the browser tools cannot reach. Open the iframe's own URL (the `.../apply` address in its `src`) in a tab to reach the fields and the file input.

## LinkedIn Easy Apply

- There is no file input until "Upload resume" is clicked, and clicking it opens a native file picker the tools cannot drive. One approach that works: in the page, temporarily patch `HTMLInputElement.prototype.click` and `showPicker` to capture the input instead of opening the picker, click "Upload resume", attach the PDF to the captured input with `file_upload`, then restore both prototypes. Confirm the new resume (today's date) is the selected one.
- The last step often ticks "Follow <company>": untick it.
- After submit, answer "Not now" to "update your profile".
- Skip jobs whose flow requires messaging a recruiter. Keep to about 15 applications per sitting.

## Any other site (SmartRecruiters, Workable, Teamtailor, BambooHR, iCIMS, custom career pages, Google Forms)

There are no notes for these yet; the same procedure works:

1. Read the page structure first and list every field, including ones behind "Next" steps.
2. Fill text fields, then read each value back. If a value does not stick (React or Vue forms), click the field and type instead of setting it.
3. For dropdowns and radios that ignore element clicks, click the visible label by coordinates from a screenshot.
4. Attach the PDF with `file_upload` on the file input; if the input is hidden behind a button that opens a native picker, use the capture approach from the LinkedIn section.
5. Anything required that `answers.md` does not cover goes back to the user.
6. Screenshot, stop before Submit, and add what you learned about the site to this file so the next run has it.

## LinkedIn job search

Search in the user's signed-in Chrome: keywords per track, Date posted "Past week", Remote or the user's locations, Experience level matching config. Open each result and capture the full description into `jd.md`; LinkedIn's preview cuts it off. "Easy Apply" roles follow the Easy Apply notes above; others link to the company's own form.

## Things you never do on any site

Type a password, create an account, solve a CAPTCHA, press the final Submit without the user's per-batch approval, message anyone, or click a download link.
