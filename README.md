# Cheikhna Gueye — Data Analyst Portfolio

A static, multi-page portfolio site built from my résumé: experience, project
case studies, education/skills, and contact info. Plain HTML/CSS/JS — no
build step, no framework — deployed with GitHub Pages.

## Structure

```
index.html, experience.html, projects.html, education.html, contact.html
projects/                           One page per project (code lives in its own repo)
assets/projects/                    Charts taken from those repos
assets/Cheikhna_Gueye_Resume.pdf    Downloadable résumé
css/style.css                       Shared design
js/i18n.js                          All English and French text
js/main.js, js/theme.js             Navigation, animation, dark and light themes
```

## Running locally

No build tools needed — just serve the folder:

```
python3 -m http.server 8000
```

then open `http://localhost:8000`.

## Deploying to GitHub Pages

1. Push this repo to GitHub.
2. In the repo, go to **Settings → Pages**.
3. Under **Build and deployment → Source**, choose either:
   - **Deploy from a branch** → branch `main`, folder `/ (root)`, or
   - **GitHub Actions** (a workflow is included at `.github/workflows/pages.yml`
     and will deploy automatically on every push to `main` once this is selected).
4. Save. The site will be live at `https://<username>.github.io/<repo>/` within
   a minute or two.

## Updating content

Text lives in two places: `js/i18n.js` (English and French, applied on load) and
the English default inside each HTML element. Change both, or the page will show
the `i18n.js` version.
