# Designed by Hannah (version B)

Same site as [designedbyhannah](https://github.com/tait-adam/designedbyhannah), with Tailwind replaced by semantic markup and one hand-written stylesheet.

Plain HTML website in English, Spanish and Catalan. Every page contains its full text, so search engines and AI agents can read it without running JavaScript.

- `content/` – what the site says. `en.json`, `es.json`, `ca.json` hold page text; `projects.json` holds the mural projects; `images.json` lists photo sizes; `photo-descriptions.json` describes each photo for search engines and screen readers; `last-changed.json` is maintained automatically for the sitemap; `site.json` holds the email, social links and form address.
- `src/` – `site.css` is the site's stylesheet, written by hand with colours, fonts and spacing set at the top; `site.js` is all the behaviour; `photoswipe.*` is the third-party photo viewer. Original logo and portrait files are here too.
- `docs/` – the finished website. Generated: don't edit by hand.

Rebuild after editing: `python3 build.py`. Preview: `python3 preview.py`, then open http://localhost:4174.

## Publishing
Host the `docs/` folder. On GitHub: Settings → Pages → Deploy from a branch → `main` / `docs`, then set the custom domain. The site expects to sit at the root of a domain; to test at `name.github.io/repo`, set `base_path` in `content/site.json` to `/repo`, rebuild, and set it back to empty before going live.

## Contact form
While `form_endpoint` in `content/site.json` is empty, Submit opens the visitor's email app with the message filled in. To send directly from the page, paste in the form address from a form service (e.g. Formspree) and rebuild.
