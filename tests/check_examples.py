"""Check rendered examples offline, or compare them with two local engines."""

import argparse
from itertools import combinations
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from examples import (boundaries, chromatic, coefficients, deformations, dyck, nonsymmetric, posets,
                      proofcases, rows, schur, ssyt, statistics, tableaux)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "tests" / "examples"
SUITES = {
    "dyck": dyck, "schur": schur, "tableaux": tableaux,
    "deformations": deformations, "posets": posets, "rows": rows,
    "statistics": statistics, "coefficients": coefficients,
    "nonsymmetric": nonsymmetric, "ssyt": ssyt, "chromatic": chromatic,
    "boundaries": boundaries, "proofcases": proofcases,
}


def unique(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"duplicate JSON key {key!r}")
        record[key] = value
    return record


def parse(text):
    return json.loads(text, object_pairs_hook=unique)


def indexed(records):
    if not isinstance(records, list) or not records:
        raise ValueError("expected a nonempty array of cases")
    result = {}
    for case in records:
        if not isinstance(case, dict) or set(case) != {"id", "input", "values"}:
            raise ValueError(f"malformed case {case!r}")
        key = case["id"]
        if not isinstance(key, str) or not key or key in result:
            raise ValueError(f"duplicate or invalid case ID {key!r}")
        if not isinstance(case["values"], dict) or not case["values"]:
            raise ValueError(f"no values for {key}")
        result[key] = case
    return result


def difference(left, right, path):
    """Report one precise difference. In particular False and 0 are distinct."""
    if type(left) is type(right):
        if isinstance(left, dict):
            for key in sorted(left.keys() | right.keys()):
                if key not in left or key not in right:
                    side = "left" if key not in left else "right"
                    return f"{path}.{key} missing on the {side}"
                error = difference(left[key], right[key], f"{path}.{key}")
                if error:
                    return error
            return None
        if isinstance(left, list) and len(left) == len(right):
            for i, (a, b) in enumerate(zip(left, right)):
                error = difference(a, b, f"{path}[{i}]")
                if error:
                    return error
            return None
        if left == right:
            return None
    return f"{path} differs ({left!r} vs {right!r})"


def location(fixture, anchor):
    return anchor if "#" in anchor else f"{fixture['page']}#{anchor}"


def compare(sources, fixture):
    indexed_sources = {name: indexed(rows) for name, rows in sources.items()}
    errors = []
    for (a, left), (b, right) in combinations(indexed_sources.items(), 2):
        for key in sorted(left.keys() | right.keys()):
            case = left.get(key) or right[key]
            if key not in left or key not in right:
                problem = f"missing case in {a if key not in left else b}"
            else:
                problem = difference(left[key], right[key], key)
            if problem:
                anchor = fixture["anchors"].get(key, fixture["anchors"]["default"])
                link = location(fixture, anchor)
                errors.append(f"{link} {key} input {case['input']} ({a} vs {b}) {problem}")
                break
    if errors:
        raise ValueError("\n".join(errors))


def run(command, cwd, **options):
    return subprocess.run(command, cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE, **options).stdout.strip()


def revision(directory):
    return run(["git", "rev-parse", "HEAD"], directory)


def regenerate(name, args):
    root = args.scratch.resolve()
    if root == ROOT or ROOT in root.parents:
        raise ValueError("choose a scratch directory outside the site")
    work = Path(tempfile.mkdtemp(prefix=f"symcat-{name}-", dir=root))
    print(f"Regenerating in {work}", flush=True)
    workspace = args.rust.resolve(strict=True)
    packages = args.packages.resolve(strict=True)
    manifest = [
        '[package]', f'name = "symcat-example-{name}"', 'version = "0.1.0"',
        'edition = "2021"', '[workspace]', '[dependencies]', 'serde_json = "1"'
    ]
    for package, version in getattr(SUITES[name], "DEPENDENCIES", {}).items():
        manifest.append(f'{package} = {json.dumps(version)}')
    for package, crate in SUITES[name].CRATES.items():
        path = (workspace / crate).resolve(strict=True)
        manifest.append(f'{package} = {{ path = {json.dumps(str(path))} }}')
    (work / "Cargo.toml").write_text("\n".join(manifest) + "\n")
    (work / "src").mkdir()
    (work / "src/main.rs").write_text((EXAMPLES / f"{name}.rs").read_text())
    rust = run([args.cargo, "run", "--offline", "-j", "3"], work, timeout=1200)
    (work / "rust.json").write_text(rust + "\n")
    rust_cases = parse(rust)
    indexed(rust_cases)

    env = dict(os.environ, SYMCAT_PACKAGES=str(packages))
    log = run([args.kernel, "-noinit", "-noprompt", "-script", str(EXAMPLES / f"{name}.wls")],
              work, env=env, timeout=300)
    if log:
        print(log, file=sys.stderr)
    wolfram = parse((work / "wolfram.json").read_text())
    if hasattr(SUITES[name], "check_extra"):
        SUITES[name].check_extra(work)
    versions = {
        "site": revision(ROOT), "rust": revision(workspace), "packages": revision(packages),
        "cargo": run([args.cargo, "--version"], work),
        "rustc": run([args.rustc, "--version"], work), "kernel": wolfram["version"],
    }
    (work / "versions.json").write_text(json.dumps(versions, indent=2) + "\n")
    print(json.dumps(versions))
    return {"Rust": rust_cases, "Mathematica": wolfram["cases"]}


def check(name, args):
    fixture = parse((EXAMPLES / f"{name}.json").read_text())
    if fixture["format"] != 1 or fixture["family"] != name:
        raise ValueError(f"unsupported fixture for {name}")
    pages = {file: (args.www / file).read_text()
             for file in [fixture["page"], *fixture.get("related", [])]}
    for anchor in set(fixture["anchors"].values()):
        file, fragment = location(fixture, anchor).split("#", 1)
        if file not in pages or pages[file].count(f'id="{fragment}"') != 1:
            raise ValueError(f"{file} missing or repeated #{fragment}")
    assets = [(args.www / file).read_text() for file in getattr(SUITES[name], "ASSETS", [])]
    printed = SUITES[name].extract(*pages.values(), *assets)
    sources = {"reviewed": fixture["cases"], "printed": printed}
    if args.regenerate:
        sources.update(regenerate(name, args))
    compare(sources, fixture)
    count = len(fixture["cases"])
    report = "1 case agrees" if count == 1 else f"{count} cases agree"
    print(f"{fixture['page']} — {report} across {', '.join(sources)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--www", type=Path, required=True, help="directory with the built HTML")
    parser.add_argument("--suite", choices=SUITES)
    parser.add_argument("--regenerate", action="store_true")
    parser.add_argument("--rust", type=Path, help="local Rust workspace")
    parser.add_argument("--packages", type=Path, help="local Mathematica packages checkout")
    parser.add_argument("--scratch", type=Path, help="existing external directory for new results")
    parser.add_argument("--kernel", default="math")
    parser.add_argument("--cargo", default="cargo")
    parser.add_argument("--rustc", default="rustc")
    args = parser.parse_args()
    if args.regenerate and not (args.rust and args.packages and args.scratch):
        parser.error("--regenerate requires --rust, --packages and --scratch")
    for name in [args.suite] if args.suite else SUITES:
        try:
            check(name, args)
        except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
            sys.exit(f"[ERROR] {name} example check failed: {error}")


if __name__ == "__main__":
    main()
