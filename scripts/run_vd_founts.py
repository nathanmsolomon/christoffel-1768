"""Build every Van Dijck fount config in turn (unattended). Log: work/run_vd_founts.log,
summary: work/RUN_VD_FOUNTS.md. Restartable: a fount whose work/<name>_result.json is newer
than its config is skipped."""
import subprocess, sys, os, json, time
NAMES = ["joly2_italic", "parel3_roman", "parel3_italic", "robyn2_roman", "robyn_italic"]  # blackletter (Duits) founts removed Nov 25 2026 at the user's request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
log = open("work/run_vd_founts.log", "a", encoding="utf-8")
def say(s):
    log.write(time.strftime("%Y-%m-%d %H:%M ") + s + "\n"); log.flush()
say("start pid %d" % os.getpid())
for n in NAMES:
    cfg, res = f"configs/{n}.json", f"work/{n}_result.json"
    if os.path.exists(res) and os.path.getmtime(res) > os.path.getmtime(cfg):
        say(f"{n}: done before, skipped"); continue
    say(f"{n}: start")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "scripts/run_size.py", cfg],
                       capture_output=True, text=True, encoding="utf-8")
    open(f"work/{n}_run.log", "w", encoding="utf-8").write(r.stdout + "\n--- stderr ---\n" + r.stderr)
    say(f"{n}: exit {r.returncode}")
out = ["# Van Dijck fount harvest (1768 Enschede, 'Chr. van Dyk sculpsit')", ""]
for n in NAMES:
    res = f"work/{n}_result.json"
    if os.path.exists(res):
        R = json.load(open(res, encoding="utf-8"))
        out += [f"## {n}", *[f"- {x}" for x in R.get("fidelity", [])], f"- spacing: {R.get('spacing')}",
                f"- glyph checks: {R.get('glyph_checks')}", f"- fonts: {', '.join(R.get('fonts', []))}", ""]
    else:
        out += [f"## {n}", "- FAILED: see work/" + n + "_run.log", ""]
open("work/RUN_VD_FOUNTS.md", "w", encoding="utf-8").write("\n".join(out))
say("ALL DONE")
