# The handbook's site

An [Astro](https://astro.build) site made from the files of this repository, so that nothing is written twice: the rules, skills and agents of every area, [README.md](../README.md) and [CHANGELOG.md](../CHANGELOG.md).

## Reading it locally

With Node.js 22.23.4 or later:

```sh
cd site
npm ci
npm run dev
```

Then open <http://localhost:4321/agentic-dev-handbook/>.

## What it shows

Two environment variables, both optional, choose it:

- `HANDBOOK_ROOT`: the folder of the handbook to show. Without it, this checkout.
- `HANDBOOK_VERSION`: the release that folder holds, such as `v0.1.0`. The pages show it and link to its files on GitHub. Without it, they say "work in progress" and link to `main`.

README.md must keep three sections, which the front page leaves out: "Reading it", which leads to the site, "Using it in a project", which is a page of its own, and "Licence", which the foot of every page holds.

## Checks

`npm run verify` runs all of them and stops at the first that fails:

1. `npm test`: how files are taken apart and rendered, with no text lost and every block of code in reach of a keyboard.
2. `npm run check`: the types.
3. `npm run contrast`: the contrast of the colours used for text and for the focus, in light and dark, as WCAG 2.1 AA asks.
4. `npm run build`: a build that fails on any error it prints.
5. `npm run pages`: every page was built, every rule is shown, headings skip no level, and links inside the site lead somewhere.
6. `npm run a11y`: every page against the rules of axe, in light and dark.
7. `npm run layout`: no page scrolls sideways, from 360 to 1280 pixels wide.

The last two need Playwright's Chromium: `npx playwright install chromium`.

## Publishing

The release workflow publishes the site after each release, through `.github/workflows/site.yml`. To correct the site between releases, merge the correction and run that workflow by hand, from `main`, with the latest release's version. The site's own code then comes from `main`, and what it shows from the release. The site shows one release at a time, so running it with an older one takes the site back.

It uses GitHub Pages, set in the repository's settings to deploy from GitHub Actions. The environment `github-pages` lets `main` and the tags that start with `v` deploy.
