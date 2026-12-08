# Un serveur configuré de l'extérieur

Travaillez dans `labs/docker-configurer-un-conteneur/challenge/work/`.

Créez un dossier `page` avec un fichier `index.html` qui contient `Guichet ouvert`.

Lancez un conteneur `affiche` à partir de l'image `nginx:1.30.5@sha256:9bf97bd7714f5e24c1ccd545ecb9eb5435cb6d109c97cebb15e7e455e0239edb` :

1. il sert votre page sur <http://localhost:8211> ;
2. il a la variable `SERVICE=guichet` ;
3. la page vient de votre dossier `page`, monté sur `/usr/share/nginx/html` ;
4. le conteneur ne peut pas écrire dans ce dossier.

Validez avec `dsoxlab check docker-configurer-un-conteneur`.
