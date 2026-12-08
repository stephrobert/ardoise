# Three containers, three states

Two containers already exist on your machine: `accueil`, which is running, and
`rebut`, which is stopped. The image `lab-base:1.0` is there, nothing to pull.

1. Start a container `premier` from `lab-base:1.0`. It must keep running.
2. Its logs must contain the line `premier-est-la`.
3. Stop `accueil` without removing it.
4. Remove `rebut`.

Check with `dsoxlab check docker-premier-conteneur`.
