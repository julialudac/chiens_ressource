Ce document décrit la vision fonctionnelle et métier du projet. Il n'est pas une spécification technique exhaustive ni une instruction d'implémentation immédiate.

Je vais également fournir des images de référence pour illustrer certaines idées d'interface et d'expérience utilisateur.

Ne commence pas immédiatement à coder. Nous allons procéder progressivement, en définissant un MVP, puis en implémentant les fonctionnalités par petites étapes.

Tu peux me proposer des améliorations fonctionnelles ou techniques, lever des ambiguïtés, mais distingue clairement les éléments que j'ai demandés de tes propres suggestions.

Respecte mes choix techniques et mes conventions de développement. En cas de doute important, demande-moi confirmation plutôt que de prendre une décision structurante arbitraire.


## But du programme et features
### Read
Avoir un dashboard qui me permet de lister les binômes ressources avec qui je peux me promener et éventuellement qui pourront aider pour certains cas clients.
Je pense, pour l'affichage, avoir le style du Pokédex (mais sans numéro lol) pour une navigation plus facile. Et à la place des types affichés on a les caractères affichés lol en-dessous de chaque carte. Chaque caractère peut lui être associé une couleur au hasard ou déterminé. Pour les autres attributs que le nom de l'humain, du chien et leur type, ils seront visibles en cliquant sur la carte.
Il y aura, tout comme pour un Pokédex une barre de recherche, et on pourra filtrer par attribut.
Ce serait possible d'exporter les données sous forme d'Excel, ou d'en importer
### Write, delete, update
Il y aura des possibilités d'ajouter, modifier ou supprimer un binôme. 
On ajoute avec un bouton, et on supprime/modifie en allant sur la carte du binôme.


## Des attributs pour chaque binôme
Les 2 premiers sont obligatoires, les autres optionnels.
- nom de l'humain : string
- nom du chien : string
- sexe du chien : F/M
- taille du chien : petit/moyen/grand
- stérilisé ? : bool
- race du chien : string
- caractères et problématiques du chien : des traits choisis dans une liste de référence, chacun avec une note facultative propre au chien
- age du chien ? : number
- numéro de téléphone : string
- date de rencontre ? : string
- contexte de rencontre ? : string
- ville : string
- véhiculé : bool
- disponibilités : des créneaux hebdomadaires, chacun composé d'un jour et d'un moment de la journée (matin, après-midi ou soir). Les nuances (vacances, exceptions) vont dans les notes.
- plus tard : image du chien qui sera l'image de la carte 
- tutoiement : bool
- notes : champ libre de texte où on peut mettre tout ce qu'on veut de précis et spécifique
Attributs à ordonner dans un ordre pertinent.
Quand on est sur le dashboard principal qui contient toutes les cartes de binômes, chaque carte a comme titre [nom de l'humain] & [nom du chien], éventuellement une image du chien, puis en-dessous les caractères du chien.


## Caractères et problématiques
non exhaustif
Les couleurs générées au hasard peuvent être stockées dans la base de données en même temps que les caractères ou problématiques auxquels elles sont associées. Cela pourrait être sous format RGB ou hexa.
### Caractères
- calme
- indépendant
- joueur avec l'homme
- joueur avec les chiens +
- joueur avec les chiens +++
- excité
- actif
- soumis
- dominant (orange)
- proche de l'homme
- bien codé (vert)
- a du répondant
- gourmand
- sociable (vert)
### Problématiques
- harceleur
- réactif (rouge)
- agressif chiens (rouge)
- agressif humains (rouge)
- agressif mâles entiers
- agressif femelles
- réactif chiens
- craintif (bleu foncé)
- hyperattaché


## Plus tard : un chatbot qui permettra diverses actions et des actions successives
- actions de read comme afficher des binômes d'après des critères écrits en texte plutôt qu'utiliser les filtres
- actions pour suggérer un ou des messages à dire au/aux binôme(s) à contacter : demander les disponibilités ou proposer des dates, horaires ou lieux en fonction de ce que l'utilisateur choisit, après avoir dit l'objectif principal de la balade (balade avec un chien que je promène, balade pour aider un chien etc)
En gros, le chatbot pourra répondre, puis suggérer quoi faire après ainsi que des options tout en laissant la main à l'utilisateur de choisir ce qu'il veut.


## Détails techniques du projet

Le programme est sous forme de SaaS local.

### Méthode 
- appliquer le clean code et tout ce qui va avec : TDD, SoC, etc dès que c'est possible
- faire un commit à chaque petite implémentation ajoutée. Demander en cas de doute.
- Les noms des commit seront de la forme [type de commit] : implémentation. Ils seront faits en anglais. Exemple : "feat: Implement add a new pair". Types de commit possibles: feat, fix, docs, refactor, test, chore.
- documenter des choix techniques quand c'est nécessaire.

### Stack
- backend : FastAPI. Python typé
- frontend : Typescript + React
- DB : SQLite. Car le SGBD est meilleur pour gérer les relations. Même si on sacrifie la possibilité de facilement modifier des données à la main sans passer par le logiciel ou des manip techniques. On peut documenter ce choix dans un .md. Quand Docker sera utilisé, on pourra utiliser un PostgreSQL.
- dans un premier temps sans Docker, dans un 2e temps permettre l'utilisation de Docker

### Organisation du backend
Principe : le service reçoit et renvoie des DTO ; les entités ne sortent pas de la couche service ; les routers ne font que la traduction HTTP.
- `api/models.py` : les tables (`table=True`).
- `api/schemas.py` : les formes de l'API. `XBase` regroupe les champs communs (ce n'est pas une table), `XCreate` est le corps d'une requête de création, `XPublic` la réponse.
- `api/repositories.py` : l'accès à la base, sans logique métier. Une classe par entité.
- `api/services.py` : la logique métier ; lève des exceptions métier. Une classe par entité.
- `api/dependencies.py` : l'assemblage des sessions, repositories et services injectés dans les routes.
- `api/routers/` : uniquement la traduction HTTP (routes, codes de succès). Pas de `try` / `except` : les erreurs sont traduites par les gestionnaires d'exceptions.
- `api/exception_handlers.py` : traduit chaque exception métier en erreur HTTP, pour toute l'application.
- Le schéma de la base est décrit dans `docs/dataModel.md`.
- Les services et les repositories sont des classes, assemblées dans `dependencies.py`.

