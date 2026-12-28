# Changelog

What changed, and what it means for people using or running the Housing pages.

## 2026-12-28: Security headers, map libraries, saved files and CSV

| Change | What users may notice | What it means for staff |
| --- | --- | --- |
| Leaflet 1.9.4, Esri Leaflet 3.0.12, MapLibre 4.7.1 and Turf 6.5.0 are served from this site, not public CDNs | Nothing: same versions | Update the files in `vendor/` for future releases |
| Pages run only this site's own scripts | Nothing | Adding an outside script needs its site added in `_headers`. The wastewater siting draft has a slightly looser rule there because Turf 6.5.0 needs it |
| Harbor Planner saves, and wastewater projects opened from a file, have `<`, `>` and `"` removed from their text | Parcel names in a reopened wastewater project lose those characters. Existing files and save codes still open | None |
| Only secogct.gov sites can show these pages in a frame | Embedded elsewhere, they go blank. Links still work | Add allowed sites to `frame-ancestors` in `_headers`, in both places |
| Browsers always use the secure address (HTTPS) for a year after a visit | Nothing | Cloudflare manages the certificate |
| Camera, microphone and location are blocked | Nothing: the pages don't use them | A feature that needs one must change `_headers` |
| CSV cells that start like a formula (`=`, `+`, `-`, `@`) get a leading `'`, in the Redevelopment Explorer export and the wastewater results. Numbers and a lone `-` are left alone | Rarely, a `'` before a value | None |

The wastewater drafts stay at the same addresses for their reviewers.

**To undo:** revert the merge on GitHub.
