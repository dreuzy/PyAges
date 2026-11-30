# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Import reviewed scientific figures into the online documentation.

The figures shown in the example pages are not redrawn from rounded values.
This command copies the checksum-qualified PNG exports produced by the article
and reviewer post-processing campaigns.  The expected digests are deliberately
part of the source: replacing a reviewed figure therefore requires an explicit
code review instead of silently accepting whichever file happens to be present.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIGURE_DIRECTORY = ROOT / "docs" / "figures"


@dataclass(frozen=True)
class FigureSource:
    """Describe one reviewed input and its stable documentation filename."""

    source_group: str
    source_relative_path: Path
    output_name: str
    sha256: str


FIGURES = (
    FigureSource(
        source_group="shifted_geometry",
        source_relative_path=Path("figure2_revised.png"),
        output_name="example_shifted_exponential_identifiability.png",
        sha256="b8650b1d183387d0795272065088e4280a512b2798110ebc8304c0040cdada37",
    ),
    FigureSource(
        source_group="article_package",
        source_relative_path=Path("figures/figure3_holten_h4.png"),
        output_name="example_holten_four_bin_validation.png",
        sha256="f701356ee52d0de6160d56a24183df2b7ebaa655766e62884b176d37a3b866dd",
    ),
    FigureSource(
        source_group="article_package",
        source_relative_path=Path("figures/figure4_ploemeur_shifted_exponential.png"),
        output_name="example_ploemeur_record_comparison.png",
        sha256="2505d3c140d93768196821da1c3a59f883063e69685c54b326314e313dfe7328",
    ),
)


def _digest(path: Path) -> str:
    """Return the lower-case SHA-256 digest of *path*."""
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def _verified(path: Path, expected: str, *, role: str) -> None:
    """Reject a missing or silently replaced source or destination."""
    if not path.is_file():
        raise FileNotFoundError(f"Missing {role}: {path}")
    observed = _digest(path)
    if observed != expected:
        raise RuntimeError(
            f"Unexpected SHA-256 for {role} {path}: {observed}; expected {expected}"
        )


def synchronize(
    *, article_package: Path, shifted_geometry: Path, check: bool = False
) -> None:
    """Copy or verify all reviewed example figures."""
    roots = {
        "article_package": article_package.resolve(),
        "shifted_geometry": shifted_geometry.resolve(),
    }
    FIGURE_DIRECTORY.mkdir(parents=True, exist_ok=True)

    for figure in FIGURES:
        source = roots[figure.source_group] / figure.source_relative_path
        destination = FIGURE_DIRECTORY / figure.output_name
        _verified(source, figure.sha256, role="reviewed source")
        if not check:
            shutil.copyfile(source, destination)
        _verified(destination, figure.sha256, role="documentation figure")
        print(f"verified {destination.relative_to(ROOT)}  {figure.sha256}")


def main() -> int:
    """Parse command-line paths and synchronize the qualified exports."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--article-package",
        required=True,
        type=Path,
        help="Root containing the qualified article-package figures/ directory.",
    )
    parser.add_argument(
        "--shifted-geometry",
        required=True,
        type=Path,
        help="Root containing the reviewed figure2_revised.png export.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify committed outputs without copying them.",
    )
    args = parser.parse_args()
    synchronize(
        article_package=args.article_package,
        shifted_geometry=args.shifted_geometry,
        check=args.check,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