### Conventions de code
- Python typé en mode strict (Pylance). On annote au minimum les paramètres et les valeurs de retour.
- Toute énumération stockée en base passe par `values_enum` (on stocke la valeur, pas le nom du membre).
- Les textes longs utilisent `sa.Text`.
- Les tests et les exemples n'utilisent que des données fictives ou les miennes, jamais celles de clients.
- Tables that only exist through a pair (`pair_trait`, `availability`) have no `id` of their own: their primary key is made of the pair's ID and the columns that identify the row. They are deleted with their pair (cascade).

### Gestion des erreurs
- Les services lèvent des exceptions métier, nommées `<Chose><Problème>Error` (ex. `PairNotFoundError`). Elles ne connaissent pas HTTP : jamais d'`HTTPException` dans un service.
- Les repositories ne lèvent pas d'exception métier : ils renvoient `None` quand ils ne trouvent rien, et c'est le service qui décide si c'est une erreur.
- Chaque exception métier est associée à un code HTTP dans `api/exception_handlers.py` (404 introuvable, 409 conflit, 422 données invalides).
- Toutes les erreurs suivent le format des erreurs de validation de FastAPI : `{"detail": [{"type", "loc", "msg"}]}`.
- On n'attrape une exception que pour la traduire, la gérer réellement ou lui ajouter du contexte (`raise ... from e`). Sinon, on la laisse remonter : une erreur imprévue doit devenir un 500.
- Les schémas de requête refusent les champs inconnus (`extra="forbid"`).

### Ajouter un champ au binôme
1. Le déclarer dans `PairBase` (`api/schemas.py`).
2. Le reporter dans `PairUpdate`, en facultatif (`| None = None`). Le test `test_pair_update_has_the_same_fields_as_pair_create` le vérifie.
3. L'ajouter à `FULL_PAIR` dans les tests de création.
4. Générer, relire et appliquer la migration, puis vérifier avec `alembic check`.
5. Régénérer le diagramme : `paracelsus inject ../docs/dataModel.md`.

### Modification partielle (PATCH)
- Un champ absent de la requête n'est pas modifié.
- Un champ envoyé à `null` est effacé, sauf `human_name` et `dog_name`, qui ne peuvent pas être vidés.
- `traits` et `availabilities`, s'ils sont envoyés, remplacent tous les éléments actuels. `[]` les retire tous ; `null` est refusé, pour que la suppression soit toujours explicite. Un créneau en double est refusé.
- Un champ inconnu est refusé (422), et rien n'est modifié.
- Le service valide tout (y compris les traits) avant de modifier quoi que ce soit.

### Migrations (Alembic)
- Chaque modification de modèle s'accompagne d'une migration, dans le même commit.
- Toujours relire une migration générée avant de l'appliquer.
- Ne jamais modifier une migration déjà appliquée : en créer une nouvelle.
- Une migration de données n'importe jamais les modèles de l'application (utiliser `sa.table`).
- Pour annuler une migration : `alembic downgrade -1` **avant** de supprimer son fichier.

### Commandes utiles
À lancer depuis `backend/`, avec l'environnement virtuel activé.

| Action | Commande |
|---|---|
| Lancer le serveur | `fastapi dev api/main.py` |
| Lancer les tests | `pytest` |
| Générer une migration | `alembic revision --autogenerate -m "description"` |
| Appliquer les migrations | `alembic upgrade head` |
| Vérifier qu'aucune migration ne manque | `alembic check` |
| Mettre à jour le diagramme des tables | `paracelsus inject ../docs/dataModel.md` |
| Vérifier le style et les imports | `ruff check .` |
| Détecter le code mort | `vulture` |

### Avant chaque commit
- `pytest` passe.
- Si les modèles ont changé : migration générée, relue et appliquée, `alembic check` sans changement, diagramme régénéré.
- `ruff check .` ne signale rien.

## Lien avec des fichiers Excel
Les données réelles sont stockées dans une base de données SGBD comme vu dans la partie Stack.
Nous n'exluons néanmoins pas un moyen pour manipuler les données sans avoir à toucher au programme que cela soit pour importer ou exporter un fichier excel.

Dans un premier temps, on est content d'importer un fichier excel pour mettre à jour quitte à écraser les données existantes, et d'exporter toutes les données dans un ficher excel.

Concernant les photos de chiens, je pense il y aurait une solution pour les stocker dans un fichier local près du fichier excel.