# -*- coding: utf-8 -*-
"""
Reproduce every quantitative result of the study in one command.

    python reproduce.py            # run the analysis and check results
    python reproduce.py --witness  # also compare the 1644 text with the Dartmouth and Wikisource witnesses (needs internet)
    python reproduce.py --update   # (maintainer) re-record the reference checksums

Python 3.8+ and the standard library only. If openpyxl is installed, output/results.xlsx is also written.
After the run, every table in output/tables/ is compared with expected/tables.sha256.
PASS means you obtained exactly the numbers reported in the dissertation.
"""
import hashlib, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STEPS = ['milton_pipeline', 'control_and_ci', 'topic_control', 'usage_context', 'collocates_compare']
REF = os.path.join(ROOT, 'expected', 'tables.sha256')
SKIP = {'W_1_summary.csv', 'W_2_differences.csv'}  # depend on an online witness; produced only with --witness


def digest(path):
    data = open(path, 'rb').read().replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def main():
    args = set(sys.argv[1:])
    steps = STEPS + (['verify_witnesses'] if '--witness' in args else [])
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONHASHSEED='0')
    for s in steps:
        print(f'[run] scripts/{s}.py', flush=True)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', s + '.py')], cwd=ROOT, env=env)
        if r.returncode:
            sys.exit(f'FAILED at {s}.py (exit {r.returncode})')
    tdir = os.path.join(ROOT, 'output', 'tables')
    got = {f: digest(os.path.join(tdir, f)) for f in sorted(os.listdir(tdir)) if f.endswith('.csv') and f not in SKIP}
    if '--update' in args:
        os.makedirs(os.path.dirname(REF), exist_ok=True)
        with open(REF, 'w', encoding='utf-8', newline='\n') as fh:
            for f, h in got.items():
                fh.write(f'{h}  {f}\n')
        print(f'reference updated: {len(got)} tables'); return
    exp = {}
    for line in open(REF, encoding='utf-8'):
        if line.strip():
            h, f = line.split(None, 1); exp[f.strip()] = h
    bad = [f for f in exp if got.get(f) != exp[f]]
    extra = [f for f in got if f not in exp]
    print(f'\nchecked {len(exp)} tables: {len(exp) - len(bad)} identical, {len(bad)} different')
    for f in bad:
        print('  DIFFERENT:', f)
    for f in extra:
        print('  not in reference:', f)
    print('PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
