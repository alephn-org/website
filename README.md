# AlephN website

English, static and self-contained. The deployable tree is **dist/**. The intended production origin is **https://alephn.org**. To view the site before deployment, follow [Local build and verification](#local-build-and-verification).

## Explore the site

- [Choose a license](license_tree.py) offers three Yes/No charts for Software, Design and Data. Software opens first. Ten software questions lead to 14 licenses across 11 outcomes. The proprietary branch starts with ARL eligibility, followed by patent and notice choices. See the catalog for BUSL and SSPL alongside the OSI snapshot. Click any answer to trace the path or select a license for an example. The searchable directory and comparisons keep their individual classifications and approval status. [Catalog notes](CATALOG.md) describe the OSI and SPDX snapshots, additional choices and counting rules.
- [ARL 1.0](content/ARL-1.0.txt) has a separate [adoption guide](content/HOW-TO-APPLY.md). The [design record](content/RFC-0001.md) explains the seven principles and unresolved questions.
- [Who gets to keep learning?](content/why-arl.md) is a separate English essay. The build creates the self-contained [`public/why-arl.html`](public/why-arl.html) file and serves it at `/public/why-arl.html`, along with a downloadable Markdown copy. Its policy and terms are distinct from ARL's.
- [RFC Discussions](https://github.com/alephn-org/rfcs/discussions) is the public review forum. Changes to license terms belong in a new version in the [licenses repository](https://github.com/alephn-org/licenses).

## Local build and verification

Use Python 3.10 or newer. Normal builds need only its standard library.

```sh
python3 build.py
python3 scripts/check.py
node --check assets/site.js
node --check assets/apply.js
node --check assets/choose.js
node --check assets/oscillator.js
python3 -B -m unittest discover -s tools/pairs
python3 -m http.server 8080 --directory dist
```

Open http://localhost:8080/ through the server. The fonts, art, search index and scripts are local. For an offline copy, run `python3 scripts/preview.py preview` after building, with an unused output directory. Open `preview/index.html` in a browser. The preview rewrites root-relative links and embeds search data. Deploy only `dist/`. The build deletes and recreates dist. Edit the sources first. Commit the rebuilt dist tree alongside the source when using CI.

## Cloudflare Workers Static Assets

Run from the repository root with Node 22 or newer, npm and Python available. Review the Worker name in wrangler.jsonc before the first deployment. Select an unused name in your account for an isolated test. Keep the existing production hostname unbound until you have checked the preview.

```sh
npx wrangler@4 login
npm run deploy
```

For Workers Git integration connect this repository, set the root to the repository root, set the build command to `python3 build.py && python3 scripts/check.py` and the deploy command to `npx wrangler@4 deploy`. If Python is unavailable in the builder, deploy the validated, committed dist tree with no build command. The included GitHub workflow checks content and link integrity. It has no deploy credentials.

Verify the workers.dev URL. In the Worker settings use Domains & Routes, add the custom domain alephn.org on your active Cloudflare zone, and check the existing origin and conflicting records before changing routing. No account IDs, tokens, or production DNS entries are embedded in this project.

- https://developers.cloudflare.com/workers/static-assets/
- https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/
- https://developers.cloudflare.com/workers/configuration/routing/custom-domains/

## Cloudflare Pages

For **Direct Upload** use the static ZIP supplied separately, or upload the contents of dist. The ZIP root must contain index.html. The repository ZIP includes build scripts and is unsuitable for that upload. With Wrangler, select or create the target Pages project first, then run `npm run pages` with its project name in package.json. Wrangler expects a directory.

For **Pages Git integration** select no framework preset and use dist as output. Build with `python3 build.py && python3 scripts/check.py` or use the committed build. Use the Custom domains screen of the Pages project. Pick one origin for the production hostname. Choose the Git workflow at project creation if you want Git builds.

- https://developers.cloudflare.com/pages/get-started/direct-upload/
- https://developers.cloudflare.com/pages/get-started/git-integration/
- https://developers.cloudflare.com/pages/configuration/custom-domains/

## Release acceptance

1. Open the root, /licenses/arl-1.0 and /licenses/arl-1.0#section-5-f. Check that both slash forms lead to the same license and preserve anchors. Extensionless hosts can use the flat file. Directory-first servers can use its byte-identical index. Both declare the same canonical URL.
2. Download /licenses/arl-1.0/legalcode.txt and /licenses/arl-1.0/legalcode.pdf, compare them to the files in content, and confirm the SHA256SUMS values. Check the 404 response for an absent URL.
3. Test the search dialog, narrow menu, sample notice, assessment worksheet and review export. All forms are browser-local. The contact link uses the organization address. The review form saves a local file. Confirm access to RFC Discussions before announcing public review.
4. Confirm the origin and the public contact path before announcing. Keep the previous build for rollback. For rollback redeploy the known-good bundle, then recheck the links above.

## Applying the license

The [adoption guide](content/HOW-TO-APPLY.md) provides a single curl command per platform. The Markdown guide pins a published revision of the scripts on GitHub. The web interface uses the production domain. Verify both script checksums on the preview host and again on the live domain. Serve `/arl.sh` for macOS and Linux and `/arl.ps1` for Windows PowerShell. The optional `/arl.bat` remains available for existing users. Rebuild the scripts in the licenses repository and copy all three scripts and `SCRIPT-SHA256SUMS` into `content/` before running the site build.

## Keeping the repositories in sync

The website includes copies so it builds without network access. With the three repositories checked out side by side as `website`, `licenses` and `rfcs`, run `python3 scripts/check.py` after building. The check also validates the corresponding files against the sibling repositories when present. Use a new release path for changed legal terms.

## Editing

- build.py contains the layouts and English content, resource indexes, sitemap and headers.
- assets contains the visual system, script, outlined aleph and subscript, 22-ellipse seal, small icon, outlined wordmark, archived engraving and self-hosted fonts. See the accompanying OFL notices in assets/fonts. The generated images and branding have no implied trademark clearance.
- content/ARL-1.0.txt is the release text. Only change rights through an explicitly versioned release. This package makes no claim of outside legal validation, OSI approval or an official SPDX-list entry.
- The typeset PDF is checked in. The symbol uses outlines of the Noto Serif mathematical aleph and Noto Sans Italic lowercase n. The wordmark adds Cormorant Garamond Bold. The PDF font and its OFL notice are in scripts/print-font. To reproduce that edition, install ReportLab and Poppler. Run `python3 scripts/print_edition.py`, `python3 scripts/check_print.py`, rebuild and review each page. Revisit the section grouping in the script before using it for a new edition.
- Index entries are regenerated from the source. All ARL sections are addressable. The legacy mark and logo asset URLs still resolve.
- Previously published examples under **/research/** remain accessible by their original URLs. They are excluded from navigation, search results and the sitemap.
- The [Pairs tool](tools/pairs/README.md) explicitly adopts ARL 1.0 for its own directory. Other website materials and third-party fonts retain their own terms.
