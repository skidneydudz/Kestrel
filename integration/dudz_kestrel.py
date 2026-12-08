"""DudZ | Fetch and verify one supported Kestrel model, then optionally run it locally."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request

REPO = "jamescaden/Kestrel"
REVISION = "c605e9d2f120303b2852dc8cffe5dba15c3cd14d"
OSMIUM_REPO = "jamescaden/Kestrel-Osmium-1.5B"
OSMIUM_REVISION = "9362134e251b6532f2ebfa87a570fbd463af59b3"
OSMIUM_LAUNCHER = "346947aff2a53e2d2a7906eabc3d66713f94193ba199856e64fd31f0d466baf1"
OSMIUM_PROFILES = {"OsmiumQuick": ("Quick", "quick"), "OsmiumCompact": ("Compact", "combined")}
MODELS = {
    "Fast": (13672916705, "5d84c54c240d3693c527cab7640d4e5848384ba29fd4d45fa1d814e36c0b815d"),
    "Compact": (13226749358, "e3e3d1762f4da73a88fbcaac9cb8e7ce177d92d14064bad6700aa22582997d0d"),
    "OsmiumQuick": (2317793985, "ee9d4a14ecc15dc2bd3b7f4e1229c6c52ee51a4de8b73a00cff1078976f29b12"),
    "OsmiumCompact": (2304645347, "a28063547f9dae66c951ca528d31a7ddcbf455bbfc7f3e6f60fa4a024e9692fa"),
}
RUNTIMES = {
    "kz-windows": ("Kestrel-Windows-x64-cuda-13.5.zip", 227931276, "9c3e13d68a37969df6300ab3b185d795abc592d28db4c7deece9fa48073f2fc9"),
    "kz-linux": ("Kestrel-Linux-x64-cuda-13.5.tar.gz", 229510716, "312103295989f8f7d09d337864323bff7012f2d2996331eb63418f181a9fed12"),
    "osmium-windows": ("Kestrel-Osmium-Windows-x64.zip", 51665370, "d6d000bb89c1a4b41e40562a6d4f3e66821e02486bb0eabfb29008a7c7ad35a9"),
}


def verify(path, expected):
    size, digest = expected
    if path.stat().st_size != size:
        raise ValueError(f"Unexpected size for {path.name}")
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 << 20), b""):
            h.update(block)
    if h.hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def fetch(repo, revision, name, expected, directory, download):
    directory = Path(directory).expanduser().resolve()
    path = directory / name
    if path.exists():
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular file at {path}")
        verify(path, expected)
        return path
    if not download:
        raise FileNotFoundError(f"Missing {path}. Use --download to fetch this model.")
    directory.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/{repo}/resolve/{revision}/{path.name}"
    with tempfile.TemporaryDirectory(dir=directory) as scratch:
        tmp = Path(scratch) / "model.part"
        total = 0
        with urllib.request.urlopen(url, timeout=120) as src, tmp.open("xb") as dst:
            if not src.geturl().startswith("https://"):
                raise ValueError("Expected HTTPS")
            for block in iter(lambda: src.read(4 << 20), b""):
                total += len(block)
                if total > expected[0]:
                    raise ValueError("Oversized download")
                dst.write(block)
                if sys.stderr.isatty():
                    print(f"\r{name} {100*total/expected[0]:5.1f}%", end="", file=sys.stderr, flush=True)
        if sys.stderr.isatty():
            print(file=sys.stderr)
        verify(tmp, expected)
        os.link(tmp, path)  # Atomic publication without overwriting another download.
    return path


def model_source(layout):
    if layout not in MODELS:
        raise ValueError(f"Choose one of {', '.join(MODELS)}")
    if layout in OSMIUM_PROFILES:
        filename = f"Kestrel-{OSMIUM_PROFILES[layout][0]}.dosm"
        return OSMIUM_REPO, OSMIUM_REVISION, filename
    return REPO, REVISION, f"DudZ-Kestrel-{layout}.kz"


def load_from_hub(layout, directory, *, download=False):
    """Return a verified local model path. Network access requires download=True."""
    source = model_source(layout)
    return fetch(*source, MODELS[layout], directory, download)


def runtime_key(layout, system):
    if layout in OSMIUM_PROFILES:
        if system != "win32":
            raise ValueError("The published Osmium runtime requires Windows x64 with NVIDIA CUDA")
        return "osmium-windows"
    if system == "win32":
        return "kz-windows"
    if system.startswith("linux"):
        return "kz-linux"
    raise ValueError("Public KZ runtimes require Windows x64 or Linux x64")


def fetch_runtime(layout, directory):
    """Download a matching archive. Extraction and launch remain separate steps."""
    repo, rev, _ = model_source(layout)
    name, size, digest = RUNTIMES[runtime_key(layout, sys.platform)]
    return fetch(repo, rev, name, (size, digest), directory, True)


def command(system, runtime, model, layout, port, check):
    if runtime_key(layout, system) == "osmium-windows":
        args = [sys.executable, "-I", "-B", str(runtime / "run.py"),
                "--profile", OSMIUM_PROFILES[layout][1], "--model", str(model), "--port", str(port)]
        return args + (["--check-only"] if check else [])
    if system == "win32":
        args = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File", str(runtime / "Start-Kestrel.ps1"),
                "-ModelDirectory", str(model.parent), "-Model", layout, "-Port", str(port)]
        return args + (["-CheckOnly"] if check else [])
    if system.startswith("linux"):
        args = [sys.executable, str(runtime / "run.py"), str(model), "--port", str(port)]
        return args + (["--check-only"] if check else [])
    raise ValueError("Public native launchers currently support Windows and Linux x64")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("layout", choices=MODELS)
    ap.add_argument("--models", type=Path, default=Path.cwd())
    ap.add_argument("--download", action="store_true", help="Fetch missing weights and verify their pinned digest")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--download-runtime", action="store_true", help="Also fetch the matching runtime archive into --models without extracting or executing it")
    group.add_argument("--runtime", type=Path, help="Trusted, verified, extracted native runtime directory")
    ap.add_argument("--check-only", action="store_true", help="Check the runtime without starting chat")
    ap.add_argument("--port", type=int, default=8080)
    args = ap.parse_args()
    if not 1024 <= args.port <= 65535:
        ap.error("Choose a port from 1024 through 65535")
    if args.check_only and not args.runtime:
        ap.error("--check-only requires --runtime")
    if args.runtime or args.download_runtime:
        key = runtime_key(args.layout, sys.platform)
    path = load_from_hub(args.layout, args.models, download=args.download)
    print("Verified", path.name, flush=True)
    if args.download_runtime:
        archive = fetch_runtime(args.layout, args.models)
        print("Verified", archive.name, flush=True)
        print("Follow the release signature and setup guide before extracting the runtime.")
    if args.runtime:
        runtime = args.runtime.expanduser().resolve(strict=True)
        launcher, pin = {
            "kz-windows": ("Start-Kestrel.ps1", "452acf28ed743a664e813b2c619b3360938a18314c83fcb4e869c2ad243b2a00"),
            "kz-linux": ("run.py", "80dd4c6c3b8a40d97a88a397667791226ed2ca197c74f0fad125f52014228542"),
            "osmium-windows": ("run.py", OSMIUM_LAUNCHER),
        }[key]
        if hashlib.sha256((runtime / launcher).read_bytes()).hexdigest() != pin:
            raise ValueError("Use the matching verified, unmodified runtime for this model")
        env = dict(os.environ)
        env.pop("KESTREL_CONTAINER", None)
        cmd = command(sys.platform, runtime, path, args.layout, args.port, args.check_only)
        return subprocess.call(cmd, cwd=runtime, env=env)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
