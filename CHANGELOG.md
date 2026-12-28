# Changelog

All notable changes to blogs.amirth24.in. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning: [SemVer](https://semver.org/). A tag is cut only after a merge is live and verified.

## [Unreleased]

## [0.1.0] - 2026-12-28

First tagged state. Entries are backfilled from merged PRs and commits.

### Added
- Hugo site with posts synced from the notes vault, GitHub Pages deploy, and the first post, "Teaching an agent to clear 1,201 emails without deleting one" (2026-12-09).
- RSS feed carrying full post content, and the first post's figures.
- Share cards: per-post `image` front matter, `twitter:image:alt`, and a build that fails when a post declares an image file that isn't there (#1).
- BlogPosting / Blog / Person entity graph in one JSON-LD source, linked to the portfolio's `#person` (#1).
- `scripts/verify_build.py` runs in `deploy.yml` before publishing (#1).
- Stamped share card for the first post, 1200x630 (#3).

### Changed
- Post copy: the description and intro no longer promise a number of items; the section opener counts them instead (#2).
- Feed check compares items to built post pages instead of a fixed minimum.
- Tag pages removed from the sitemap (#1).

### Removed
- The scaffold "Hello" post (zero impressions; now 404) (#4).

[Unreleased]: https://github.com/Amirth24/blogs-amirth24/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Amirth24/blogs-amirth24/releases/tag/v0.1.0
