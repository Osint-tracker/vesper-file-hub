# Automated Vesper handoff

GitHub-hosted standard public runners only. No paid runners, LFS, packages, or hosting.

The File Hub repository and release metadata are public. There are two explicit handoff modes:

- `public`: only files and embedded assets with verified redistribution rights; the manifest sets `redistribution_verified: true`.
- `private`: one pre-encrypted 7z archive for the personal project; the manifest sets `redistribution_verified: false`, `private_handoff: true`, and records AES-256/name encryption. The archive is publicly reachable but its contents and filenames require the password. The password must never enter Git, the manifest, a workflow log, a commit message, or a release note.

## Public handoff

From a fresh clone, use a unique tag such as `12A-evidence`:

```sh
git clone https://github.com/Osint-tracker/vesper-file-hub.git
cd vesper-file-hub
git switch -c handoff/12A-evidence
python3 tools/prepare_handoff.py 12A-evidence /absolute/path/to/cleared-report.md /absolute/path/to/cleared-evidence.zip --confirm-public-redistribution
git add handoff/
git commit -m 'Stage cleared 12A evidence'
git push origin HEAD
```

## Private encrypted handoff

The source archive is created outside the repository. Use a password manager or an interactive secret input; never put the password in shell history, a file tracked by Git, a manifest, or a log. The 7z archive must use AES-256 and encrypted filenames (`-mhe=on`):

```sh
read -r -s VESPER_HANDOFF_PASSWORD
export VESPER_HANDOFF_PASSWORD
7z a -t7z -mhe=on -mx=0 -p"$VESPER_HANDOFF_PASSWORD" \
  /tmp/Vesper_12A_Osowiec_private.7z /absolute/path/Vesper_12A_Osowiec.zip
unset VESPER_HANDOFF_PASSWORD

git switch -c handoff/12A-private
python3 tools/prepare_handoff.py 12A-private /tmp/Vesper_12A_Osowiec_private.7z --private-encrypted
git add handoff/
git commit -m 'Stage encrypted private 12A handoff'
git push origin HEAD
```

The source archive can contain personal-project assets whose public redistribution is not cleared. Do not claim those licenses are verified; private mode deliberately records that they are not. The outer filename, release tag, size and SHA-256 remain public metadata.

## Limits and verification

Parts are at most 80 MiB, each final file below 2 GiB, each batch at most 4 GiB. GitHub also imposes a 2 GiB push limit; if needed push parts in multiple commits under that limit, and commit/push `handoff/manifest.json` LAST (the workflow triggers only on changes to that manifest). Avoid accumulating large binary history: this route does not eliminate Git storage growth.

Inspect the manifest and staged contents before pushing. Use unique tags; never overwrite an existing release or retry under a different tag after a partial draft without inspecting it.

The workflow in `.github/workflows/publish-handoff.yml` reconstructs and hashes every file, creates a draft, uploads through the GitHub runner, publishes the release, and verifies anonymous downloads. If automatic push triggering is suppressed by the credential, use `workflow_dispatch` on the same handoff branch. Do not claim success until the Action completes and the direct anonymous URLs, byte sizes and SHA-256 values have been checked. A successful runner download does not prove a separate ChatGPT environment can download the asset.

Never use direct `gh release upload` from the Codex environment. Keep the password separate from the repository and public logs. No billing, paid services, LFS, Packages, or external hosting are allowed.
