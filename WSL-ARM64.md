# Herdr for WSL2 on Linux ARM64

Download `herdr-wsl-arm64-menu` from the successful **Herdr WSL ARM64** run
in this fork. Extract the ZIP, then run the following in its directory in
a fresh WSL terminal outside Herdr. Check that `uname -m` prints `aarch64`.

```sh
sha256sum -c SHA256SUMS &&
  install -Dm755 herdr "$HOME/.local/bin/herdr-menu" &&
  "$HOME/.local/bin/herdr-menu" --session menu-test
```

This keeps the original Herdr executable and default session intact.
The test session uses the same user settings.

- On WSLg, check that `WAYLAND_DISPLAY` is set and `wl-paste` is available.
  On Debian or Ubuntu, `sudo apt install wl-clipboard` provides both
  `wl-paste` and `wl-copy`.
- Copy some plain text in Windows. Right-click in a pane and choose **Paste**.
  The target is the pane you clicked. The menu does not rebind Ctrl+V.
- Herdr normally copies on mouse release and clears the selection.
  For manual **Copy**, set `copy_on_select = false` in the existing `[ui]`
  section of `~/.config/herdr/config.toml`, then select text and right-click
  in the same pane. Copy is dimmed without a selection.
- If a pane app handles right-clicks itself, right-click the pane frame.

## Redistribution

This unofficial fork modifies the Herdr pane menu, selection behavior,
Wayland clipboard reads, tests and quick start. See CHANGES.txt and
THIRD-PARTY-NOTICES.txt in the archive. Keep these with LICENSE and
LICENSE-ghostty when redistributing the binary.
