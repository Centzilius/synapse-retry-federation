from datetime import datetime, timedelta
from typing import List

import requests


def get_errored_federation_servers(
    homeserver: str, token: str, since: timedelta, next_token: int = 0
) -> List:
    """Retrieves federation servers that are marked as offline since a given time

    Parameters
    ----------
    homeserver : str
        Synapse Server to work on
    token : str
        Matrix Access Token of an admin user
    since : datetime.timedelta
        The maximum period of time a server that is marked as offline should be considered
    next_token : int, optional
        Pagination parameter

    Returns
    -------
    list
        Federation servers marked as offline

    See Also
    --------
    https://element-hq.github.io/synapse/latest/usage/administration/admin_api/federation.html#list-of-destinations
    """
    data = requests.get(
        f"{homeserver}/_synapse/admin/v1/federation/destinations?order_by=failure_ts&dir=b&from={next_token}&limit=1000",
        headers={"Authorization": f"Bearer {token}"},
    ).json()
    result = []
    for destination in data["destinations"]:
        if not destination["failure_ts"]:
            continue
        failure_ts = datetime.fromtimestamp(destination["failure_ts"] / 1000)
        if (datetime.now() - since) > failure_ts:
            continue
        result.append(destination)
    if "next_token" in data.keys():
        result.extend(
            get_errored_federation_servers(
                homeserver, token, since, int(data["next_token"])
            )
        )
    return result


def reconnect_federation_server(homeserver: str, token: str, server: str) -> None:
    """This API resets the retry timing for a specific remote server and tries to connect to the remote server again.

    Parameters
    ----------
    homeserver : str
        Synapse Server to work on
    token : str
        Matrix Access Token of an admin user
    server : str
        Remote server to reconnect to

    See Also
    --------
    https://element-hq.github.io/synapse/latest/usage/administration/admin_api/federation.html#reset-connection-timeout
    """
    requests.post(
        f"{homeserver}/_synapse/admin/v1/federation/destinations/{server}/reset_connection",
        headers={"Authorization": f"Bearer {token}"},
    ).raise_for_status()
