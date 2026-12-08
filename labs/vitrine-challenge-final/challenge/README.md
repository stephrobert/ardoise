# Take over the vitrine

Your kubeconfig holds several contexts. Production, shipped with Helm, received
a broken update. Staging is waiting for a new message.

Work in `labs/vitrine-challenge-final/challenge/work/`. The chart and its values
files are in `vitrine/`.

1. Point `kubectl` at the `vitrine` cluster, with `prod` as the default namespace.
2. Bring production back to a healthy version.
3. Fix `vitrine/values-prod.yaml` so that it matches the release.
4. Update staging with the message `Recette, version 2`.
5. Make `~/.kube/vitrine.yaml` readable by you only.

Check with `dsoxlab check vitrine-challenge-final`. You need 70 out of 100, and
points 2 and 5 are mandatory.

`dsoxlab clean vitrine-challenge-final` gives you your previous `~/.kube` files back.
