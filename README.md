# YouTube Masters

Jeu de collection de cartes de YouTubeurs. **La rareté d'une carte dépend du nombre d'abonnés de la chaîne.**

| Rareté | Abonnés |
|---|---|
| Commune | moins de 3 M |
| Rare | 3 à 8 M |
| Épique | 8 à 20 M |
| Légendaire | 20 à 40 M |
| Mythique | 40 à 100 M |
| Secret | 100 M et + |

Jeu de fans, non affilié aux créateurs cités.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.html` | le jeu (Pulls, Ma collection, Catalogue avec recherche) |
| `cards.js` | les cartes (généré par le script) |
| `channels.json` | **la liste des chaînes** : nom, @handle, catégorie, abonnés estimés |
| `photos/` | avatars des chaînes (remplis par le script de mise à jour) |
| `scripts/update_data.py` | récupère abonnés + avatars via l'API YouTube |
| `.github/workflows/update.yml` | mise à jour automatique chaque lundi |
| `publier.bat` + `publier_github.py` | publient tout sur GitHub (Windows, il faut Python) |

> **Important : extrais d'abord le .zip** (clic droit > « Extraire tout… »). Ne lance rien depuis l'intérieur du zip.

## 1. Mettre le site en ligne

### Option A : script (recommandé)
1. Extrais le zip, ouvre le dossier.
2. Double-clique sur **`publier.bat`** (il faut [Python](https://www.python.org/downloads/), avec « Add Python to PATH » coché).
3. Le script t'ouvre la page GitHub pour créer un **token** : descends en bas, clique **Generate token**, copie-le (`ghp_…`) et colle-le dans la fenêtre noire.
4. Il crée le dépôt `youtube-masters`, envoie les fichiers, active GitHub Pages, puis attend que le site réponde.
   Chaque étape affiche OK ou l'erreur exacte.

Le site sera sur `https://TON-PSEUDO.github.io/youtube-masters/`.

### Option B : à la main (sans rien installer)
1. Sur github.com : **+ → New repository** → nom `youtube-masters` → **Public** → *Create repository*.
2. Sur la page du dépôt : lien **uploading an existing file**.
3. Depuis le dossier **extrait**, sélectionne `index.html`, `cards.js` et le dossier `photos`, glisse-les dans la page, puis **Commit changes**.
4. **Settings → Pages → Build and deployment** : *Source* = **Deploy from a branch**, branche **main**, dossier **/ (root)** → **Save**.
5. Attends 1 à 3 minutes, puis ouvre `https://TON-PSEUDO.github.io/youtube-masters/`.

## 2. Les vrais abonnés et les photos (clé API YouTube gratuite)

Au départ, les abonnés sont des **estimations** (affichées avec « ≈ ») et il n'y a pas de photos.

### En local (le plus simple)
1. <https://console.cloud.google.com> → crée un projet → **API et services → Bibliothèque** → active **YouTube Data API v3** → **Identifiants → Créer des identifiants → Clé API**.
2. Dans le dossier du jeu, ouvre un terminal :
   ```
   set YOUTUBE_API_KEY=ta_cle
   pip install requests
   python scripts/update_data.py
   ```
3. Le script remplit `photos/` et réécrit `cards.js` (il liste les chaînes trouvées par recherche : vérifie-les).
4. Renvoie les fichiers sur GitHub (option A : relance `publier.bat`, il met à jour ce qui a changé).

### Automatique chaque lundi (optionnel)
Sur GitHub : **Settings → Secrets and variables → Actions → New repository secret** → nom `YOUTUBE_API_KEY`, valeur = ta clé.
Puis **Actions → Mettre à jour les chaînes → Run workflow** pour tester. (Si le dossier `.github` n'a pas été envoyé, le token doit avoir la case *workflow*.)

## 3. Ajouter des chaînes

Ajoute une ligne dans `channels.json` :

```json
{ "n": "Nom de la chaîne", "h": "@handle", "c": "Gaming", "s": 2.5 }
```

`s` = abonnés estimés en millions (utilisé tant que la vraie valeur n'est pas récupérée). Catégories connues : Gaming, Humour, Sciences, Tech, Vlog, Défis, Streaming, Actualités, Culture, Cuisine, Sport, Musique, Cinéma, Histoire, Lifestyle, Aventure, Éducation, Divertissement.
Puis `python scripts/update_data.py --offline` (ou sans `--offline` avec la clé) et renvoie sur GitHub.

## Notes

- La sauvegarde de la partie est dans le navigateur de chaque joueur.
- Les avatars sont ceux des chaînes YouTube ; projet de fans, non commercial.
