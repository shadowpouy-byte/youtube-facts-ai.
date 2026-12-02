# Curiosités du monde — générateur de vidéos YouTube

Le projet prépare des vidéos en français pour **une seule chaîne généraliste** : **Curiosités du monde**.

La bibliothèque contient **985 sujets uniques** dans plusieurs domaines : histoire, animaux, nature, géographie, sciences, espace, technologie, sport, culture, cuisine, psychologie, économie et architecture.

## Ce que chaque vidéo contient

- une narration française avec une voix neuronale Edge TTS (`fr-FR-DeniseNeural`) ;
- une vidéo verticale MP4 en 1080 × 1920 ;
- plusieurs visuels par vidéo, avec un mouvement de caméra léger ;
- une musique instrumentale originale générée par le projet ;
- des sous-titres SRT synchronisés sur la durée de la voix ;
- un fichier de crédits pour les visuels trouvés sur Wikimedia Commons ;
- un titre et un script de préparation.

Les scripts sont rédigés dans un style parlé, vivant et accessible. La voix reste cohérente sur toute la chaîne.

## Générer les vidéos par lots

Pour éviter les exécutions trop longues, le workflow prépare **10 vidéos par défaut**, et accepte jusqu'à **20 vidéos par lot**.

1. Ouvrir l'onglet **Actions** du dépôt.
2. Choisir **Générer les contenus YouTube**.
3. Cliquer sur **Run workflow**.
4. Renseigner :
   - `start_index` : `0` pour commencer ;
   - `max_videos` : `10` pour le lot standard (maximum 20).
5. Lancer le workflow et attendre qu'il soit terminé.
6. Télécharger l'artefact du lot.

Pour continuer, utiliser les index suivants :
- lot 1 : `start_index=0`
- lot 2 : `start_index=10`
- lot 3 : `start_index=20`
- lot 4 : `start_index=30`

Si le lot contient 20 vidéos, augmenter l'index de 20 à chaque fois. Le numéro de départ est basé sur un index commençant à zéro.

Les lots ne se lancent plus à chaque modification du dépôt : il faut les démarrer depuis Actions. Une exécution en cours n'est pas annulée simplement parce qu'une autre mise à jour est envoyée.

## Lancer sur un ordinateur

1. Installer Python 3.10 ou plus récent et FFmpeg.
2. Télécharger ou cloner le dépôt.
3. Installer les dépendances : `pip install -r requirements.txt`.
4. Définir au besoin les variables `MAX_VIDEOS` et `START_INDEX`.
5. Lancer `python main.py`, puis `python render_videos.py`.

## Contrôle qualité et publication

**Le projet ne publie rien automatiquement sur YouTube.** Les vidéos produites sont des brouillons à regarder et vérifier avant toute mise en ligne.

Avant publication :
- consulter la source indiquée et confirmer les informations ;
- vérifier les crédits et les licences des visuels ;
- regarder la vidéo en entier ;
- contrôler la prononciation, le rythme, les sous-titres et le mixage audio ;
- vérifier que le titre et la miniature représentent fidèlement le contenu.

Les sources fournies sont des points de départ pour les vérifications, pas une garantie automatique que chaque détail du script est exact. Les images Wikimedia Commons sont filtrées selon les licences reconnues par le générateur ; les crédits disponibles sont conservés dans les fichiers de sortie.

## Dépendances

- Python 3.10+
- FFmpeg
- Edge TTS
- Pillow

Ne jamais enregistrer de mot de passe, jeton ou clé API dans le dépôt.
