# Validation de la version 0.1 — 10 décembre 2026

- 12 tests réussis : saisie SIRET et clé, établissement secondaire exact, recherche hors ligne, réponses absentes, limitation de débit, délai réseau, réponse CMA incohérente, génération PDF avec texte libre et long, couverture des 494 anciens codes, navigation Streamlit, export et effacement d’un résultat périmé après saisie invalide.
- Recherche réelle sur un établissement artisanal public : les deux API ont répondu ; le SIRET exact et le futur NAFA ont été retrouvés. Aucun résultat de cette entreprise n’est embarqué.
- PDF inspecté visuellement, texte et accents lisibles.
- Interface exécutée avec Streamlit AppTest. Inspection visuelle dans un navigateur non réalisée : navigateur local indisponible et téléchargement bloqué. Le rendu mobile reste à contrôler sur le poste de déploiement.
- Refonte CMA : logo Nouvelle-Aquitaine, palette bleu marine/rouge, parcours en trois étapes et cartes de comparaison.
- PDF CMA de démonstration contrôlé visuellement sur deux pages : synthèse, démarches, précisions et sources.
- Publication sur la branche `feat/nafa-repere` ; déploiement Streamlit indépendant.
