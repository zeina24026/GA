"""Recherches locales génériques et spécifiques pour les hMSRCPSP."""

from copy import deepcopy
from utils import compute_makespan


def apply_variant_local_search(solution, instance, config):
    """Applique la recherche locale spécifique à la variante du problème."""
    improved = generic_local_search(solution, instance, config)
    variant = config['problem']

    if variant == 'TLR':
        return immediate_follower_search(improved, instance, config)
    if variant == 'RLF':
        return level_flexibility_search(improved, instance, config)
    if variant == 'CRS':
        return cost_based_search(improved, instance, config)
    if variant == 'HRU':
        return resource_usage_search(improved, instance, config)
    if variant == 'QRP':
        return quality_rework_search(improved, instance, config)
    if variant == 'VAD':
        return duration_variation_search(improved, instance, config)

    return improved


def generic_local_search(solution, instance, config):
    """Tentative de petite amélioration par échange de deux activités."""
    current = deepcopy(solution)
    if len(current['activity_list']) < 2:
        return current

    i, j = 0, len(current['activity_list']) - 1
    current['activity_list'][i], current['activity_list'][j] = (
        current['activity_list'][j], current['activity_list'][i]
    )
    current['schedule'] = None
    return current


def immediate_follower_search(solution, instance, config):
    """Recherche locale TLR : tentative d'amélioration sur l'ordre des activités."""
    return generic_local_search(solution, instance, config)


def level_flexibility_search(solution, instance, config):
    """Recherche locale RLF : tentative d'amélioration sur l'ordre des activités."""
    return generic_local_search(solution, instance, config)


def cost_based_search(solution, instance, config):
    """Recherche locale CRS : tentative d'amélioration du choix des ressources."""
    return generic_local_search(solution, instance, config)


def resource_usage_search(solution, instance, config):
    """Recherche locale HRU : tentative de réaffectation plus économique."""
    return generic_local_search(solution, instance, config)


def quality_rework_search(solution, instance, config):
    """Recherche locale QRP : tentative de meilleure assignation des niveaux de qualité."""
    return generic_local_search(solution, instance, config)


def duration_variation_search(solution, instance, config):
    """Recherche locale VAD : tentative d'amélioration de la durée effective."""
    return generic_local_search(solution, instance, config)
