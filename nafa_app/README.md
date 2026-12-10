# NAFA Repère — première version Python / Streamlit

Recherche SIRET exacte, codes APE et NAFA, alternatives et règle CMA, recherche manuelle code/métier, parcours d’orientation, export PDF, espace collaborateur et références.

## Démarrer

Python 3.11 ou 3.12 recommandé. Dans le dossier décompressé :

```sh
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS / Linux : source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Le navigateur s’ouvre sur http://localhost:8501. Une connexion Internet est nécessaire pour les recherches SIRET. Aucun compte ou jeton API n’est configuré dans cette version. Pour tester hors ligne : menu « Rechercher un métier / code », taper « boulangerie » et décocher l’actualisation CMA.

Pour un lancement simplifié, sous Windows double-cliquer sur `Lancer_Windows.bat` (Python doit être installé). Sur Mac/Linux : `bash lancer.sh`. Ces scripts créent un environnement isolé et installent les dépendances.

## Streamlit Community Cloud

Dans Streamlit Community Cloud, choisir le dépôt Romain3316/cma-reflexe-incendie, la branche feat/nafa-repere et le fichier principal nafa_app/app.py. Les dépendances propres à cette application sont dans nafa_app/requirements.txt. Aucun secret à renseigner. La création de la branche ne déploie pas automatiquement une nouvelle application. Pour un lancement local depuis la racine du dépôt, entrer d’abord dans nafa_app afin de charger sa configuration Streamlit.

## Données et fonctionnement

- Deux appels maximum en parallèle par recherche SIRET, délais réseau bornés ; aucune relance automatique.
- Correspondance exacte dans matching_etablissements, puis dans siege uniquement si le SIRET est identique.
- Les données d’établissement restent dans st.session_state, sans cache partagé et sans écriture sur disque. Le bouton Effacer la session efface les réponses et saisies locales à la session.
- La recherche manuelle embarque 494 anciens codes, la table DGE novembre 2026 corrigé et un instantané de la liste CMA daté du 10/12/2026. L’actualisation ne réécrit pas les fichiers.
- Les données non diffusibles / absentes et les échecs API restent distincts d’une conclusion métier. Aucun NAFA n’est déduit automatiquement du seul APE.
- Les questions métier sont des aides à l’entretien ; elles ne produisent pas une attribution automatique. Le libellé envisagé reste une préférence déclarée.
- API CMA : https://apiopendata.artisanat.fr/docs ; API entreprises : https://recherche-entreprises.api.gouv.fr/docs/

## Périmètre et précautions de mise en production

Prototype informatif, pas un service officiel CMA homologué. Pas d’envoi de formulaire, de modification au RNE ni de décision de qualification. Réexaminer procédures et schémas après la bascule de janvier 2027 ; vérifier les modalités d’utilisation API, la charge et les obligations d’hébergement avant diffusion. À forte fréquentation, ajouter limitation globale de débit et supervision. Faire valider les parcours par les formalistes CMA. Aucun SIRET de démonstration préchargé.

## Vérification

```sh
python -m pip install pytest
python -m pytest -q
```

Les tests automatisés simulent les services pour reproduire les cas d’erreur ; une consultation réelle a également été réalisée pendant le développement. Les versions installées pour validation figurent dans requirements.txt.
