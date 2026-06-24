import random
from collections import deque

from local_search import apply_variant_local_search
from utils import (
    compute_makespan,
    compute_total_cost,
    compute_total_usage,
    compute_total_rework,
)


class GeneticAlgorithm:
    """Cadre génétique hybride pour les hMSRCPSP."""

    def __init__(self, instance, config):
        self.instance = instance
        self.config = config
        self.population = []
        self.activity_ids = list(instance['activities'].keys())
        self.resource_ids = [res['id'] for res in instance['resources']]

    def run(self):
        print("[GA] Starting population initialization...")
        self.population = self.initialize_population()
        print(f"[GA] Population initialized: {len(self.population)} individuals")
        
        print("[GA] Evaluating initial population...")
        self.evaluate_population(self.population)
        print(f"[GA] Initial population evaluated")

        print(f"[GA] Starting evolution for {self.config['generations']} generations...")
        for generation in range(self.config['generations']):
            if generation % 10 == 0:
                best_fitness = min(sol['fitness'] for sol in self.population)
                print(f"[GA] Generation {generation}: best_fitness={best_fitness:.2f}")
            
            selected = self.selection(self.population)
            offspring = self.crossover(selected)
            mutated = self.mutation(offspring)
            improved = self.local_search_population(mutated)
            self.evaluate_population(improved)
            self.population = self.replace_population(self.population, improved)

        print("[GA] Evolution complete")
        best = min(self.population, key=lambda sol: sol['fitness'])
        return best

    def initialize_population(self):
        population = []
        for _ in range(self.config['population_size']):
            chromosome = self.generate_random_chromosome()
            population.append(chromosome)
        return population

    def generate_random_chromosome(self):
        activity_list = self.activity_ids[:]
        random.shuffle(activity_list)
        resource_priority = self.resource_ids[:]
        random.shuffle(resource_priority)
        return {
            'activity_list': activity_list,
            'resource_priority': resource_priority,
            'schedule': None,
            'fitness': float('inf'),
        }

    def evaluate_population(self, population):
        for solution in population:
            solution['schedule'] = self.decode_schedule(solution)
            solution['fitness'] = self.compute_fitness(solution['schedule'])

    def selection(self, population):
        population = sorted(population, key=lambda sol: sol['fitness'])
        keep = max(2, int(len(population) * self.config['selection_rate']))
        return population[:keep]

    def crossover(self, selected):
        children = []
        while len(children) < self.config['population_size']:
            parent_a = random.choice(selected)
            parent_b = random.choice(selected)
            child = {
                'activity_list': self.order_crossover(parent_a['activity_list'], parent_b['activity_list']),
                'resource_priority': self.order_crossover(parent_a['resource_priority'], parent_b['resource_priority']),
                'schedule': None,
                'fitness': float('inf'),
            }
            children.append(child)
        return children

    def order_crossover(self, a, b):
        size = len(a)
        if size < 2:
            return a[:]

        start, end = sorted(random.sample(range(size), 2))
        child = [None] * size
        child[start:end + 1] = a[start:end + 1]
        pointer = 0
        for gene in b:
            if gene not in child:
                while child[pointer] is not None:
                    pointer += 1
                child[pointer] = gene
        return child

    def mutation(self, offspring):
        for solution in offspring:
            if random.random() < self.config['mutation_rate']:
                self.swap_mutation(solution['activity_list'])
            if random.random() < self.config['mutation_rate']:
                self.swap_mutation(solution['resource_priority'])
        return offspring

    def swap_mutation(self, ordering):
        if len(ordering) < 2:
            return
        i, j = random.sample(range(len(ordering)), 2)
        ordering[i], ordering[j] = ordering[j], ordering[i]

    def decode_schedule(self, solution):
        """Décode un chromosome en un calendrier réalisable."""
        chrom = solution
        activities = self.instance['activities']
        resource_states = {rid: 0 for rid in self.resource_ids}
        finished = set()
        schedule = []
        activity_predecessors = {
            aid: set(activities[aid].get('predecessors', [])) for aid in self.activity_ids
        }

        # Process activities in priority order as specified in chromosome
        iteration = 0
        max_iterations = len(self.activity_ids) * 100
        
        while len(finished) < len(self.activity_ids) and iteration < max_iterations:
            iteration += 1
            
            # Find all activities that are ready (all predecessors done)
            ready_activities = []
            for aid in self.activity_ids:
                if aid not in finished:
                    # Check if all predecessors are finished
                    if activity_predecessors[aid].issubset(finished):
                        ready_activities.append(aid)
            
            if not ready_activities:
                # No more activities can be scheduled
                break
            
            # Sort ready activities by priority from chromosome
            priority_list = chrom['activity_list']
            sorted_ready = sorted(ready_activities, key=lambda x: priority_list.index(x) if x in priority_list else len(priority_list))
            
            # Try to schedule the first ready activity
            scheduled = False
            for activity_id in sorted_ready:
                activity = activities[activity_id]
                
                # Find the earliest time this activity can start
                start_time = max(resource_states.values(), default=0)
                
                # Try to assign resources
                assigned_resources = self.assign_resources(activity, resource_states, start_time, chrom['resource_priority'])
                
                if assigned_resources:
                    # Successfully assigned
                    duration = activity.get('duration', 1)
                    finish_time = start_time + duration
                    schedule.append({
                        'activity': activity_id,
                        'start': start_time,
                        'finish': finish_time,
                        'resources': assigned_resources,
                    })
                    for rid in assigned_resources:
                        resource_states[rid] = finish_time
                    finished.add(activity_id)
                    scheduled = True
                    break
            
            if not scheduled:
                # Could not schedule any ready activity - likely resource constraint
                break

        return sorted(schedule, key=lambda item: item['start'])

    def _resource_available_at(self, _, resource_states, resource_ids):
        return min(resource_states[rid] for rid in resource_ids)

    def assign_resources(self, activity, resource_states, start_time, priority_order):
        requirements = activity.get('requirements', [])
        available = [rid for rid, free_at in resource_states.items() if free_at <= start_time]
        assigned = []
        resources = {res['id']: res for res in self.instance['resources']}

        # If activity has no requirements, it doesn't need resources
        if not requirements:
            return available[:1] if available else []

        for req in requirements:
            skill = req['skill']
            level = req.get('level', 1)
            amount = req.get('amount', 1)
            selected = []
            for rid in priority_order:
                if rid not in available or rid in assigned:
                    continue
                resource = resources[rid]
                resource_level = resource.get('skills', {}).get(skill)
                if resource_level is None:
                    continue
                if self.config['problem'] == 'TLR' and resource_level != level:
                    continue
                if self.config['problem'] == 'RLF' and resource_level < level:
                    continue
                selected.append(rid)
                if len(selected) == amount:
                    break
            if len(selected) < amount:
                return []
            assigned.extend(selected)
        return assigned

    def compute_fitness(self, schedule):
        problem = self.config['problem']
        if not schedule:
            return float('inf')

        if problem in {'TLR', 'RLF', 'VAD'}:
            return compute_makespan(schedule)
        if problem == 'CRS':
            return compute_total_cost(schedule, self.instance)
        if problem == 'HRU':
            return compute_total_usage(schedule, self.instance)
        if problem == 'QRP':
            return compute_total_rework(schedule, self.instance)
        return compute_makespan(schedule)

    def local_search_population(self, offspring):
        improved = []
        for solution in offspring:
            improved_solution = apply_variant_local_search(solution, self.instance, self.config)
            improved.append(improved_solution)
        return improved

    def replace_population(self, current, candidate):
        combined = current + candidate
        combined = sorted(combined, key=lambda sol: sol['fitness'])
        return combined[: self.config['population_size']]
