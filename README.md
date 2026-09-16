# Cheikhna Gueye — Data Analyst Portfolio

A static, multi-page portfolio site built from my résumé: experience, project
case studies, education/skills, and contact info. Plain HTML/CSS/JS — no
build step, no framework — deployed with GitHub Pages.

## Structure

```
index.html                          Home
experience.html                     Full experience timeline
projects.html                       Project index
projects/
  network-anomaly-detection.html
  aviation-ops-analysis.html
  telecom-west-africa-market.html
  telecom-kpi-dashboard.html
education.html                      Education, skills, languages
contact.html                        Contact info + résumé download
css/style.css                       Shared design system
js/main.js                          Mobile nav + active-link highlighting
assets/Cheikhna_Gueye_Resume.pdf    Downloadable résumé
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

Each project has its own page under `projects/`. Experience, education and
skills are plain HTML in their respective pages — edit the text directly,
no templating layer to fight.
