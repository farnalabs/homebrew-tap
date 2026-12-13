# Farna Control Homebrew tap

A Homebrew tap for [Farna Control](https://farna.dev), a self-hosted agent
governance platform for agentic SDLC pipelines.

This tap is the early channel for the macOS app while an upstream
[`homebrew/cask`](https://github.com/Homebrew/homebrew-cask) submission is
pending. Once the cask is accepted upstream you will be able to
`brew install --cask farna-control`; until then use the fully qualified name
below.

## Install

```sh
brew install --cask farnalabs/tap/farna-control
```

This downloads the signed, notarized, and stapled DMG and copies
`Farna Control.app` into `/Applications`. The first install pulls a DMG of
roughly 400 MB, so the download can take a while.

## First launch and upgrades

macOS asks for permission the first time the app opens, because Homebrew
quarantines the download. Click Open in the dialog, and the app does not run
until you do. After that, Homebrew carries the approval across
`brew upgrade --cask` when the new version is signed by the same developer, so
the dialog normally does not appear again; if it cannot carry the approval, it
warns during the upgrade and macOS may ask again at the next launch.

## Upgrade

```sh
brew upgrade --cask farna-control
```

Then open the app again. The macOS app has no in-app self-update: the package
manager owns the app bytes, so the only supported upgrade path is Homebrew
re-running the download and replacing the installed bundle.

## Uninstall

```sh
brew uninstall --cask farnalabs/tap/farna-control
```

A plain uninstall removes the app bundle but leaves your local user data
(including `~/Library/Application Support/Farna Control`) in place.

To also remove that user data:

```sh
brew uninstall --zap --cask farnalabs/tap/farna-control
```

`--zap` deletes `~/Library/Application Support/Farna Control`. Only use it when
you intend to discard local state.

## How the cask is kept current

`.github/workflows/bump-cask.yml` runs hourly, on demand, and on a
`release-published` repository dispatch. It reads the latest public
`farnalabs/farna-control` release with this repository's own `GITHUB_TOKEN`,
verifies the `SHA256SUMS` digests and the DMG download URLs, and commits a cask
update when a newer version is published. It refuses to downgrade and never
deletes user data on upgrade.

## Development

Render the cask from a version and two DMG hashes:

```sh
python3 scripts/render_cask.py \
  --version 0.4.10 \
  --arm-sha fec4fb5607d3b13f732f7f0c75c47da5e807a627be8595a384017d875fed4c7c \
  --intel-sha 2c3d9b8645a6cb7e595572befc43436e95ecdbe6bde8d859ad1f1b88f8fe2f18 \
  --output Casks/farna-control.rb
```

Check the committed cask matches the render script:

```sh
python3 scripts/render_cask.py --check \
  --version 0.4.10 \
  --arm-sha fec4fb5607d3b13f732f7f0c75c47da5e807a627be8595a384017d875fed4c7c \
  --intel-sha 2c3d9b8645a6cb7e595572befc43436e95ecdbe6bde8d859ad1f1b88f8fe2f18
```

Run the tests (standard library only, no pytest):

```sh
python3 -m unittest discover -s tests -v
```
