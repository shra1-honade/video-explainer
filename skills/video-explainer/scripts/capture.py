"""Capture real product screens via HyperFrames' headless Chrome, at 2x retina scale.

Single page (for `page:` / `receipt:` scenes):
  capture.py URL OUT_PNG [--width 960] [--height 4000] [--mobile]
  Default --width 960 outputs a crisp 1920px-wide PNG for 16:9 (--mobile: width 540, 1080px PNG for 9:16).

Workflow (for demos: click through the real product, crop to the control, record where it is):
  capture.py --flow FLOW.json OUT_DIR
  FLOW.json: {"url", "viewport": [w, h], "hide": [css...], "steps": [{click|type|hover|press|select|scroll|wait|goto|css|shot}...]}
  Writes OUT_DIR/<shot>.png per `shot` step and OUT_DIR/flow.json with each shot's PNG size and the
  pixel box + center of every `mark` selector, ready for `receipt: [mark X,Y,W,H]` or a cursor/camera target."""
import argparse, glob, os, shutil, subprocess

from common import HF_VERSION, die, hf_cmd, hf_env

HERE = os.path.dirname(os.path.abspath(__file__))


def chrome_path():
    out = subprocess.run(hf_cmd("browser", "path"), capture_output=True, text=True, env=hf_env()).stdout.strip().splitlines()
    if not out or not os.path.isfile(out[-1]):
        die("HyperFrames has no Chrome yet: run setup.sh")
    return out[-1]


def puppeteer_node_path():
    """puppeteer-core ships with hyperframes; find the node_modules folder that holds it."""
    import json
    for pkg in glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules/hyperframes/package.json")):
        mods = os.path.dirname(os.path.dirname(pkg))
        try:
            ok = json.load(open(pkg, encoding="utf-8")).get("version") == HF_VERSION
        except Exception:
            ok = False
        if ok and os.path.isdir(os.path.join(mods, "puppeteer-core")):
            return mods
    for mods in glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules")):
        if os.path.isdir(os.path.join(mods, "puppeteer-core")):
            return mods
    die("puppeteer-core not found next to hyperframes: run setup.sh")


def capture_flow(flow, out_dir):
    if not shutil.which("node"):
        die("node is required for --flow captures")
    if not os.path.isfile(flow):
        die(f"no flow file at {flow}")
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    env = hf_env({"NODE_PATH": puppeteer_node_path()})
    r = subprocess.run(["node", os.path.join(HERE, "capture_flow.cjs"), os.path.abspath(flow), out_dir, chrome_path()], env=env)
    if r.returncode:
        die("flow capture stopped; open the _failed-step PNG above, fix the selector or add a wait, and rerun")
    print(f"Wrote {out_dir}/flow.json. Inspect every PNG: crop tight to the action, and hide cookie banners or personal data with \"hide\".")


def capture_page(url, out, width, height):
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run([
        chrome_path(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
        f"--window-size={width},{height // 2}", "--virtual-time-budget=8000", f"--screenshot={out}", url,
    ], capture_output=True)
    if not os.path.isfile(out):
        die(f"Chrome could not capture {url}")
    print(f"Captured {url} -> {out} ({width * 2}px wide). Inspect it, then pick a TOP>TOP drift for page: or mark boxes for receipt:.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("args", nargs="+", help="URL OUT_PNG, or OUT_DIR with --flow")
    ap.add_argument("--flow", help="JSON workflow to click through (see module docstring)")
    ap.add_argument("--width", type=int, default=960, help="CSS viewport width (PNG is 2x wide)")
    ap.add_argument("--height", type=int, default=4000, help="PNG height in device pixels")
    ap.add_argument("--mobile", action="store_true", help="Shortcut for --width 540 (1080px PNG for 9:16)")
    a = ap.parse_args()
    if a.flow:
        if len(a.args) != 1:
            die("usage: capture.py --flow FLOW.json OUT_DIR")
        return capture_flow(a.flow, a.args[0])
    if len(a.args) != 2:
        die("usage: capture.py URL OUT_PNG")
    capture_page(a.args[0], a.args[1], 540 if a.mobile else a.width, a.height)


if __name__ == "__main__":
    main()
