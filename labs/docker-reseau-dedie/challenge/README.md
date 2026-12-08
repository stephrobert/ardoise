# Talk by name

The containers `annuaire` (a web server) and `visiteur` are already running.
`visiteur` cannot find `annuaire` by name.

1. Create a network `lab-reseau`.
2. Plug `annuaire` into it without recreating it.
3. `visiteur` must reach `http://annuaire`.
4. Start a container `neuf`, from `alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf`, straight on `lab-reseau`.
   `sleep infinity` keeps it alive.

Check with `dsoxlab check docker-reseau-dedie`.
