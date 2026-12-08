# Find information about a container

The container `greffier` is running on your machine. Find four pieces of
information about it. Do not stop it: a stopped container has no address and
no port.

Work in `labs/docker-inspecter-un-conteneur/challenge/work/`.

| To find | Where to write it |
|---|---|
| The token `greffier` printed when it started | `reponses.txt`, line `jeton=` |
| The IP address of the container | `reponses.txt`, line `adresse=` |
| The port on your machine that leads to port 80 of the container | `reponses.txt`, line `port=` |
| The file `/var/log/greffier/trace.log` from the container | copy it as `trace.log` |

These values change each time the lab starts.

Check with `dsoxlab check docker-inspecter-un-conteneur`.
