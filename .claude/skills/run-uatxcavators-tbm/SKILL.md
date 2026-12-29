---
name: run-uatxcavators-tbm
description: Run, start, drive, test and screenshot the UATXcavators TBM web apps - the 3D build app (build-app/, Shamir V2 job list and job player) and the Rev 0 spindle viewer (viewer/). Use to check a change to build-app js, css or job data in the real app, take desktop or phone screenshots, tick jobs safely, or regenerate jobs.json and viz.json.
---

Two static three.js pages, no build step. Drive them with
`.claude/skills/run-uatxcavators-tbm/driver.mjs`: it serves the repo on a free port, opens headless
Chromium and takes one command per line on stdin. All paths are relative to the repo root.

**Do not open `build-app/` in a browser of your own to test ticks, notes, dates or "free hands".** `SYNC_URL` in
`build-app/js/config.js` is the team's live Google Sheet, and the page writes to it at once, also from localhost.
The driver answers that address with a fake sheet in memory and blocks every other outside address.

## Prerequisites

Node 22 with Playwright and its Chromium. Both are preinstalled in Claude's cloud container; nothing to install.

## Run (agent path)

```bash
node .claude/skills/run-uatxcavators-tbm/driver.mjs <<'EOS'
open app
ss build
view now
ss today
job B22
seek 0.5
ss job-B22
tick B22
sheet
open app job/B22 phone
ss job-B22-phone
errors
EOS
```

About 10 s. Screenshots go to `out/shots/<name>.png` (git-ignored; `SHOTS=<dir>` changes it, `SCALE=2` doubles the
desktop resolution). Look at them. A script stops at the first `ERROR` and exits 1; `errors` also exits 1 if the
page logged any.

| command | what it does |
|---|---|
| `open app\|viewer [hash] [desktop\|phone]` | fresh browser profile. App hashes: `build`, `now`, `all`, `plan`, `parts/CH-101`, `job/B22`. Viewer: `rev0`, `assembly0`, `fea`, `compare` |
| `view build\|now\|all\|plan\|parts` | click a tab of the build app |
| `job <ID>`, `seek <0..1>` | open a job in the 3D player; freeze its animation at that point |
| `tick <ID>` | click the job's box, including the second click the app asks for when the job isn't ready |
| `sheet`, `sheet down`, `sheet up` | print what the app wrote to the fake sheet (it lasts for the whole run, across `open`); make it unreachable or reachable |
| `step <n>` | viewer: go to an assembly step (after `open viewer assembly0`) |
| `click <sel>`, `fill <sel> => <v>`, `select <sel> => <v>`, `wait <ms or sel>`, `text <sel>`, `eval <js>` | Playwright selectors. `window.__app` has `viewer`, `playJob`, `setView`, `state()` |
| `ss [name]`, `errors`, `help`, `quit` | |

The viewer:

```bash
node .claude/skills/run-uatxcavators-tbm/driver.mjs <<'EOS'
open viewer rev0
ss viewer-rev0
open viewer assembly0
step 40
ss viewer-step40
errors
EOS
```

To poke at it one command at a time:

```bash
tmux new-session -d -s tbm -x 200 -y 50 'node .claude/skills/run-uatxcavators-tbm/driver.mjs'
timeout 30 bash -c 'until tmux capture-pane -t tbm -p | grep -q ready; do sleep 0.2; done'
tmux send-keys -t tbm 'open app parts/CH-101' Enter
timeout 30 bash -c 'until tmux capture-pane -t tbm -p | grep -q "app open in"; do sleep 0.2; done'
tmux send-keys -t tbm 'text #right h2' Enter; sleep 1; tmux capture-pane -t tbm -p
tmux send-keys -t tbm 'quit' Enter
```

## Change the job data

Edit `build-app/tools/jobs.py` (jobs) or `build-app/tools/build_viz.py` (3D animations), regenerate, then drive the job:

```bash
python3 -m venv /tmp/tbm-venv && /tmp/tbm-venv/bin/pip install -q numpy scipy
python3 build-app/tools/jobs.py > build-app/data/jobs.json
/tmp/tbm-venv/bin/python build-app/tools/build_viz.py
git diff --stat
```

`build_viz.py` must print `missing [] extra []`. On an unchanged checkout both files come out identical, so any
diff is your change.

## Checks

There is no test suite. The Rev 0 hand calculations need no packages:

```bash
python3 src/calc_rev0.py | tail -1
```

Expected: `174 checks, 1 below requirement` (CH-7, a known open item).

## Gotchas

- **Progress in the driver is not the real progress.** The fake sheet starts from `data/seed-ticks.json` (5 jobs done, Dec 18).
  The real ticks are only in the Google Sheet.
- **Opening a job from Today before its thumbnails finish gives a wrong 3D view** (zoomed out, animation at the end).
  This is an app bug: `runThumbs()` in `app.js` takes one more snapshot after the view has changed. `ss` on Today waits for the
  thumbnails, so put one before `job`, or run `job` again.
- **"Tap again to mark it done anyway" forgets the first tap** if the 20 s sync redraws the box in between. `tick` retries.
- **WebGL is software-rendered, about 5 frames/s**, and every Playwright click waits on frames. The driver draws the build app's
  3D once a second and again for each `ss`, so don't measure frame rate through it.
- **The address bar keeps the old job after `view parts`**: the app doesn't change the hash there. Check `text #nav .on` instead.
- **The viewer loads three.js from cdn.jsdelivr.net**, which the cloud container blocks. The driver serves the same version (0.160.0)
  from `build-app/vendor/three/`.
- **After changing css or js, raise the `?v=` numbers** in `build-app/index.html` and in the imports in `js/app.js`. The driver never
  caches, so it will not show you that you forgot.

## Run (human path)

`python3 -m http.server 8000`, then http://localhost:8000/build-app/ or http://localhost:8000/viewer/. Ticks made there are real.
