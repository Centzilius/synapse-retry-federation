from datetime import datetime, timedelta

import click
import requests
from click_keyring import keyring_option

from . import get_errored_federation_servers, reconnect_federation_server


def homeserver_validation(ctx, param, value):
    final_value = value
    if final_value[:-1] == "/":
        final_value = final_value[:-1]  # Cut off slash
    if not final_value.startswith("http") and not "//" in final_value:
        final_value = f"https://{final_value}"
    try:
        server_version = requests.get(f"{final_value}/_synapse/admin/v1/server_version")
    except requests.exceptions.ConnectionError:
        raise click.BadParameter(f"Could not connect to {final_value}")
    if server_version.status_code != 200:
        raise click.BadParameter(
            f"Synapse Admin API does not appear to be reachable. Return Code for {final_value}/_synapse/admin/v1/server_version is {server_version.status_code}"
        )
    if "errcode" in server_version.json().keys():
        raise click.BadParameter("Synapse Admin API does not appear to be reachable.")
    return final_value


@click.command()
@click.option(
    "--homeserver",
    prompt="Home Server",
    help="Home Server URL",
    callback=homeserver_validation,
)
@keyring_option(
    "--token",
    prefix="synapseretryfederation",
    user_option="homeserver",
    prompt="Access Token",
    help="Matrix Synapse Access Token of an admin user",
)
@click.option(
    "--days",
    type=click.INT,
    default=2,
    help="How many days may the federation server already be offline to be considered",
)
def main(homeserver: str, token: str, days: int):
    click.echo(
        f"Retrieving offline federation servers since {datetime.now() - timedelta(days=days)}"
    )
    offline_servers = get_errored_federation_servers(
        homeserver, token, timedelta(days=days)
    )
    click.echo(
        f"Found {len(offline_servers)} offline federation servers. Triggering reconnection..."
    )
    for server in offline_servers:
        click.echo(f"{server['destination']}")
        reconnect_federation_server(homeserver, token, server["destination"])


if __name__ == "__main__":
    main()
