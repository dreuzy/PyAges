# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Keep the extended-family inspection example runnable and discoverable."""

from examples.synthetic.extended_lpm_families import MODEL_NAMES, main


def test_extended_lpm_families_example_runs(capsys) -> None:
    main()

    output = capsys.readouterr().out
    assert output.count("parameters=") == len(MODEL_NAMES)
    assert output.count("median=") == len(MODEL_NAMES)
    for name in MODEL_NAMES:
        assert name in output
