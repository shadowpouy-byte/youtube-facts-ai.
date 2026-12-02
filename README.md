# Curiosités du monde — générateur de vidéos YouTube

Le projet prépare des vidéos en français pour **une seule chaîne généraliste** : **Curiosités du monde**.

La bibliothèque contient actuellement **985 sujets** répartis entre histoire, animaux, nature, géographie, sciences, espace, technologie, sport, culture, cuisine, psychologie, économie et architecture.

## Contenu produit pour chaque sujet

- un script de narration et une fiche de préparation ;
- un fichier texte pour la voix off ;
- des sous-titres SRT ;
- une voix française neuronale via Edge TTS (`fr-FR-DeniseNeural`) ;
- une vidéo verticale MP4 en 1080 × 1920 ;
- plusieurs visuels par vidéo, avec fonds graphiques originaux si aucune image réutilisable n'est trouvée ;
- une musique instrumentale générée par le projet ;
- un fichier de crédits pour les images utilisées.

La narration est écrite dans un style parlé, sans répéter la même phrase d'introduction à chaque vidéo.

## Génération par lots

Le projet contient 985 sujets, mais il génère **110 vidéos maximum par exécution** pour éviter qu'une seule tâche GitHub Actions devienne trop longue.

Variables disponibles :
- `MAX_VIDEOS` : nombre de sujets à traiter (110 par défaut).
- `START_INDEX` : index de départ dans `facts.json` (0 par défaut).

Pour générer le lot suivant, relancer le workflow avec `START_INDEX=110`, puis 220, 330, etc. Le numéro de départ est basé sur un index commençant à zéro.

## Lancer sur GitHub

1. Ouvrir l'onglet **Actions** du dépôt.
2. Choisir **Générer les contenus YouTube**.
3. Lancer le workflow.
4. À la fin, télécharger l'artefact **contenus-youtube**.

Le workflow est aussi configuré pour se lancer après une mise à jour de la branche `main`.

## Lancer sur un ordinateur

1. Installer Python 3.10 ou plus récent et FFmpeg.
2. Télécharger ou cloner le dépôt.
3. Installer les dépendances : `pip install -r requirements.txt`.
4. Lancer `python main.py`.
5. Lancer `python render_videos.py`.

Pour choisir un lot différent, définir les variables d'environnement `MAX_VIDEOS` et `START_INDEX` avant de lancer les commandes.

## Contrôle qualité et publication

**Le projet ne publie rien automatiquement sur YouTube.** Les vidéos générées sont des brouillons à regarder et vérifier avant toute mise en ligne.

Avant publication :
- consulter la source indiquée et confirmer le fait ;
- vérifier les crédits et les licences des visuels ;
- regarder la vidéo en entier ;
- vérifier la prononciation, le rythme, les sous-titres et le mixage audio ;
- éviter les sujets sensibles ou les affirmations non confirmées.

Les pages sources sont des points de départ pour la vérification, pas une garantie automatique que chaque détail du script est exact. Les visuels Wikimedia Commons sont filtrés selon les licences reconnues par le générateur ; les crédits sont conservés dans les fichiers de sortie.

## Dépendances

- Python 3.10+
- FFmpeg
- Edge TTS
- Pillow

Ne jamais enregistrer de mot de passe, jeton ou clé API dans le dépôt.
