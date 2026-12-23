"""Connected paths and a single prerequisite-aware study order."""
from .curriculum import LESSONS, PYTHON_IDS
from .expanded_curriculum import CHAPTERS


def chapter(id, name, topics):
    return dict(id=id, name=name, description=', '.join(topics), topics=topics)


def path(id, name, question, icon, color, description, starters=()):
    return dict(id=id, name=name, question=question, icon=icon, color=color,
                description=description, chapters=[*starters, *[
                    chapter(key, label, topics) for key, (owner, label, topics) in CHAPTERS.items()
                    if owner == id]])


PATHS = [
    path('coding', 'Coding', 'How do I make something work?', 'code', 'sage',
         'Python, problem-solving, interview algorithms, SQL and software projects.',
         [chapter('python', 'The Python Patch', ['Python foundations', 'First project'])]),
    path('systems', 'Computer Systems', 'What happens underneath my code?', 'cpu', 'gold',
         'Learn Linux, operating systems, memory, concurrency, networking and infrastructure.',
         [chapter('computer-foundations', 'Inside the Computer', ['CPU', 'Memory', 'Storage', 'Processes'])]),
    path('design', 'System Design', 'How do the parts work well together?', 'network', 'blue',
         'Design reliable applications, databases, distributed systems and ML services.',
         [chapter('design-foundations', 'Designing Something Small', ['Requirements', 'Responsibilities'])]),
    path('ai', 'AI / ML & Data', 'How can data help us make decisions?', 'brain', 'sage',
         'Maths, data analysis, ML, deep learning, LLMs, production AI and interviews.'),
]


def build_plan(completed, due):
    paths = []
    for definition in PATHS:
        chapters = []
        for entry in definition['chapters']:
            items = [item for item in LESSONS if item['chapter'] == entry['id']]
            ids = {item['id'] for item in items}
            available = [item for item in items if set(item['prerequisites']) <= completed]
            missing = sorted({id for item in items for id in item['prerequisites']
                              if id not in completed and id not in ids})
            chapters.append({**entry, 'lesson_ids': [item['id'] for item in items],
                             'completed': len(ids & completed), 'total': len(items),
                             'status': 'planned' if not items else 'available' if available else 'needs-foundation',
                             'prerequisites': missing})
        playable = [item for item in LESSONS if item['path'] == definition['id']]
        paths.append({**definition, 'chapters': chapters,
                      'completed': sum(item['id'] in completed for item in playable), 'total': len(playable),
                      'available': any(ch['status'] == 'available' for ch in chapters)})

    # Both web and exported mobile catalog use this exact ordered list.
    next_item = next((item for item in LESSONS if item['id'] not in completed
                      and set(item['prerequisites']) <= completed), None)
    reason = (f"Your next step in {next(p['name'] for p in PATHS if p['id'] == next_item['path'])}. "
              f"{next_item['concept']} builds on ideas you already know." if next_item
              else 'You have completed the available curriculum. Try a review or revisit a project.')
    review_id = next((item['id'] for item in LESSONS if item['id'] in due), None)
    ai_path = paths[-1]
    ai = dict(id='ai', name=ai_path['name'], description=ai_path['description'], status='available',
              readiness=[
                  {'label': 'Python foundations & a working project', 'met': set(PYTHON_IDS) <= completed, 'path': 'coding'},
                  {'label': 'Data handling & SQL', 'met': {'sql-join', 'data-cleaning'} <= completed, 'path': 'coding'},
                  {'label': 'Probability, statistics & linear algebra foundations', 'met': {'probability', 'statistics', 'matrix'} <= completed, 'path': 'ai'}],
              chapters=[{'name': c['name'], 'topics': ', '.join(c['topics'])} for c in ai_path['chapters']],
              note='AI courses unlock when their own prerequisites are complete. Continue learning to move between all paths.')
    return {'paths': paths, 'specialization': ai,
            'today': {'next_lesson': next_item['id'] if next_item else None, 'reason': reason,
                      'review_lesson': review_id,
                      'project_lesson': 'garden' if set(PYTHON_IDS[:-1]) <= completed and 'garden' not in completed else None}}
