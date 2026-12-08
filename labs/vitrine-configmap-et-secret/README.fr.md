# Sortir le message de l'image

Changer un texte ne doit pas obliger à reconstruire une image.

Page associée : [Les bases de Kubernetes](https://www.stephane-robert.info/docs/conteneurs/orchestrateurs/kubernetes/fundamentals/).

## Avant de commencer

```bash
dsoxlab start vitrine-configmap-et-secret
```

Le lab ouvre un terminal dans son dossier de travail. La première fois, créer le cluster prend une à deux minutes.
Sorties relevées avec kind 0.33.0, kubectl 1.37.3 et Kubernetes 1.37.0, le 8 décembre 2026. Vos noms et vos durées seront différents.

## 1. Mettre la page dans une ConfigMap

Une ConfigMap garde des réglages hors de l'image.

Ouvrez le fichier avec `nano app.yaml`, enregistrez avec `Ctrl+O` puis `Entrée`, quittez avec `Ctrl+X`. En YAML, les espaces en début de ligne comptent.

Ajoutez à la fin :

```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: vitrine-page
data:
  index.html: |
    <h1>Bienvenue</h1>
  message: Bienvenue
```

Puis, dans le Deployment, sous `ports:`, ajoutez `env` et `volumeMounts` au conteneur, et `volumes` au même niveau que `containers` :

```yaml
          ports:
            - containerPort: 80
          env:
            - name: MESSAGE
              valueFrom:
                configMapKeyRef:
                  name: vitrine-page
                  key: message
          volumeMounts:
            - name: page
              mountPath: /usr/share/nginx/html
      volumes:
        - name: page
          configMap:
            name: vitrine-page
```

```bash
kubectl apply -f app.yaml
kubectl rollout status deployment/vitrine
```

Dans un **second terminal**, ouvrez le passage et laissez-le tourner :

```bash
kubectl port-forward svc/vitrine 8080:80
```

```text
Forwarding from 127.0.0.1:8080 -> 80
Forwarding from [::1]:8080 -> 80
```

```bash
curl -s http://localhost:8080
```

```text
<h1>Bienvenue</h1>
```

## 2. Changer le message

Dans la ConfigMap, remplacez les **deux** `Bienvenue` par `Bonjour`, puis appliquez. Attendez : la mise à jour du fichier dans le conteneur a pris 55 secondes sur notre machine.

```bash
kubectl apply -f app.yaml
curl -s http://localhost:8080
```

```text
<h1>Bonjour</h1>
```

```bash
curl -s http://localhost:8080 > page.txt
```

## 3. La variable n'a pas suivi

```bash
kubectl exec deploy/vitrine -- printenv MESSAGE
kubectl exec deploy/vitrine -- printenv MESSAGE > avant.txt
```

```text
Bienvenue
```

`kubectl exec` lance une commande dans un Pod. Une variable n'est lue qu'au démarrage. Redémarrez les Pods :

```bash
kubectl rollout restart deployment/vitrine
kubectl rollout status deployment/vitrine
kubectl exec deploy/vitrine -- printenv MESSAGE
kubectl exec deploy/vitrine -- printenv MESSAGE > apres.txt
```

```text
Bonjour
```

## 4. Lire un Secret

La valeur ci-dessous est factice. N'y mettez jamais un vrai mot de passe pour un essai.

```bash
kubectl create secret generic vitrine-acces --from-literal=motdepasse=valeur-factice
kubectl get secret vitrine-acces -o jsonpath='{.data.motdepasse}'
```

```text
secret/vitrine-acces created
dmFsZXVyLWZhY3RpY2U=
```

`-o jsonpath` affiche un seul champ. Cette suite de lettres est du base64, que n'importe qui décode :

```bash
kubectl get secret vitrine-acces -o jsonpath='{.data.motdepasse}' | base64 -d > secret.txt
cat secret.txt
```

```text
valeur-factice
```

Le `|` passe la sortie de la première commande à la seconde. Un Secret est encodé, pas chiffré.

## Vérifier

```bash
dsoxlab check vitrine-configmap-et-secret
```

`exit` ferme le terminal du lab. **Ne supprimez pas le cluster `vitrine`** : il sert toute la journée.
