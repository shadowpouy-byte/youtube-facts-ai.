# Projet YouTube – 2 chaînes de faits

Ce dépôt prépare automatiquement des **brouillons en français** pour deux chaînes :
- **Faits Incroyables** : ton énergique et mystérieux, format cible 45 secondes.
- **Le Saviez-Vous** : ton curieux et pédagogique, format cible 60 secondes.

## Ce que le projet fait actuellement

À partir de chaque entrée de `facts.json`, le programme crée un brouillon Markdown pour chacune des deux chaînes, avec :
- un titre proposé ;
- un texte de voix off ;
- un découpage visuel ;
- une description et des hashtags ;
- une liste de vérifications avant publication ;\n- un fichier `.txt` prêt à importer dans un outil de voix off ;\n- un fichier `.srt` de sous-titres ;\n- un fichier audio `.mp3` généré par synthèse vocale ;\n- une vidéo verticale `.mp4` en 1080 × 1920 avec fond graphique et sous-titres.

Les fichiers sont créés dans `output/`. Pour chaque fait et chaque chaîne, le programme exporte aussi le texte de voix off en `.txt` et des sous-titres `.srt` avec minutage automatique approximatif.

## Lancer sur un ordinateur

1. Installer Python 3.10 ou plus récent.
2. Télécharger ou cloner ce dépôt.
3. Dans un terminal, ouvrir le dossier du projet.
4. Lancer `python main.py`.
5. Ouvrir les fichiers créés dans `output/`.

Aucune bibliothèque externe n'est nécessaire.

## Ajouter des faits

Modifier `facts.json`. Chaque fait doit contenir les trois champs texte `title`, `fact` et `source`. Mettre une vraie source fiable et consultable : une source « à vérifier » signifie que le brouillon n'est pas prêt à être publié.

## Lancer depuis GitHub

Dans l'onglet **Actions**, lancer manuellement le workflow **Générer les contenus YouTube**. GitHub installe FFmpeg et la synthèse vocale, crée les scripts, les audios, les sous-titres et les vidéos verticales, puis les regroupe dans l'artefact `contenus-youtube` à récupérer.

## Ce qui n'est pas encore automatisé

Ce projet ne génère pas encore d'images ou de montage avec des séquences vidéo réelles : la première version utilise un fond graphique animé très simple et ne publie rien sur YouTube. Il ne demande aucun mot de passe ni clé API. La génération vidéo et toute publication devront être configurées séparément, avec les autorisations appropriées et une vérification humaine avant mise en ligne.

## Sécurité et qualité

- Ne jamais ajouter de mot de passe, jeton ou clé API dans le dépôt.
- Vérifier les faits avec des sources fiables avant toute publication.
- Utiliser uniquement des images, musiques et vidéos dont les droits autorisent l'utilisation.
- Les comptes, autorisations et éventuels services payants doivent être configurés avec l'aide d'un parent ou responsable légal.
