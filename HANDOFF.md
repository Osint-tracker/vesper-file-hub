# Automated Vesper handoff

GitHub-hosted standard public runners only. No paid runners, LFS, packages, or hosting.

**Everything pushed to this public repository is immediately public, even before a release is created.** Only stage files cleared for public redistribution, including all embedded assets. Never push credentials, personal information, or uncertain Mixamo-derived content. Deleting a branch does not guarantee removal of Git objects.

From a fresh clone of the hub, use a unique tag, e.g. `12A-evidence`:

```sh
git clone https://github.com/Osint-tracker/vesper-file-hub.git
cd vesper-file-hub
git switch -c handoff/12A-evidence
python3 tools/prepare_handoff.py 12A-evidence /absolute/path/to/cleared-report.md /absolute/path/to/cleared-evidence.zip --confirm-public-redistribution
git add handoff/
git commit -m 'Stage cleared 12A evidence'
git push origin HEAD
```

Replace paths with actual files. Verify manifest and redistribution before push. Parts are at most 80 MiB, each final file below 2 GiB, each batch at most 4 GiB. GitHub also imposes a 2 GiB push limit; if needed push parts in multiple commits under that limit, and commit/push `handoff/manifest.json` LAST (the workflow triggers only on changes to that manifest). Avoid accumulating large binary history: use this route sparingly; it does not eliminate Git storage growth. Do not retry with a different tag if a partial draft exists without first inspecting it.

Inspect Actions and release assets. Report actual public URLs, sizes and checksums, and verify anonymous downloads. A successful GitHub runner download does not prove a separate ChatGPT environment can download the asset.

If automatic push triggering is suppressed by the credential, use workflow_dispatch on the handoff branch via GitHub UI. Do not claim success until the workflow completes. Use unique tags; do not overwrite existing releases.
