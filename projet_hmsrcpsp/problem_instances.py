import json
import os
from msrcp_parser import parse_msrcp, compute_instance_features


def load_instance(path):
    """Charge une instance au format JSON ou .msrcp."""
    _, extension = os.path.splitext(path)

    if extension.lower() == '.msrcp':
        return parse_msrcp(path)
    elif extension.lower() == '.json':
        with open(path, 'r', encoding='utf-8') as handle:
            data = json.load(handle)
        return normalize_instance(data)
    else:
        raise ValueError(
            f"Format d'instance non supporté : {extension}. "
            "Formats acceptés : .msrcp, .json"
        )


def normalize_instance(raw):
    """Transforme une instance JSON brute en structure interne."""
    raw_activities = raw.get('activities', [])
    if isinstance(raw_activities, dict):
        activities = {str(aid): payload for aid, payload in raw_activities.items()}
    else:
        activities = {str(a['id']): a for a in raw_activities}

    return {
        'activities': activities,
        'resources': raw.get('resources', []),
        'skills': raw.get('skills', []),
        'project': raw.get('project', {}),
    }


def get_instance_features(instance):
    """Retourne les caractéristiques de l'instance."""
    return compute_instance_features(instance)
