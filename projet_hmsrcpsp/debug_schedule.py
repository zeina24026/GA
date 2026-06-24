from msrcp_parser import parse_msrcp
from genetic_algorithm import GeneticAlgorithm
from config import get_config
import random

# Load instance
instance = parse_msrcp('instances/MSLIB4/MSLIB_Set4_1.msrcp')

print("Instance loaded:")
print(f"  Activities: {len(instance['activities'])}")
print(f"  Resources: {len(instance['resources'])}")
print(f"  Skills: {instance['skills']}")

# List activities with requirements
print("\n=== Activities with Requirements ===")
for act_id in sorted(instance['activities'].keys(), key=lambda x: int(x)):
    act = instance['activities'][act_id]
    reqs = act.get('requirements', [])
    preds = act.get('predecessors', [])
    print(f"Activity {act_id}: duration={act.get('duration')}, preds={preds}, reqs={reqs}")

# List resources with skills
print("\n=== Resources with Skills ===")
for res in instance['resources']:
    print(f"{res['id']}: skills={res.get('skills', {})}")

# Try to schedule manually
print("\n=== Test Schedule Decoding ===")
config = get_config('TLR')
ga = GeneticAlgorithm(instance, config)

# Create a simple chromosome
chromosome = {
    'activity_list': list(instance['activities'].keys()),
    'resource_priority': [res['id'] for res in instance['resources']],
}

# Try to decode
schedule = ga.decode_schedule(chromosome)
print(f"\nScheduled {len(schedule)} activities:")
for item in schedule:
    print(f"  Activity {item['activity']}: start={item['start']}, finish={item['finish']}, resources={item['resources']}")

# Find unscheduled
scheduled_acts = set(item['activity'] for item in schedule)
all_acts = set(instance['activities'].keys())
unscheduled = all_acts - scheduled_acts
print(f"\nUnscheduled activities: {unscheduled}")

if unscheduled:
    for act_id in sorted(unscheduled):
        act = instance['activities'][act_id]
        print(f"\nActivity {act_id}:")
        print(f"  Duration: {act.get('duration')}")
        print(f"  Predecessors: {act.get('predecessors')}")
        print(f"  Requirements: {act.get('requirements')}")
        
        # Check if predecessors are scheduled
        preds = act.get('predecessors', [])
        print(f"  All predecessors scheduled? {all(str(p) in scheduled_acts for p in preds)}")
