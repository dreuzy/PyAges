# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file implements commands that list the scientific resources PyAges can load.

"""Display valid LPM and tracer identifiers through the ``pyages list`` command.

Model names are read from the live LPM registry rather than a duplicated static
list. Tracer names are discovered from the installed data resources and pass
through their normal validation boundary.

The output therefore reflects the capabilities of the current installation and
can be copied directly into workflow configuration files.
"""

import click


@click.group(name="list")
def list_group():
    """List scientific resources visible to the current PyAges installation.

    Subcommands use the live registries and packaged data rather than a static
    name list, so their output reflects installed external extensions too.
    """
    pass


@list_group.command(name="lpms")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed information")
def list_lpms(verbose: bool):
    """List conflict-free built-in and installed external LPM names.

    Normal output reads external entry-point metadata without importing plugin
    targets. Verbose output shows provider distribution and target for external
    models, plus the first class-docstring line for built-ins. Invalid names and
    duplicate advertisements are reported separately as unavailable.

    \b
    Example:
        pyages list lpms
        pyages list lpms --verbose
    """
    from pyages.lpm.core.registry import get_lpm_definition, list_lpm_catalog
    from pyages.lpm.factory import list_available_lpms

    catalog = list_lpm_catalog()
    by_name = {item.name: item for item in catalog}
    lpms = list_available_lpms()
    click.echo(f"Available LPM models ({len(lpms)}):")
    click.echo()

    for name in lpms:
        if verbose:
            item = by_name.get(name)
            if item is not None and not item.built_in:
                provider = ", ".join(item.providers)
                click.echo(f"  {name:24s} {provider} ({item.targets[0]})")
            else:
                # Built-ins are already imported by discovery. The fallback is
                # retained for callers that provide a custom in-process registry.
                cls = get_lpm_definition(name).definition.model_class
                doc = cls.__doc__ or "No description"
                first_line = doc.strip().split("\n")[0]
                click.echo(f"  {name:24s} {first_line}")
        else:
            click.echo(f"  - {name}")

    problems = [item for item in catalog if item.status != "available"]
    if problems:
        click.echo()
        click.echo(click.style("Unavailable LPM advertisements:", fg="yellow"))
        for item in problems:
            providers = ", ".join(item.providers)
            click.echo(f"  - {item.name}: {item.status} ({providers})")


@list_group.command(name="tracers")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed information")
def list_tracers(verbose: bool):
    """List conflict-free built-in and installed external tracer names.

    \b
    Example:
        pyages list tracers
        pyages list tracers --verbose
    """
    from pyages.config.paths import DIRECTORY_TRACER_DATA
    from pyages.tracer import tracer_from_data
    from pyages.tracer.factory import list_available_tracers
    from pyages.tracer.registry import list_tracer_catalog

    catalog = list_tracer_catalog()
    by_name = {item.name: item for item in catalog}
    tracer_names = list_available_tracers()
    click.echo(f"Available tracers ({len(tracer_names)}):")
    if verbose:
        click.echo(f"Location: {DIRECTORY_TRACER_DATA}")
    click.echo()

    for name in tracer_names:
        if verbose:
            item = by_name[name]
            if item.built_in:
                tracer = tracer_from_data.Tracer(DIRECTORY_TRACER_DATA, name)
                click.echo(
                    f"  {name:16s} pyages (built-in), unit: {tracer.unit:6s}  "
                    f"range: {tracer.datemin:g}-{tracer.datemax:g}"
                )
            else:
                provider = ", ".join(item.providers)
                click.echo(f"  {name:16s} {provider} ({item.targets[0]})")
        else:
            click.echo(f"  - {name}")

    problems = [item for item in catalog if item.status != "available"]
    if problems:
        click.echo()
        click.echo(click.style("Unavailable tracer advertisements:", fg="yellow"))
        for item in problems:
            providers = ", ".join(item.providers)
            click.echo(f"  - {item.name}: {item.status} ({providers})")
