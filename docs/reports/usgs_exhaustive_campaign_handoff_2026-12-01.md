:orphan:

# USGS exhaustive campaign: second-computer handoff

Date: 1 December 2026

## Decision

The campaign currently running on the first computer remains untouched. A
second computer should start an independent campaign from the immutable
prepared inputs. This is simpler and scientifically cleaner than copying a
changing result tree or attempting to let two supervisors share one campaign
directory.

Git contains the PyAges source and this runbook. It does not contain local
`.artifacts/`, virtual environments, raw chains, or the external USGS campaign
workspace. Those files must be transferred separately when they are needed.

## Required files on the second computer

1. Clone the GitHub repository and switch to
   `work/unreleased-post-1.0.2`.
2. Transfer and unpack
   `pyages-usgs-exhaustive-fresh-start-20261201.zip` from the first computer's
   `C:\pyages-runs\handoff` directory.
3. Preserve these paths because the isolated campaign scripts currently use
   them explicitly:

   - PyAges checkout: `C:\codes\pyages`;
   - external workspace:
     `C:\pyages-runs\reviewer-rc2-m4-usgs-feasibility-20261130T021353+0100`;
   - fresh campaign:
     `campaigns\exhaustive_20261130T234415+0100_v2` below that workspace.

The fresh-start bundle contains the external scripts, the 1,138 prepared case
definitions, 164 deduplicated tracer histories, campaign registries, and the
external adapter test. It deliberately excludes results, failures, partial
directories, logs, environments, and caches.

## Clean installation

From a PowerShell prompt on the second computer:

```powershell
git clone https://github.com/dreuzy/PyAges.git C:\codes\pyages
git -C C:\codes\pyages switch work/unreleased-post-1.0.2
git -C C:\codes\pyages pull --ff-only

conda env create -f C:\codes\pyages\install\environment.yml
conda activate pyages-article-reproduction
$env:PYTHONNOUSERSITE = "1"
python -m pip install --no-deps -e C:\codes\pyages
```

Verify that `python -c "import pyages; print(pyages.__version__)"` prints
`1.0.2`. The campaign worker refuses to run another source version.

After transferring the ZIP, verify its SHA-256 against the adjacent `.sha256`
file, then unpack it directly below `C:\pyages-runs`.

## Preflight

Run the retained adapter test:

```powershell
python -m pytest `
  C:\pyages-runs\reviewer-rc2-m4-usgs-feasibility-20261130T021353+0100\tests\test_tracerlpm_extension_adapter.py `
  -q
```

Confirm that the campaign has no `results` directory before launching it. A
fresh run must not receive results copied from the first computer.

## Launch

Use the activated environment's Python executable:

```powershell
$run = "C:\pyages-runs\reviewer-rc2-m4-usgs-feasibility-20261130T021353+0100"
$campaign = "$run\campaigns\exhaustive_20261130T234415+0100_v2"

python "$run\scripts\run_exhaustive_campaign.py" `
  --campaign $campaign `
  --repo C:\codes\pyages `
  --workers 12
```

Choose at most the number of sustained CPU cores available and never more
than 12 with the current launcher. Keep the computer connected to power and
disable automatic sleep for the duration of the campaign. Progress is written
atomically to `PROGRESSION.md`, `progress.csv`, and `progress.json` inside the
campaign directory.

Restarting the same command after an interruption resumes terminal stages and
does not overwrite them. An interrupted individual case restarts that stage.
Do not run two supervisors against the same campaign directory.

## Prompt to give the other computer

> Pull branch `work/unreleased-post-1.0.2` of PyAges and read
> `docs/reports/usgs_exhaustive_campaign_handoff_2026-12-01.md` completely.
> Verify and unpack the fresh-start bundle from the first computer. Inspect the
> local CPU and choose no more than 12 workers. Perform the documented clean
> installation and adapter preflight. Confirm that the transferred campaign
> contains inputs but no results, then launch the complete campaign from the
> beginning. Do not modify the scientific scripts, do not use results from the
> first computer, and report the exact Git commit, environment versions,
> bundle hash, launch command, process identifiers, and path to
> `PROGRESSION.md`.

## If resuming the first computer's campaign is preferred later

Stop its supervisor and workers first, then make a new frozen snapshot that
includes `results/`, `failures/`, and completed logs. Do not use the
fresh-start bundle for that purpose. The current supervisor treats complete
result and failure records as terminal and cleans stale `.partial` directories
when a missing stage is retried.
