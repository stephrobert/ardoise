# Find your data again

Use the image `alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf`.

The container `registre` was removed. Its data is in the volume `lab-registre`.

1. Create a running container `registre` again, with that volume mounted on `/donnees`.
   `sleep infinity` keeps it alive.
2. It must find the original file `/donnees/clients.txt`.
3. Remove the container `brouillon`.
4. Keep its volume `lab-brouillon`.

Check with `dsoxlab check docker-garder-ses-donnees`.
