"""Parser pour le format MSLIB4 .msrcp."""

import re


def parse_msrcp(filepath):
    """Charge une instance au format .msrcp et la normalise en structure interne."""
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = [line.rstrip('\n') for line in f.readlines()]

    instance = {
        'activities': {},
        'resources': [],
        'skills': [],
        'project': {},
    }

    # Trouver les index des sections
    section_starts = {}
    for i, line in enumerate(lines):
        if '* Project Module *' in line:
            section_starts['project'] = i
        elif '* Workforce Module with Skill Levels *' in line:
            section_starts['skill_levels'] = i
        elif '* Skill Requirements Module *' in line:
            section_starts['skill_reqs'] = i
        elif '* Skill Level Requirements Module *' in line:
            section_starts['level_reqs'] = i
        elif '* Workforce Module *' in line and 'Skill Levels' not in line:
            section_starts['workforce'] = i

    # === PROJECT MODULE ===
    if 'project' in section_starts:
        start = section_starts['project']
        # Lire l'en-tête
        header = lines[start + 1].split()
        num_activities = int(header[0])
        num_resources = int(header[1])
        num_skills = int(header[2])
        
        instance['project'] = {
            'num_activities': num_activities,
            'num_resources': num_resources,
            'num_skills': num_skills,
        }

        # Lire les durées (première ligne après l'en-tête jusqu'aux prédécesseurs)
        durations = []
        line_idx = start + 2
        
        # Lire les durées : elles peuvent être une ou plusieurs par ligne
        while len(durations) < num_activities and line_idx < len(lines):
            line = lines[line_idx].strip()
            if line and line not in ['', '* Workforce Module *', '* Workforce Module with Skill Levels *']:
                # Vérifier si c'est un entier
                try:
                    dur = int(line)
                    durations.append(dur)
                    line_idx += 1
                except ValueError:
                    # C'est probablement le début des successeurs
                    break
            else:
                line_idx += 1

        # Initialiser les activités avec des listes vides de prédécesseurs
        successors_by_act = {}
        for act_id in range(num_activities):
            instance['activities'][str(act_id)] = {
                'id': act_id,
                'duration': durations[act_id] if act_id < len(durations) else 1,
                'predecessors': [],
                'requirements': [],
            }
            successors_by_act[act_id] = []

        # Lire les successeurs
        for act_id in range(num_activities):
            while line_idx < len(lines):
                line = lines[line_idx].strip()
                line_idx += 1
                
                if line and '* ' not in line:
                    parts = line.split()
                    if len(parts) >= 2:
                        # parts[0] est l'activité actuelle (devrait être act_id)
                        # parts[1] est le nombre de successeurs
                        # parts[2:] sont les successeurs
                        num_succ = int(parts[1])
                        successors = []
                        if num_succ > 0 and len(parts) > 2:
                            successors = [int(parts[j]) for j in range(2, min(2 + num_succ, len(parts)))]
                        successors_by_act[act_id] = successors
                    break

        # Convertir les successeurs en prédécesseurs
        for act_id, succ_list in successors_by_act.items():
            for succ in succ_list:
                if succ in successors_by_act:  # Vérifier que le successeur existe
                    instance['activities'][str(succ)]['predecessors'].append(act_id)

    # === WORKFORCE MODULE ===
    if 'workforce' in section_starts:
        start = section_starts['workforce']
        line_idx = start + 1
        res_id = 0
        while line_idx < len(lines) and res_id < num_resources:
            line = lines[line_idx].strip()
            line_idx += 1
            
            if line and '* ' not in line:
                parts = line.split()
                if len(parts) >= 1:
                    instance['resources'].append({
                        'id': f'R{res_id}',
                        'availability': int(parts[0]),
                        'cost': float(parts[1]) if len(parts) > 1 else 0.0,
                        'skills': {},
                    })
                    res_id += 1

    # === WORKFORCE MODULE WITH SKILL LEVELS ===
    if 'skill_levels' in section_starts:
        start = section_starts['skill_levels']
        line_idx = start + 1
        rid = 0
        
        while line_idx < len(lines) and rid < len(instance['resources']):
            line = lines[line_idx].strip()
            line_idx += 1
            
            if line and '* ' not in line:
                parts = line.split()
                for sid, level_str in enumerate(parts):
                    try:
                        level = int(level_str)
                        if level > 0:
                            instance['resources'][rid]['skills'][f'S{sid}'] = level
                            if f'S{sid}' not in instance['skills']:
                                instance['skills'].append(f'S{sid}')
                    except ValueError:
                        pass
                rid += 1

    # === SKILL REQUIREMENTS MODULE ===
    if 'skill_reqs' in section_starts:
        start = section_starts['skill_reqs']
        line_idx = start + 1
        act_id = 0
        
        while line_idx < len(lines) and act_id < num_activities:
            line = lines[line_idx].strip()
            line_idx += 1
            
            if line and '* ' not in line:
                parts = line.split()
                for sid, req_str in enumerate(parts):
                    try:
                        req = int(req_str)
                        if req > 0 and str(act_id) in instance['activities']:
                            instance['activities'][str(act_id)]['requirements'].append({
                                'skill': f'S{sid}',
                                'amount': req,
                                'level': 1,
                            })
                    except ValueError:
                        pass
                act_id += 1

    # === SKILL LEVEL REQUIREMENTS MODULE ===
    if 'level_reqs' in section_starts:
        start = section_starts['level_reqs']
        line_idx = start + 1
        act_id = 0
        
        while line_idx < len(lines) and act_id < num_activities:
            line = lines[line_idx].strip()
            line_idx += 1
            
            if line and '* ' not in line and line != '-1':
                parts = line.split()
                for i, req_idx_str in enumerate(parts):
                    try:
                        req_idx = int(req_idx_str)
                        if str(act_id) in instance['activities']:
                            if i < len(instance['activities'][str(act_id)]['requirements']):
                                instance['activities'][str(act_id)]['requirements'][i]['level'] = req_idx
                    except ValueError:
                        pass
                act_id += 1

    return instance


