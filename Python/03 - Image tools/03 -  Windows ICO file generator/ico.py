import argparse
import os
import sys
import tempfile
import subprocess
from pathlib import Path

script_dir = os.path.dirname(os.path.abspath(__file__))
libs_path = os.path.join(script_dir, 'lib')
sys.path.insert(0, libs_path)

try:
    from PIL import Image
except Exception:
    Image = None

def die(msg: str, code: int = 1):
    print(f"[!] {msg}")
    sys.exit(code)

def ensure_pillow():
    if Image is None:
        die("Pillow is not installed. Install with: pip install pillow")

def to_ico(input_path: Path, output_path: Path, sizes=(16, 24, 32, 48, 64, 128, 256)):
    ensure_pillow()
    img = Image.open(input_path)
    if img.mode not in ("RGBA", "RGB"):
        img = img.convert("RGBA")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="ICO", sizes=[(s, s) for s in sizes])
    return output_path

def have_pyinstaller():
    try:
        subprocess.run(["pyinstaller", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except Exception:
        return False

STUB_CODE = r"""# -*- coding: utf-8 -*-
# Minimal GUI-less app used only to carry an icon in its .exe.
# It does nothing, exits immediately, and has no console when built with --noconsole.
import sys
if __name__ == "__main__":
    sys.exit(0)
"""

def build_exe_with_icon(ico_path: Path, exe_name: str, onefile: bool = True, noconsole: bool = True, extra_pyinstaller_args=None):
    if extra_pyinstaller_args is None:
        extra_pyinstaller_args = []
    if not have_pyinstaller():
        die("PyInstaller not found. Install with: pip install pyinstaller")

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        stub = td_path / "app_stub.pyw"
        stub.write_text(STUB_CODE, encoding="utf-8")

        cmd = [
            "pyinstaller",
            str(stub),
            "--name", exe_name,
            "--icon", str(ico_path),
        ]
        if onefile:
            cmd.append("--onefile")
        if noconsole:
            cmd.append("--noconsole")
        cmd.extend(extra_pyinstaller_args)

        print("[*] Running:", " ".join(cmd))
        proc = subprocess.run(cmd)
        if proc.returncode != 0:
            die("PyInstaller failed. See the output above for details.")

        dist_dir = td_path / "dist"
        built_exe = dist_dir / f"{exe_name}.exe"
        if not built_exe.exists():
            candidates = list(dist_dir.rglob(f"{exe_name}.exe"))
            if candidates:
                built_exe = candidates[0]
            else:
                die("Could not locate built .exe in PyInstaller dist output.")

        final_path = Path.cwd() / f"{exe_name}.exe"
        final_path.write_bytes(built_exe.read_bytes())
        print(f"[*] Built exe: {final_path}")
        return final_path


def _list_compatible(dir_path: Path):
    exts = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".webp"}
    try:
        return sorted([p for p in dir_path.iterdir() if p.is_file() and p.suffix.lower() in exts])
    except FileNotFoundError:
        return []

def _prompt_choose(candidates):
    print("[*] Select from compatible files in directory:")
    for idx, f in enumerate(candidates, start=1):
        print(f"   {idx}. {f.name}")
    while True:
        choice = input("Enter number of image to use: ").strip()
        try:
            choice_i = int(choice)
            if 1 <= choice_i <= len(candidates):
                return candidates[choice_i - 1].resolve()
            print(f"Please enter a number between 1 and {len(candidates)}.")
        except ValueError:
            print("Please enter a valid number.")

def main():
    parser = argparse.ArgumentParser(
        description="Create a Windows .ico from an image and (optionally) build a tiny .exe that uses that icon."
    )
    # Make image optional so running in IDLE (F5) or double-click works
    parser.add_argument("image", nargs="?", default=None,
                        help="Input image (PNG, JPG, etc.). If omitted, you'll be prompted to choose from compatible files in the directory.")
    parser.add_argument("--dir", default=".",
                        help="Directory to search when prompting (default: current directory).")
    parser.add_argument("--out-ico", default=None, help="Output .ico path (default: same name as input, with .ico).")
    parser.add_argument("--sizes", default="16,24,32,48,64,128,256",
                        help="Comma-separated icon sizes to embed in the .ico (default: 16,24,32,48,64,128,256).")
    parser.add_argument("--make-exe", default=None,
                        help="If set, build a tiny Windows .exe with this name using the generated .ico (requires PyInstaller).")
    parser.add_argument("--no-onefile", action="store_true", help="Do not use PyInstaller --onefile.")
    parser.add_argument("--console", action="store_true", help="Show console window for the stub app.")
    parser.add_argument("--pyi-args", default="", help="Extra PyInstaller args (quoted string), e.g. '--uac-admin'.")

    args = parser.parse_args()

    # Resolve search directory
    search_dir = Path(args.dir).expanduser().resolve()
    if not search_dir.exists():
        die(f"Search directory not found: {search_dir}")

    input_path = None

    if args.image:
        # If an image path was provided, try to use it; if missing, fall back to prompt in its directory
        candidate = Path(args.image).expanduser().resolve()
        if candidate.exists() and candidate.is_file():
            input_path = candidate
        else:
            # Prompt in the provided path's parent if it looks like a path, else use search_dir
            probe_dir = candidate.parent if candidate.parent.exists() else search_dir
            candidates = _list_compatible(probe_dir)
            if not candidates:
                die(f"Input image not found: {candidate} and no compatible images found in {probe_dir}")
            print(f"[!] Input not found: {candidate}")
            input_path = _prompt_choose(candidates)
    else:
        # No image provided -> interactive selection in search_dir
        candidates = _list_compatible(search_dir)
        if not candidates:
            die(f"No compatible images found in {search_dir}. Supported: PNG, JPG, JPEG, BMP, GIF, TIFF, WEBP.")
        input_path = _prompt_choose(candidates)

    # Determine ico output path
    ico_out = Path(args.out_ico).expanduser().resolve() if args.out_ico else input_path.with_suffix(".ico")

    # Parse sizes
    try:
        sizes = tuple(int(s.strip()) for s in args.sizes.split(",") if s.strip())
        if not sizes:
            raise ValueError
    except Exception:
        die("Invalid --sizes value. Example: --sizes 16,24,32,48,64,128,256")

    print(f"[*] Creating .ico: {ico_out}")
    to_ico(input_path, ico_out, sizes=sizes)
    print("[*] Done writing .ico")

    if args.make_exe:
        exe_name = args.make_exe
        onefile = not args.no_onefile
        noconsole = not args.console
        extra = args.pyi_args.strip()
        extra_parts = extra.split() if extra else []
        print(f"[*] Building .exe '{exe_name}.exe' with icon {ico_out} ...")
        build_exe_with_icon(ico_out, exe_name, onefile=onefile, noconsole=noconsole, extra_pyinstaller_args=extra_parts)
        print("[*] Finished building .exe")
        
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Cancelled by user")
