# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validate the repository's CeCILL declarations and source notices."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPDX_NOTICE = "SPDX-License-Identifier: CECILL-2.1"
COPYRIGHT_NOTICE = "Copyright (c)"
SOURCE_SUFFIXES = {".cs", ".ipynb", ".ps1", ".py"}
LICENSE_SHA256 = {
    "LICENSE": "b450b3b1ad1552ee0c1f6f9564b26aad105509e268e774ba9a0711a6f72f9236",
    "LICENSE.en": "b3ba449a732eb7d2d1d52ffe7a644da65a7164eb59876bb219a0a53f7188aacd",
}
NOTICE_ROW = re.compile(
    r"^(?P<prefix>\|\s*`(?P<name>[^`]+)`\s*\|\s*`)"
    r"(?P<version>[^`]+)(?P<suffix>`\s*\|.*)$",
    re.MULTILINE,
)
NOTICE_AUDIT_DATE = re.compile(r"files on \d{1,2} [A-Za-z]+ \d{4}\.")
CONSTRAINT_QUALIFICATION_DATE = re.compile(
    r"(?m)^(# Qualification refreshed: )\d{4}-\d{2}-\d{2}(\.)$"
)
ENGLISH_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def _normalized_digest(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    normalized = "\n".join(line.rstrip() for line in lines).strip()
    return hashlib.sha256(normalized.encode()).hexdigest()


def _inside_virtual_environment(path: Path) -> bool:
    """Return whether *path* is below a Python virtual environment."""
    for parent in path.parents:
        if parent == ROOT:
            return False
        if (parent / "pyvenv.cfg").is_file():
            return True
    return False


def _repository_files() -> list[Path]:
    output = subprocess.check_output(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
        ],
        cwd=ROOT,
    )
    paths = (ROOT / item.decode() for item in output.split(b"\0") if item)
    return sorted(
        path
        for path in paths
        if path.is_file() and not _inside_virtual_environment(path)
    )


def _repository_sources() -> list[Path]:
    return [
        path for path in _repository_files() if path.suffix.lower() in SOURCE_SUFFIXES
    ]


def _check_license_texts(errors: list[str]) -> None:
    for filename, expected_digest in LICENSE_SHA256.items():
        path = ROOT / filename
        if not path.is_file():
            errors.append(f"missing {filename}")
        elif _normalized_digest(path) != expected_digest:
            errors.append(f"{filename} differs from the audited CeCILL 2.1 text")


def _check_metadata(errors: list[str]) -> None:
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = metadata["project"]
    if project.get("license") != "CECILL-2.1":
        errors.append('pyproject.toml must declare license = "CECILL-2.1"')

    required_files = {
        "LICENSE",
        "LICENSE.en",
        "COPYRIGHT",
        "NOTICE-DATA.md",
        "THIRD_PARTY_NOTICES.md",
    }
    declared_files = set(project.get("license-files", []))
    missing = sorted(required_files - declared_files)
    if missing:
        errors.append(f"pyproject.toml license-files is missing: {', '.join(missing)}")

    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    if "license: CECILL-2.1" not in citation:
        errors.append("CITATION.cff must declare CECILL-2.1")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if "CeCILL 2.1" not in readme:
        errors.append("README.md must identify CeCILL 2.1")


def _check_source_headers(errors: list[str]) -> None:
    for path in _repository_sources():
        if path.suffix.lower() == ".ipynb":
            metadata = json.loads(path.read_text(encoding="utf-8"))["metadata"]
            if COPYRIGHT_NOTICE not in metadata.get("copyright", ""):
                errors.append(f"missing notebook copyright: {path.relative_to(ROOT)}")
            if metadata.get("license") != "CECILL-2.1":
                errors.append(
                    f"missing notebook CeCILL metadata: {path.relative_to(ROOT)}"
                )
            continue
        header = "\n".join(path.read_text(encoding="utf-8-sig").splitlines()[:12])
        if COPYRIGHT_NOTICE not in header:
            errors.append(f"missing copyright header: {path.relative_to(ROOT)}")
        if SPDX_NOTICE not in header:
            errors.append(f"missing CeCILL SPDX header: {path.relative_to(ROOT)}")


