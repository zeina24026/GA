import json


def compute_makespan(schedule):
    """Calcule le makespan d'un planning simple."""
    if not schedule:
        return float('inf')
    return max(item['finish'] for item in schedule)


def compute_total_cost(schedule, instance):
    """Calcule le coût total d'un planning CRS via les ressources assignées."""
    if not schedule:
        return float('inf')

    resources = {res['id']: res for res in instance['resources']}
    total = 0.0
    used = set()
    for item in schedule:
        duration = item['finish'] - item['start']
        for rid in item.get('resources', []):
            resource = resources.get(rid, {})
            used.add(rid)
            cost = resource.get('fixed_cost', 0) + resource.get('variable_cost', 0) * duration
            total += cost
    return total


def compute_total_usage(schedule, instance):
    """Calcule le coût d'usage total HRU"""
    if not schedule:
        return float('inf')

    total = 0.0
    for item in schedule:
        duration = item['finish'] - item['start']
        usage_rate = item.get('usage_rate', 0)
        total += usage_rate * duration
    return total


def compute_total_rework(schedule, instance):
    """Calcule la somme des probabilités de rework QRP."""
    if not schedule:
        return float('inf')

    total = 0.0
    count = 0
    for item in schedule:
        rework = item.get('rework_probability', 0)
        total += rework
        count += 1
    return total / count if count > 0 else float('inf')


def save_results(path, results):
    """Enregistre les résultats dans un fichier JSON."""
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(results, handle, indent=2, ensure_ascii=False)
