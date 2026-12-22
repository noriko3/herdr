"""Collect the locked Herdr Linux runtime graph and supplemental notices."""
import json
import re
import subprocess
import sys
from pathlib import Path
from shutil import copyfile

TARGET = sys.argv[2] if len(sys.argv) > 2 else "aarch64-unknown-linux-musl"
ARCH = {"aarch64-unknown-linux-musl": "ARM64", "x86_64-unknown-linux-musl": "x64"}[TARGET]
SUPPLEMENT = Path("distribution/wsl-notices")
# The four published crates omit the workspace MIT license. Their release
# tags in ratatui/ratatui contain identical LICENSE files.
FALLBACKS = {
    "ratatui v0.30.0": "ratatui-0.30.0",
    "ratatui-core v0.1.0": "ratatui-0.30.0",
    "ratatui-crossterm v0.1.0": "ratatui-0.30.0",
    "ratatui-widgets v0.3.0": "ratatui-0.30.0",
    "ghostty-vt v0.0.0": None,  # Herdr's local Rust binding
}
LICENSE = re.compile(r"^(licen[sc]e|copying|unlicense)", re.I)
NOTICE = re.compile(r"^(copyright|notice|authors|third[-_]party)", re.I)


def cargo(*args):
    return subprocess.check_output(["cargo", *args, "--locked"], text=True)


def collect():
    lines = cargo("tree", "-p", "herdr", "--target", TARGET, "-e", "normal",
                  "--prefix", "none", "--no-dedupe", "-f", "{p}")
    active = {line.split(" (")[0] for line in lines.splitlines()}
    metadata = json.loads(cargo("metadata", "--format-version", "1",
                                "--filter-platform", TARGET))
    sections = {}
    for p in metadata["packages"]:
        key = p["name"] + " v" + p["version"]
        if key not in active:
            continue
        if key in sections:
            sys.exit(f"Ambiguous package source: {key}")
        root = Path(p["manifest_path"]).parent
        files = sorted(f for f in root.iterdir() if f.is_file()
                       and (LICENSE.match(f.name) or NOTICE.match(f.name)))
        if p["license_file"]:
            extra = root / p["license_file"]
            if extra not in files:
                files.append(extra)
        if not any(LICENSE.match(f.name) for f in files) and not p["license_file"]:
            if key not in FALLBACKS:
                sys.exit(f"Missing license text: {key}")
            source = FALLBACKS[key]
            files.append(SUPPLEMENT / (source + ".txt") if source else Path("LICENSE"))
        texts = [f"===== {key} | {p['license'] or 'see license file'} ====="]
        for f in files:
            text = f.read_text(encoding="utf-8").strip()
            if not text:
                sys.exit(f"Empty notice: {key} / {f.name}")
            texts.extend([f.name, text])
        sections[key] = "\n\n".join(texts)
    if active != set(sections) or not {"tokio", "portable-pty"} <= {k.split()[0] for k in active}:
        sys.exit(f"Unexpected dependency graph. Missing: {active - set(sections)}")
    print(f"Collected notices for {len(active)} Cargo packages on {TARGET}")
    return [sections[key] for key in sorted(sections)]


out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
sections = collect()
for name in ["rust-1.96.1", "musl-1.2.5", "zig", "uucode-2826a37",
             "uucode-hoehrmann", "uucode-unicode", "wuffs-7411f48"]:
    text = (SUPPLEMENT / (name + ".txt")).read_text(encoding="utf-8").strip()
    if not text:
        sys.exit("Empty supplemental license: " + name)
    sections.append(f"===== {name} =====\n\n{text}")
for credit in ["Wez Furlong", "Tokio Contributors", "Florian Dehau"]:
    if not any(credit in part for part in sections):
        sys.exit("Missing attribution: " + credit)
(out / "THIRD-PARTY-NOTICES.txt").write_text("\n\n".join(sections) + "\n", encoding="utf-8")
copyfile("LICENSE", out / "LICENSE")
copyfile("vendor/libghostty-vt/LICENSE", out / "LICENSE-ghostty")
guide = f"WSL-{ARCH}.md"
copyfile(guide, out / guide)
changes = (SUPPLEMENT / "CHANGES.txt").read_text(encoding="utf-8")
changes = changes.replace("ARM64", ARCH).replace("wsl-arm64-menu", f"wsl-{ARCH.lower()}-menu")
(out / "CHANGES.txt").write_text(changes, encoding="utf-8")