def _normalized_dependency_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _pinned_versions(path: Path) -> dict[str, tuple[str, str]]:
    versions: dict[str, tuple[str, str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "==" not in line or line.lstrip().startswith("#"):
            continue
        name, version = line.split("==", maxsplit=1)
        versions[_normalized_dependency_name(name)] = (name, version)
    return versions


def _declared_dependency_versions(
    errors: list[str],
) -> dict[str, tuple[str, str]]:
    versions: dict[str, tuple[str, str]] = {}
    for filename in ("constraints.txt", "bootstrap-constraints.txt"):
        versions.update(_pinned_versions(ROOT / "install" / filename))

    for project_file in (
        path for path in _repository_files() if path.suffix.lower() == ".csproj"
    ):
        try:
            root = ET.parse(project_file).getroot()
        except ET.ParseError as exc:
            errors.append(
                f"invalid .NET project file {project_file.relative_to(ROOT)}: {exc}"
            )
            continue

        for reference in root.iter():
            if reference.tag.rsplit("}", maxsplit=1)[-1] != "PackageReference":
                continue
            name = reference.get("Include") or reference.get("Update")
            version = reference.get("Version") or reference.get("VersionOverride")
            if version is None:
                version_element = next(
                    (
                        child
                        for child in reference
                        if child.tag.rsplit("}", maxsplit=1)[-1] == "Version"
                    ),
                    None,
                )
                version = version_element.text if version_element is not None else None
            if name and version:
                versions[_normalized_dependency_name(name)] = (name, version)
    return versions


def _synchronize_dependency_notice_text(
    notices: str,
    expected_versions: dict[str, tuple[str, str]],
    *,
    audit_date: date,
) -> tuple[str, tuple[str, ...]]:
    """Refresh versions for existing audited rows without inventing licences."""
    matches = list(NOTICE_ROW.finditer(notices))
    notice_names = [
        _normalized_dependency_name(match.group("name")) for match in matches
    ]
    duplicates = sorted({name for name in notice_names if notice_names.count(name) > 1})
    if duplicates:
        joined = ", ".join(duplicates)
        raise ValueError(f"duplicate dependency notice rows: {joined}")

    missing = sorted(expected_versions.keys() - set(notice_names))
    if missing:
        joined = ", ".join(expected_versions[name][0] for name in missing)
        raise ValueError(
            "dependency notice rows require manual licence review before they can "
            f"be added: {joined}"
        )

    changed: list[str] = []

    def replace_version(match: re.Match[str]) -> str:
        normalized = _normalized_dependency_name(match.group("name"))
        expected = expected_versions.get(normalized)
        if expected is None or match.group("version") == expected[1]:
            return match.group(0)
        changed.append(normalized)
        return f"{match.group('prefix')}{expected[1]}{match.group('suffix')}"

    updated = NOTICE_ROW.sub(replace_version, notices)
    if not changed:
        return notices, ()

    month = ENGLISH_MONTHS[audit_date.month - 1]
    formatted_date = f"{audit_date.day} {month} {audit_date.year}"
    updated, replacements = NOTICE_AUDIT_DATE.subn(
        f"files on {formatted_date}.", updated
    )
    if replacements != 1:
        raise ValueError(
            "THIRD_PARTY_NOTICES.md must contain exactly one dependency audit date"
        )
    return updated, tuple(changed)


def _refresh_constraint_date(path: Path, *, audit_date: date) -> None:
    text = path.read_text(encoding="utf-8")
    updated, replacements = CONSTRAINT_QUALIFICATION_DATE.subn(
        rf"\g<1>{audit_date.isoformat()}\g<2>", text
    )
    if replacements != 1:
        raise ValueError(f"{path.relative_to(ROOT)} has no unique qualification date")
    path.write_text(updated, encoding="utf-8", newline="\n")


def _refresh_dependency_inventory(*, audit_date: date) -> tuple[str, ...]:
    errors: list[str] = []
    expected_versions = _declared_dependency_versions(errors)
    if errors:
        raise ValueError("; ".join(errors))

    notice_path = ROOT / "THIRD_PARTY_NOTICES.md"
    notices = notice_path.read_text(encoding="utf-8")
    updated, changed = _synchronize_dependency_notice_text(
        notices, expected_versions, audit_date=audit_date
    )
    if not changed:
        return ()

    notice_path.write_text(updated, encoding="utf-8", newline="\n")
    for filename in ("constraints.txt", "bootstrap-constraints.txt"):
        path = ROOT / "install" / filename
        constrained_names = set(_pinned_versions(path))
        if constrained_names.intersection(changed):
            _refresh_constraint_date(path, audit_date=audit_date)
    return changed


def _check_dependency_inventory(errors: list[str]) -> None:
    notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
    for name, version in _declared_dependency_versions(errors).values():
        if f"| `{name}` | `{version}` |" not in notices:
            errors.append(f"dependency notice is stale or missing: {name}=={version}")


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh-dependency-versions",
        action="store_true",
        help=(
            "update versions for existing audited notice rows after upstream "
            "licence metadata has been reviewed"
        ),
    )
    parser.add_argument(
        "--audit-date",
        type=date.fromisoformat,
        metavar="YYYY-MM-DD",
        help="review date to record (defaults to today)",
    )
    args = parser.parse_args(argv)
    if args.audit_date is not None and not args.refresh_dependency_versions:
        parser.error("--audit-date requires --refresh-dependency-versions")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    args = _parse_args(argv)
    if args.refresh_dependency_versions:
        try:
            changed = _refresh_dependency_inventory(
                audit_date=args.audit_date or date.today()
            )
        except ValueError as exc:
            print(f"Cannot refresh dependency notices: {exc}", file=sys.stderr)
            return 1
        if changed:
            print("Refreshed audited dependency versions: " + ", ".join(changed))
        else:
            print("Dependency notice versions are already current.")

    errors: list[str] = []
    _check_license_texts(errors)
    _check_metadata(errors)
    _check_source_headers(errors)
    _check_dependency_inventory(errors)
    if errors:
        print("Licensing checks failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        if any(error.startswith("dependency notice is stale") for error in errors):
            print(
                "Review the upstream licence metadata, then run: "
                "python -m scripts.maintenance.check_licensing "
                "--refresh-dependency-versions",
                file=sys.stderr,
            )
        return 1
    print("Licensing checks passed (CeCILL 2.1 metadata, texts, and source notices).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
