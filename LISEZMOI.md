# BonkTiles : le studio automatique

Une commande fabrique un Short « que les pieds » complet : musique célèbre rejouée, partition avec pièges et maintiens, décors, vidéo, contrôle, titre et description.

## Ce que fait le système, chaque jour
- La nuit : il lit les vues de la chaîne, choisit la suite et fabrique 2 vidéos.
- Vers 14h et vers 18h (heure de Paris) : il ajoute une vidéo, avec titre, description et hashtags, à une liste (`feed.xml`). Zapier lit cette liste et publie la vidéo sur YouTube, en général dans la demi-heure.

Deux sites suffisent : **GitHub** (fabrique) et **Zapier** (publie). Aucune clé secrète à copier.

## Étape 1 : la chaîne
Créez la chaîne YouTube et publiez les 5 premières vidéos à la main. Le système commence à l'épisode 6.

## Étape 2 : GitHub
1. Créez un compte sur github.com, puis un dépôt **public** nommé `bonktiles`, en cochant « Add a README file ». Public est obligatoire : Zapier doit pouvoir lire les vidéos. N'y mettez jamais de mot de passe.
2. Mettez le studio dans le dépôt :
   - soit Claude le fait, si votre compte GitHub est connecté à Claude ;
   - soit à la main : envoyez `BonkTiles_studio.zip` tel quel dans le dépôt (Add file > Upload files), puis créez un fichier nommé `.github/workflows/bonktiles.yml` (Add file > Create new file) et collez-y le contenu du fichier du même nom qui se trouve dans le zip.
3. Onglet **Actions** > BonkTiles > Run workflow > « fabriquer ». Environ 30 minutes.
4. Puis Run workflow > « publier ». Un fichier `feed.xml` apparaît dans le dépôt.

## Étape 3 : Zapier
1. Sur zapier.com, créez un compte puis un Zap.
2. Déclencheur : **RSS by Zapier**, « New Item in Feed ». Feed URL : `https://raw.githubusercontent.com/VOTRE_NOM/bonktiles/main/feed.xml`
3. Action : **YouTube**, « Upload Video ». Cliquez sur Sign in et choisissez votre chaîne.
4. Title = Title ; Description = Description ; Video = Enclosure URL ; Privacy Status = **Public** ; Made for Kids = No.
5. Activez le Zap.

## Étape 4 : les vues
Dans le dépôt, mettez l'identifiant de la chaîne (il commence par UC) dans `chaine.txt`. Il se trouve dans YouTube Studio > Paramètres > Chaîne > Paramètres avancés.
`learn.py` compare alors les vues et les j'aime selon la musique, la fin, le premier décor et l'heure. Ce qui marche revient plus souvent. Le résultat est dans `RAPPORT.md`. Il faut au moins 10 vidéos pour que ce soit utile.

Pas encore testé en vrai : GitHub, Zapier et la lecture des vues, car ils demandent vos comptes. Pour tout arrêter : éteignez le Zap, puis Actions > BonkTiles > Disable workflow.

## Sur votre ordinateur
Il faut Node 22, Python 3.12, ffmpeg et Google Chrome.
```
npm install
pip install -r requirements.txt
python3 make.py              # fabrique l'épisode suivant
python3 make.py --plan 10    # montre les 10 prochains
python3 song.py --song cancan --seed 12 --out out/test && node render.mjs out/test
```
Morceaux : mountain, cancan, turkish, fifth, tell, elise, joy, ragtime, toreador, swan, bee, saints, cucaracha, nacht. Un autre `--seed` donne d'autres enchaînements et d'autres pièges.

## Ajouter une musique
Dans `song.py`, écrivez la mélodie d'un morceau du domaine public (position, durée, note) et ajoutez-la à `SONGS`. Les pièges et les maintiens se créent tout seuls. C'est le meilleur moyen de garder la chaîne variée.

Musique, modèles 3D et décors sont générés par ce code. Police : Lilita One (OFL). Moteur 3D : three.js (MIT). `episode.py` et `solo.py` sont les anciens formats.

## Classique et pop

Une vidéo sur deux est pop (musiques originales écrites pour la chaîne, ou airs célèbres en version pop). La classique sort vers 14h, la pop vers 18h. `RAPPORT.md` compare les deux styles.
