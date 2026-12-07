# Quantum Loop Bridge — public developer preview

Local-first conversation metadata capture. No accounts, hosted model APIs, or network calls required. Python 3 on Linux/Termux-compatible filesystems supporting hard links.

```sh
git clone --branch pf1/bridge-public-preview https://github.com/proclean808/quantum-loop.git
cd quantum-loop/bridge-preview
python3 threadlocker.py --self-test
```

Import an explicitly selected export after inspecting its format:

```sh
python3 threadlocker.py /path/to/shared_conversations.json --root "$HOME/.threadlocker/registry"
```

Expected input is a JSON array of objects with `conversation_id` and `share_id` or `id`. Records are metadata only, not transcripts. The source digest is a fingerprint, not proof of provenance. Existing registry entries are not overwritten. Keep the registry private; never commit actual exports or records. Use a private registry directory you control. This preview does not implement cross-device sync, signed grants, transcript retrieval, or a hosted ChatGPT integration. No SOC 2 or production security assurance is claimed.

## Local smoke evidence

Two tests passed on the development sandbox: ingest/deduplication (including source fingerprint, metadata-only status and file mode) and invalid input rejection. CI results are separate. Source SHA-256: `a08093b140ed2a9eca77ffb9ffe5bcf69ac63da41322f313f7f50fb9ca1217bf`.

License: repository MIT license; retain upstream notices.
