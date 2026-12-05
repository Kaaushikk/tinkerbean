"""Connected paths and recommendations, based on demonstrated completion, not XP."""
from .curriculum import LESSONS, PYTHON_IDS

PATHS = [
    dict(id="coding", name="Coding", question="How do I make something work?", icon="code", color="sage",
         description="Write Python, untangle problems, and build useful little things.",
         chapters=[
             dict(id="python", name="The Python Patch", description="Your first ten steps, ending with a pocket garden.", topics=["Python foundations", "Debugging", "First project"]),
             dict(id="coding-practice", name="The Thinking Grove", description="Break down problems, test your ideas, and use Git.", topics=["Problem-solving", "Testing", "Git"]),
             dict(id="algorithms", name="The Puzzle Woods", description="Choose data structures and reason about algorithms.", topics=["Data structures", "Algorithms", "Complexity"]),
             dict(id="building-apps", name="The Maker’s Workshop", description="Build a small API-backed application with persistent data.", topics=["APIs", "SQL", "Projects"]),
         ]),
    dict(id="systems", name="Computer Systems", question="What happens underneath my code?", icon="cpu", color="gold",
         description="Get to know the computer, then explore operating systems and networks.",
         chapters=[
             dict(id="computer-foundations", name="Inside the Computer", description="Meet the CPU, RAM, storage, and running processes.", topics=["CPU & memory", "Storage", "Processes"]),
             dict(id="linux-os", name="At Home in the OS", description="Use a terminal and understand files, permissions, and processes.", topics=["Linux", "Files", "Operating systems"]),
             dict(id="memory-concurrency", name="Working Together", description="Explore memory, scheduling, threads, and coordination.", topics=["Memory", "Scheduling", "Concurrency"]),
             dict(id="networks-data", name="Connected Computers", description="Follow network requests and learn how databases store and retrieve data.", topics=["Networking", "HTTP", "Databases"]),
         ]),
    dict(id="design", name="System Design", question="How do the parts work well together?", icon="network", color="blue",
         description="Start with a user’s need. Give each part a job. Grow the design with evidence.",
         chapters=[
             dict(id="design-foundations", name="Designing Something Small", description="Plan a habit tracker: requirements, responsibilities, and trade-offs.", topics=["Requirements", "App diagrams", "Reasoning"]),
             dict(id="design-data", name="A Place for Every Record", description="Design APIs and data models for applications you understand.", topics=["API design", "Data modeling", "Security"]),
             dict(id="reliability", name="When Things Get Busy", description="Explore caching, queues, failure recovery, and measurement.", topics=["Caching", "Queues", "Reliability"]),
             dict(id="distributed", name="Across Many Computers", description="Reason about replication, consistency, and distributed trade-offs.", topics=["Scaling", "Replication", "Consistency"]),
         ]),
]


def build_plan(completed, due):
    paths = []
    for path in PATHS:
        chapters = []
        for chapter in path["chapters"]:
            items = [item for item in LESSONS if item["chapter"] == chapter["id"]]
            available = [item for item in items if all(id in completed for id in item["prerequisites"])]
            missing = sorted({id for item in items for id in item["prerequisites"] if id not in completed and id not in {x["id"] for x in items}})
            chapters.append({**chapter, "lesson_ids": [item["id"] for item in items], "completed": sum(item["id"] in completed for item in items),
                             "total": len(items), "status": "planned" if not items else "available" if available else "needs-foundation",
                             "prerequisites": missing})
        playable = [item for item in LESSONS if item["path"] == path["id"]]
        paths.append({**path, "chapters": chapters, "completed": sum(item["id"] in completed for item in playable),
                      "total": len(playable), "available": any(ch["status"] == "available" for ch in chapters)})

    # Rebalance with a little systems understanding after the first Python greeting.
    next_coding = next((item for item in LESSONS if item["path"] == "coding" and item["id"] not in completed and all(id in completed for id in item["prerequisites"])), None)
    if "hello" not in completed:
        next_id, reason = "hello", "Start with one working line of Python. No experience needed."
    elif "computer-parts" not in completed:
        next_id, reason = "computer-parts", "You’ve written a program. Meet the parts that make it run."
    elif "variables" not in completed:
        next_id, reason = "variables", "Give a value a name, then use it in your next little program."
    elif "program-process" not in completed:
        next_id, reason = "program-process", "Connect your code to what the operating system does when it runs."
    elif "design-needs" not in completed:
        next_id, reason = "design-needs", "Try a gentle design activity using the computer basics you know."
    elif next_coding:
        next_id, reason = next_coding["id"], "Keep building your Python foundation, one idea at a time."
    elif "design-roles" not in completed:
        next_id, reason = "design-roles", "Bring the pieces together in a small application design."
    else:
        next_id, reason = None, "You’ve completed the playable starter chapters. Revisit an idea or explore what comes next."
    review_id = next((item["id"] for item in LESSONS if item["id"] in due), None)
    project_ready = all(id in completed for id in PYTHON_IDS[:-1])
    ai = dict(id="ai", name="AI / ML", description="Your specialization: from working with data to building and evaluating intelligent applications.",
              status="planned", readiness=[
                  {"label": "Python foundations & a working project", "met": all(id in completed for id in PYTHON_IDS), "path": "coding"},
                  {"label": "Data handling & SQL", "met": False, "path": "coding"},
                  {"label": "Probability, statistics & linear algebra foundations", "met": False, "path": None}],
              chapters=[{"name": "Data & Maths for ML", "topics": "NumPy, pandas, SQL, probability, statistics, linear algebra, calculus essentials"},
                        {"name": "Machine Learning", "topics": "scikit-learn, baselines, evaluation, leakage, end-to-end projects"},
                        {"name": "Deep Learning", "topics": "PyTorch, neural networks, embeddings, attention"},
                        {"name": "AI Engineering", "topics": "LLMs, RAG, evaluation, serving, deployment, portfolio"}],
              note="You won’t need to finish every Computer Systems or System Design chapter before starting AI/ML. Its own prerequisites guide readiness.")
    return {"paths": paths, "specialization": ai,
            "today": {"next_lesson": next_id, "reason": reason, "review_lesson": review_id,
                      "project_lesson": "garden" if project_ready and "garden" not in completed else None}}
