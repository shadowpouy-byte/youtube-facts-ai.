# Projet YouTube – 2 chaînes de faits

Ce dépôt prépare des contenus en français pour deux chaînes :
- **Faits Incroyables** : ton énergique et mystérieux, format cible 45 secondes.
- **Le Saviez-Vous** : ton curieux et pédagogique, format cible 60 secondes.

## Ce que le projet génère

Pour chaque fait de `facts.json` et chaque chaîne, le programme crée :
- un brouillon Markdown avec titre, script, description et hashtags ;
- un découpage visuel indicatif ;
- un fichier texte `.txt` pour la voix off ;
- un fichier de sous-titres `.srt` ;
- un audio `.mp3` avec une voix française de synthèse ;
- une vidéo verticale `.mp4` en 1080 × 1920, avec fond graphique, titre, voix off et sous-titres.

Les fichiers sont créés dans `output/`.

## Lancer sur un ordinateur

1. Installer Python 3.10 ou plus récent et FFmpeg.
2. Télécharger ou cloner ce dépôt.
3. Dans un terminal, ouvrir le dossier du projet.
4. Installer les dépendances avec `pip install -r requirements.txt`.
5. Lancer `python main.py`, puis `python render_videos.py`.

## Ajouter des faits

Modifier `facts.json`. Chaque fait doit contenir les trois champs texte `title`, `fact` et `source`. Utiliser une source fiable et consultable. Les sources actuelles sont le Smithsonian Ocean et la NASA.

## Lancer depuis GitHub

Le workflow **Générer les contenus YouTube** démarre manuellement depuis l'onglet **Actions** ou automatiquement à chaque mise à jour de la branche `main`. Il installe FFmpeg et les dépendances, crée les scripts, les audios, les sous-titres et les vidéos, puis regroupe les fichiers dans l'artefact `contenus-youtube` (conservé 7 jours).

## Limites actuelles

Le générateur cherche des images sur Wikimedia Commons et n'utilise que les licences réutilisables qu'il sait identifier, avec un fichier de crédits. Si aucune image adaptée n'est trouvée, il crée un fond graphique original. Elle ne publie rien sur YouTube. Les vidéos doivent être visionnées et vérifiées avant toute publication.

## Sécurité et qualité

- Ne jamais ajouter de mot de passe, jeton ou clé API dans le dépôt.
- Vérifier les faits et les sources avant toute publication.
- Utiliser uniquement des images, musiques et vidéos dont les droits autorisent l'utilisation.
- Les comptes, autorisations et éventuels services payants doivent être configurés avec l'aide d'un parent ou responsable légal.
