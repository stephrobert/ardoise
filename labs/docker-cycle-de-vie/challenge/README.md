# Restart without recreating

Two containers already exist: `dormeur`, stopped, which holds the file
`/empreinte.txt`, and `actif`, which is running. The image `lab-cycle:1.0` is there.

Work in `labs/docker-cycle-de-vie/challenge/work/`.

1. Start `dormeur` again. It must be the same container: its original identifier
   is written in `id-dormeur.txt`.
2. Its file `/empreinte.txt` must still be there.
3. Pause `actif`.
4. From `lab-cycle:1.0`, create a container `sortie` that ends with code `42`.

Check with `dsoxlab check docker-cycle-de-vie`.
