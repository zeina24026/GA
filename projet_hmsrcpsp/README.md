# projet_hmsrcpsp

## Projet : Résolution des hMSRCPSP avec Algorithme Génétique

Ce projet implémente un cadre de résolution pour les problèmes de planification de projets avec ressources multi-compétentes et hiérarchisées (hMSRCPSP), basé sur l'article "A solution framework for multi-skilled project scheduling problems with hierarchical skills".

### Objectif

Résoudre des problèmes de planification de projets multi-compétents et hiérarchiques en utilisant un algorithme génétique hybride.

### Variantes de problèmes prises en charge

- **TLR** : Task-Level Restriction
- **RLF** : Resource-Level Flexibility
- **CRS** : Costs of Resource Skills
- **HRU** : Heterogeneous Resource Usage
- **QRP** : Quality as Rework Probability
- **VAD** : Variable Activity Duration

### Structure des fichiers Python

- `main.py` : Point d'entrée du projet, gestion des arguments et lancement des expériences.
- `genetic_algorithm.py` : Implémentation du cadre de l'algorithme génétique (initialisation, sélection, croisement, mutation, génération de planning).
- `local_search.py` : Implémentation des recherches locales génériques et spécifiques à chaque variante.
- `problem_instances.py` : Chargement et gestion des instances MSLIB4.
- `utils.py` : Fonctions utilitaires (lecture/écriture de fichiers, métriques, etc.).
- `config.py` : Paramètres de configuration (taille de population, nombre de générations, etc.).

### Exécution

1. Copier les fichiers d'instances MSLIB4 dans le dossier `instances/MSLIB4/`.
2. Lancer le script principal depuis le dossier `projet_hmsrcpsp` :

```bash
cd projet_hmsrcpsp
python main.py --problem TLR --instance instances/sample_instance.json --output results/sample_result.json
```

3. Si vos instances sont encore au format `.msrcp`, elles ne sont pas encore prises en charge par le parser actuel.
   - Convertissez-les en JSON,
   - ou je peux étendre `problem_instances.py` pour parser `.msrcp` directement.

4. Les résultats seront enregistrés dans le dossier `results/`.

### Conseils pour l'IA de VS Code

- Chaque fichier doit être bien commenté et structuré.
- Les classes et fonctions doivent avoir des docstrings explicites.
- Les entrées/sorties doivent être clairement définies.
- Tester chaque module séparément avant de lancer l'ensemble.

### Exemple d'arborescence du projet

```
projet_hmsrcpsp/
├── main.py
├── genetic_algorithm.py
├── local_search.py
├── problem_instances.py
├── utils.py
├── config.py
├── instances/
│   └── mslib4_001.json
├── results/
│   └── result_001.txt
└── README.md
```