def compute_instance_features(instance):
    """Calcule les caractéristiques de l'instance pour l'analyse."""
    activities = instance['activities']
    resources = instance['resources']
    skills = instance['skills']

    num_activities = len(activities)
    num_resources = len(resources)
    num_skills = len(skills)

    # Nombre de précédences
    num_precedences = sum(len(a.get('predecessors', [])) for a in activities.values())

    # Densité du graphe
    if num_activities > 1:
        max_edges = num_activities * (num_activities - 1) // 2
        graph_density = num_precedences / max_edges if max_edges > 0 else 0
    else:
        graph_density = 0

    # Longueur du chemin critique (approximée par max profondeur)
    def compute_depth(act_id, memo=None):
        if memo is None:
            memo = {}
        act_id_str = str(act_id)
        if act_id_str in memo:
            return memo[act_id_str]
        
        if act_id_str not in activities:
            return 1
            
        preds = activities[act_id_str].get('predecessors', [])
        if not preds:
            depth = 1
        else:
            depth = 1 + max(compute_depth(str(p), memo) for p in preds if str(p) in activities)
        memo[act_id_str] = depth
        return depth

    critical_path_length = max(compute_depth(i) for i in range(num_activities)) if num_activities > 0 else 0

    # Compétences par ressource
    skills_per_resource = [len(r.get('skills', {})) for r in resources]
    avg_skills_per_resource = sum(skills_per_resource) / num_resources if num_resources > 0 else 0

    # Flexibilité moyenne (nombre d'activités / ressources pouvant les faire)
    flexibility_per_activity = {}
    for act_id, act in activities.items():
        reqs = act.get('requirements', [])
        capable_resources = 0
        for req in reqs:
            skill = req['skill']
            level = req.get('level', 1)
            for res in resources:
                res_level = res.get('skills', {}).get(skill)
                if res_level and res_level >= level:
                    capable_resources += 1
        flexibility_per_activity[act_id] = capable_resources if reqs else num_resources

    avg_flexibility = sum(flexibility_per_activity.values()) / num_activities if num_activities > 0 else 0

    # Rareté des compétences
    skill_rarity = {}
    for skill in skills:
        capable_count = 0
        for res in resources:
            if skill in res.get('skills', {}):
                capable_count += 1
        rarity = (num_resources - capable_count) / num_resources if num_resources > 0 else 0
        skill_rarity[skill] = rarity

    avg_rarity = sum(skill_rarity.values()) / num_skills if num_skills > 0 else 0
    max_rarity = max(skill_rarity.values()) if skill_rarity else 0

    return {
        'num_activities': num_activities,
        'num_resources': num_resources,
        'num_skills': num_skills,
        'num_precedences': num_precedences,
        'graph_density': graph_density,
        'critical_path_length': critical_path_length,
        'avg_skills_per_resource': avg_skills_per_resource,
        'avg_flexibility': avg_flexibility,
        'avg_skill_rarity': avg_rarity,
        'max_skill_rarity': max_rarity,
        'skill_rarity': skill_rarity,
    }
