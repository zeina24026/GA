import argparse
import os

from genetic_algorithm import GeneticAlgorithm
from problem_instances import load_instance, get_instance_features
from config import get_config
from utils import save_results


def parse_args():
    parser = argparse.ArgumentParser(
        description='Résolution des hMSRCPSP avec un algorithme génétique hybride.'
    )
    parser.add_argument(
        '--problem',
        type=str,
        required=True,
        choices=['TLR', 'RLF', 'CRS', 'HRU', 'QRP', 'VAD'],
        help='Type de problème à résoudre.'
    )
    parser.add_argument(
        '--instance',
        type=str,
        required=True,
        help='Chemin du fichier d’instance (.msrcp ou .json).'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='results/result.json',
        help='Chemin du fichier de sortie des résultats.'
    )
    return parser.parse_args()


def print_instance_features(features):
    """Affiche les caractéristiques de l'instance."""
    print("\n=== Caractéristiques de l'instance ===")
    print(f"Nombre d'activités: {features['num_activities']}")
    print(f"Nombre de ressources: {features['num_resources']}")
    print(f"Nombre de compétences: {features['num_skills']}")
    print(f"Nombre de précédences: {features['num_precedences']}")
    print(f"Densité du graphe: {features['graph_density']:.3f}")
    print(f"Longueur du chemin critique: {features['critical_path_length']}")
    print(f"Nombre moyen de compétences par ressource: {features['avg_skills_per_resource']:.2f}")
    print(f"Flexibilité moyenne: {features['avg_flexibility']:.2f}")
    print(f"Rareté moyenne des compétences: {features['avg_skill_rarity']:.3f}")
    print(f"Rareté maximale des compétences: {features['max_skill_rarity']:.3f}")
    print()


def main():
    args = parse_args()
    os.makedirs(os.path.dirname(args.output) or '.', exist_ok=True)

    print(f"\nChargement de l'instance : {args.instance}...")
    instance = load_instance(args.instance)
    features = get_instance_features(instance)
    print_instance_features(features)

    config = get_config(args.problem)
    
    print(f"Lancement du GA pour la variante {args.problem}...")
    ga = GeneticAlgorithm(instance, config)
    best_solution = ga.run()

    print('\n=== Résultat ==="')
    print(f"Problème : {args.problem}")
    print(f"Instance : {args.instance}")
    print('Meilleure solution trouvée :')
    print(best_solution)

    save_results(args.output, {
        'problem': args.problem,
        'instance': args.instance,
        'instance_features': features,
        'best_solution': best_solution,
        'config': config,
    })
    print(f'\nRésultats sauvegardés dans : {args.output}\n')


if __name__ == '__main__':
    main()
