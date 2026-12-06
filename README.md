# StudentWeis Homebrew tap

## CLI tools

Install a CLI by its full formula name:

```sh
brew install studentweis/tap/coord
brew install studentweis/tap/situ
brew install studentweis/tap/mdref
```

These formulae install upstream binaries on Apple Silicon and Intel Macs, and on ARM64 and x86-64 Linux. Each archive must have a published GitHub SHA-256 digest.

## Ropy

Install the macOS clipboard manager from the official upstream release:

```sh
brew install --cask studentweis/tap/ropy
```

Apple Silicon and Intel Macs use their respective DMGs. Upgrade with `brew upgrade --cask ropy`; Ropy's own updater is disabled for Cask installs. Uninstall with `brew uninstall --cask ropy`. Clipboard history and preferences are preserved.

Current releases are unsigned. At the user's request, this self-hosted Cask automatically removes only `com.apple.quarantine` from the installed `Ropy.app`, including with a custom `--appdir`. Other extended attributes are preserved; no `sudo` is used. An absent attribute is harmless; other command errors stop installation and print the error. This does not sign or notarize the application. If macOS still blocks launch, review the source and allow Ropy in System Settings → Privacy & Security.

## Synchronization

This repository owns the formula and cask renderer (`scripts/sync.py`) and the shared reusable workflow (`.github/workflows/publish-tap.yml`). Upstream repositories call `publish-tap.yml` after a stable GitHub Release succeeds using a tap-scoped SSH deploy key. In addition, the **Sync tap** workflow checks all projects every six hours and can be dispatched manually. Only stable releases with valid SHA-256 digests are accepted, and downgrades or same-version digest changes are rejected.

## Maintenance

```sh
python3 -m unittest discover -s scripts/tests
for file in Formula/*.rb Casks/*.rb; do ruby -c "$file"; done
brew style Formula/*.rb Casks/*.rb
```

Before changing packaging, test installation, managed update behavior, and uninstallation in an isolated environment without overwriting an existing app.
