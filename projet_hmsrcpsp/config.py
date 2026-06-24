def get_config(problem):
    """Retourne la configuration par défaut pour chaque variante hMSRCPSP."""
    base = {
        'problem': problem,
        'population_size': 20,
        'generations': 50,
        'selection_rate': 0.5,
        'mutation_rate': 0.2,
    }

    if problem == 'TLR':
        base['mutation_rate'] = 0.25
    elif problem == 'RLF':
        base['selection_rate'] = 0.6
    elif problem == 'CRS':
        base['population_size'] = 30
    elif problem == 'HRU':
        base['generations'] = 60
    elif problem == 'QRP':
        base['mutation_rate'] = 0.15
    elif problem == 'VAD':
        base['population_size'] = 25

    return base
