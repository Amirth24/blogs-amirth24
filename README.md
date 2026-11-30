# blogs-amirth24

Personal notes site, published from a curated `Post/` directory in my Obsidian vault.
Built with Hugo and a custom theme (no external theme dependency), deployed to GitHub Pages at
blogs.amirth24.in. The design intentionally mirrors the portfolio at amirth24.in: same tokens
(`--color-ink/accent/brass/rule/base`), same fonts (Fraunces display, Spline Sans body,
JetBrains Mono labels), same 768px measure, section-rule-with-punched-label pattern, and
staggered reveal-on-scroll. Layouts live in `layouts/`, design system in `assets/css/main.css`.

## How it works

1. Write a post in the vault: `SecondBrain/Post/<name>.md`, using `Post/_template.md` as a starting point.
2. Keep `status: draft` while working on it - it will not be synced or published.
3. When it's ready, set `status: ready`.
4. Run the sync script here: `uv run --no-project python3 scripts/sync_vault_posts.py`
   This copies ready/published posts into `content/posts/` with Hugo-compatible frontmatter.
   The vault path comes from the `OBSIDIAN_VAULT_PATH` env var (same one Hermes uses),
   falling back to the default vault location if unset - set it in your shell/.env on a
   new machine and nothing else here needs to change.
5. Preview locally: `hugo server -D` then open http://localhost:1313
6. Commit and push to `main` - GitHub Actions builds and deploys to GitHub Pages automatically.

Nothing outside `Post/` in the vault is ever touched by this pipeline. That folder is the entire
public/private boundary - if a note isn't in there, it does not go out.

## One-time setup still needed

- Create the GitHub repo and push this project (`git remote add origin ...`, `git push -u origin main`).
- In the repo's Settings -> Pages, set Source to "GitHub Actions".
- At your DNS provider for amirth24.in, add a CNAME record: `blogs` -> `<your-github-username>.github.io`.
- Wait for DNS to propagate, then GitHub Pages will serve it over HTTPS once the custom domain is verified.
