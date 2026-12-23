"""Versioned, reviewed lessons. Answers and test cases never come from the client."""
from copy import deepcopy

WORLDS = [
    {"id": "python", "name": "The Python Patch", "subtitle": "Plant your first lines of code", "icon": "sprout", "color": "sage", "available": True},
    {"id": "logic", "name": "The Thinking Grove", "subtitle": "Logic & problem-solving", "icon": "lightbulb", "color": "gold", "available": False},
    {"id": "algorithms", "name": "The Puzzle Woods", "subtitle": "Data structures & algorithms", "icon": "puzzle", "color": "rose", "available": False},
    {"id": "data", "name": "The Data Garden", "subtitle": "Data, SQL & mathematics", "icon": "chart", "color": "blue", "available": False},
    {"id": "ml", "name": "The Learning Lab", "subtitle": "Machine learning", "icon": "flask", "color": "sage", "available": False},
    {"id": "deep", "name": "The Neural Orchard", "subtitle": "Deep learning & PyTorch", "icon": "brain", "color": "rose", "available": False},
    {"id": "career", "name": "The Maker’s Meadow", "subtitle": "AI engineering & your portfolio", "icon": "rocket", "color": "gold", "available": False},
]


def lesson(id, title, subtitle, concept, explanation, example, prediction, options, answer, task, starter, hints, tests, required=(), xp=25):
    return dict(id=id, title=title, subtitle=subtitle, concept=concept, explanation=explanation, example=example,
                prediction=prediction, options=options, answer=answer, task=task, starter=starter,
                hints=hints, tests=tests, required=list(required), xp=xp, minutes=5, world="python")


LESSONS = [
    lesson("hello", "A little hello", "Your very first Python program", "Printing",
           "A program is a set of instructions for a computer. In Python, print() is how you ask the computer to show a message. Put your message inside quotation marks, and put those inside the parentheses. The quotation marks tell Python these words are text.",
           'print("Hello, garden!")', "What will this program show?", ["Hello, garden!", 'print("Hello, garden!")', "Nothing yet"], 0,
           'Say hello to your new companion. Write a program that prints exactly: Hello, Bean!', '# Your first little program goes here\n',
           ["You can use print() to show a message.", "Your message needs quotation marks inside the parentheses.", 'Start with print("...") and replace the dots with Hello, Bean!'],
           [{"input": "", "expected": "Hello, Bean!"}], ["Call"]),
    lesson("variables", "A place for things", "Give a value a name", "Variables",
           "A variable gives a name to a value so you can use it later. The equals sign stores the value on its right under the name on its left. When you print a variable, leave its name outside quotation marks: Python will look up the value for you.",
           'plant = "sunflower"\nprint(plant)', "What will this program show?", ["plant", "sunflower", "A blank line"], 1,
           'Create a variable named friend with the text Bean. Then print friend.', '# Give your friend a name\n',
           ['Store text with name = "text".', 'The variable should be called friend.', 'After the assignment, use print(friend).'],
           [{"input": "", "expected": "Bean"}], ["Assign"]),
    lesson("numbers", "Counting seedlings", "Let Python do the arithmetic", "Numbers & arithmetic",
           "Python can work with numbers as well as text. Numbers do not need quotation marks. Use + to add, - to subtract, and * to multiply. You can store the result in a variable and print it.",
           "pots = 3\nseeds_per_pot = 2\nprint(pots * seeds_per_pot)", "How many seeds will Python print?", ["32", "5", "6"], 2,
           'You have 4 pots with 3 seeds each. Use variables and multiplication to print the total. You can print just the number or add the label "seeds =".', '# How many seeds altogether?\n',
           ["Multiply the number of pots by the seeds per pot.", "Python uses * for multiplication.", "You can store the result in a variable called seeds and print it, or print the product directly."],
           [{"input": "", "expected": "12", "output_label": "seeds"}], ["Mult", "Assign"]),
    lesson("strings", "Words that belong together", "Join two pieces of text", "Strings",
           "Programmers call a piece of text a string. The + sign joins two strings together. Python does not add spaces for you: include a space inside your text wherever you need one.",
           'name = "Fern"\nprint("Hello, " + name)', "What does the program show?", ["Hello,Fern", "Hello, Fern", "Hello, name"], 1,
           'Store Bean in a variable called name. Join "Good morning, " with name and print the result: Good morning, Bean', '# A warm greeting\n',
           ["Use quotation marks for text, but not around a variable name.", "Use + to join the greeting and name.", 'Remember the space after the comma in "Good morning, ".'],
           [{"input": "", "expected": "Good morning, Bean"}], ["Add", "Assign"]),
    lesson("input", "What’s your name?", "Let someone talk to your program", "User input",
           "input() waits for someone to type a line of text, then gives that text back to your program. Store it in a variable to use it later. Here our exercise console supplies the input for you. Use input() without a prompt so your output contains just the greeting.",
           'name = input()\nprint("Hi, " + name)', 'If someone types Ada, what is printed?', ["Hi, Ada", "Hi, name", "Ada"], 0,
           'Read a name with input(), then print Hello, followed by a space and that name. It should work for any name.', '# Read a name, then greet them\n',
           ["Store the result of input() in a variable.", 'Join "Hello, " to the name.', "Try it with Ada first, but don't put Ada directly in your program."],
           [{"input": "Ada\n", "expected": "Hello, Ada"}, {"input": "Fern\n", "expected": "Hello, Fern"}, {"input": "Sam\n", "expected": "Hello, Sam"}], ["Call"]),
    lesson("choices", "A fork in the path", "Make a choice with if and else", "Conditionals",
           'An if statement runs some code only when a condition is true. == asks whether two values are equal. A colon starts the block, and four spaces at the beginning of the next line show which instructions belong to it. else handles the other case.',
           'weather = "rain"\nif weather == "rain":\n    print("Take an umbrella")\nelse:\n    print("Enjoy the sunshine")', "Which message appears?", ["Enjoy the sunshine", "Both messages", "Take an umbrella"], 2,
           'Read the weather with input(). If it is exactly rain, print Watered! Otherwise, print Time to water!', '# Is the garden getting rain?\n',
           ['Compare the input with "rain" using ==.', "Use if and else, with a colon after each condition or else.", "Indent the print inside each block by four spaces."],
           [{"input": "rain\n", "expected": "Watered!"}, {"input": "sun\n", "expected": "Time to water!"}], ["If"]),
    lesson("loops", "A little repetition", "Repeat an instruction with a loop", "Loops",
           "A for loop repeats its indented instructions. range(3) gives the numbers 0, 1, and 2: the ending number is not included. You can use a loop to repeat the same message or do something different with each number.",
           'for number in range(3):\n    print("Grow!")', "How many times is Grow! printed?", ["2", "3", "4"], 1,
           'Use a for loop to print Grow, Bean! on three separate lines.', '# A little encouragement, three times\n',
           ["A for loop can repeat your print instruction.", "Use range(3) to repeat three times.", "The print instruction belongs on an indented line after the for line."],
           [{"input": "", "expected": "Grow, Bean!\nGrow, Bean!\nGrow, Bean!"}], ["For"]),
    lesson("lists", "A basket of ideas", "Keep several values together", "Lists",
           'A list holds several values in order. Put them inside square brackets, separated by commas. Python counts list positions starting at zero: basket[0] is the first item, and basket[1] is the second. You can loop through a list to use each item.',
           'basket = ["apple", "pear", "plum"]\nprint(basket[1])', "Which fruit appears?", ["apple", "pear", "plum"], 1,
           'Make a list containing basil, mint, and thyme in that order. Use a for loop to print each herb on its own line.', '# Three herbs for the kitchen\n',
           ["A list looks like [\"first\", \"second\"].", "Store the list in a variable, then loop over that variable.", "Print the current herb inside the loop."],
           [{"input": "", "expected": "basil\nmint\nthyme"}], ["List", "For"]),
    lesson("functions", "A recipe to keep", "Reuse your own instructions", "Functions",
           "A function groups instructions under a name. Define one with def, then call it by writing its name followed by parentheses. A parameter is a name for a value you pass in. The function's indented lines use that value.",
           'def greet(name):\n    print("Hi, " + name)\n\ngreet("Fern")', "What happens when greet is called?", ["It prints Hi, Fern", "It prints name", "It defines a variable called Hi"], 0,
           'Define a function called greet with a name parameter. It should print Hello, followed by a space and the name. Read a name with input() and call greet with it.', '# Your very own greeting recipe\n',
           ["Start your function with def greet(name):", 'Inside the function, print "Hello, " joined with name.', "Outside the function, call it with the text returned by input()."],
           [{"input": "Ada\n", "expected": "Hello, Ada"}, {"input": "Bean\n", "expected": "Hello, Bean"}], ["FunctionDef"], 35),
    lesson("garden", "Your pocket garden", "Build your first tiny project", "First project",
           'Let’s put your skills together. Programs become useful when they accept different input and choose an appropriate response. You already know how to read text, compare it, and print a message. A small working program is a real beginning.',
           'plant = input()\nprint("Today we’re growing " + plant)', "Which skill lets a program respond to different people?", ["Always printing the same answer", "Reading input and making choices", "Adding more quotation marks"], 1,
           'Build a plant-care helper. Read a plant name, then read the weather on a second line. For rain, print "Your PLANT is watered!" For anything else, print "Time to water your PLANT!" Replace PLANT with the name entered.', '# Your pocket garden starts here\n',
           ["Call input() twice: once for the plant, once for the weather.", 'Use if weather == "rain": to choose the message.', 'Join the plant name between the two parts of each message. Test with basil and rain.'],
           [{"input": "basil\nrain\n", "expected": "Your basil is watered!"}, {"input": "mint\nsun\n", "expected": "Time to water your mint!"}, {"input": "rose\nrain\n", "expected": "Your rose is watered!"}], ["If"], 60),
]
# Stable IDs preserve the learner's existing Python progress and drafts.
for index, item in enumerate(LESSONS):
    item.update(kind="code", path="coding", chapter="python", chapter_name="The Python Patch",
                prerequisites=[] if index == 0 else [LESSONS[index - 1]["id"]])


def activity(id, title, subtitle, concept, explanation, example, prediction, options, answer,
             task, rows, choices, solution, feedback, hints, path, chapter, prerequisites, reflection=False):
    return dict(id=id, title=title, subtitle=subtitle, concept=concept, explanation=explanation,
                example=example, prediction=prediction, options=options, answer=answer, task=task,
                starter="", sample_input="", expected_output="", tests=[], required=[],
                kind="activity", path=path, chapter=chapter,
                chapter_name="Inside the Computer" if path == "systems" else "Designing Something Small",
                prerequisites=prerequisites, xp=20, minutes=5, world=chapter,
                activity={"rows": rows, "choices": choices, "solution": solution,
                          "feedback": feedback, "reflection": reflection}, hints=hints)


LESSONS += [
    activity("computer-parts", "Meet your computer", "Three parts, three different jobs", "CPU, memory & storage",
        "A computer has parts with different jobs. The CPU follows instructions and performs calculations. RAM is temporary working memory for programs that are running; its contents are lost when power is turned off. Storage, such as an SSD, keeps saved files when the computer is off. An app can keep a working copy in RAM and save a lasting copy to storage.",
        "A recipe on a shelf → storage\nThe recipe open on the counter → RAM\nThe cook following the recipe → CPU",
        "You turn off your computer. Where should a saved photo still be?",
        ["Only in RAM", "On storage, such as an SSD", "Inside the CPU"], 1,
        "Match each job to the part best suited for it. Think about what needs to last and what needs to happen right now.",
        ["Keep a saved photo after power is turned off", "Hold a program’s temporary working values", "Carry out an addition instruction"],
        ["CPU", "RAM", "Storage"], [2, 1, 0],
        "Storage keeps saved files, RAM holds working values while powered, and the CPU executes instructions. A real program usually uses all three.",
        ["Ask whether the information must survive the computer turning off.", "RAM is a workspace. The CPU does the calculating."],
        "systems", "computer-foundations", []),
    activity("program-process", "A program wakes up", "From a saved file to a running process", "Programs & processes",
        "A program is a set of instructions. A process is a running instance of a program, with its own operating-system-managed resources. The operating system (OS) coordinates processes, memory, and devices. For this simplified example, opening an app creates a process, the OS makes code and working memory available, and the CPU executes its instructions. Real computers can load more code as needed.",
        "Saved app = instructions ready to use\nRunning process = those instructions in action\nTwo running instances can use the same saved program",
        "You open two independent instances of the same app. What can exist?",
        ["One saved program and two processes", "Two CPUs must be installed", "The saved program disappears"], 0,
        "Put this simplified app launch in order. Choose the first, second, third, and fourth step.",
        ["First step", "Second step", "Third step", "Fourth step"],
        ["The CPU executes the app’s instructions", "You ask the OS to open the saved app", "The OS creates a process", "The OS makes code and working memory available"],
        [1, 2, 3, 0],
        "You request a launch, the OS creates the process and prepares its memory, then the CPU executes instructions. The OS continues coordinating it with other processes.",
        ["Start with the action you take before any new process exists.", "The CPU needs an active process and available memory before it can do this work."],
        "systems", "computer-foundations", ["computer-parts"]),
    activity("design-needs", "Start with the need", "Decide what a tiny app must do", "Requirements & trade-offs",
        "System design starts with what people need. A functional requirement describes a behavior: for example, marking a habit complete. A quality requirement describes how well the system behaves: for example, showing a response within a target time. A constraint limits our choices, such as using one existing computer. Specific requirements help us judge a design instead of adding tools without a reason.",
        "Project: a personal habit tracker\nBehavior: record a completed habit\nQuality: keep saved habits across restarts\nConstraint: run on one existing laptop",
        "Which is a useful first question when designing the tracker?",
        ["How many servers can we add?", "Which database has the nicest logo?", "What must the tracker do for its user?"], 2,
        "Sort these three statements, then write a short explanation of why saving matters for this tracker. Your explanation is saved for reflection; it is not automatically judged for correctness.",
        ["Mark today’s walk as complete", "Keep saved entries after the app restarts", "Run on the laptop the learner already owns"],
        ["Functional requirement", "Quality requirement", "Constraint"], [0, 1, 2],
        "Recording completion is a behavior. Preserving saved entries describes a reliability property. The existing laptop is a constraint. Compare your own explanation with those distinctions.",
        ["Separate what the user can do from how reliably it should work.", "A constraint limits the resources or choices available."],
        "design", "design-foundations", ["hello", "computer-parts"], True),
    activity("design-roles", "Give each part a job", "Sketch a small application", "Interface, API & database",
        "A small web app can have three useful roles. The interface shows information and accepts clicks. An API is a set of agreed requests between programs; backend code handling those requests checks data and applies rules. A database stores structured records. These roles can all run on one computer. Splitting responsibilities does not require a separate machine for each part.",
        "Interface → backend API → database\nShow and collect → check and coordinate → store records\nA result travels back to the interface",
        "Does giving these parts separate jobs require three computers?",
        ["Yes, always", "No, the parts can share one computer", "Only if Python is used"], 1,
        "Assign responsibilities for your habit tracker. Then explain why the interface alone should not be the only place checking a submitted date. Use the reference explanation to review your thinking.",
        ["Show a button to mark a habit complete", "Check a submitted date before accepting a record", "Store the accepted habit-completion record"],
        ["Interface", "Backend API", "Database"], [0, 1, 2],
        "The interface offers controls, backend logic validates requests, and the database stores records. Interface checks help users, but backend validation is needed because requests can arrive without using that interface. Database constraints can provide another layer of protection.",
        ["Ask which part interacts directly with the person, which checks the request, and which stores it.", "A request can be sent by another program as well as by your interface."],
        "design", "design-foundations", ["design-needs"], True),
]

# The catalog order is the single recommendation order for both clients.
# Preserve all original IDs and prerequisites so existing learning records work.
from .expanded_curriculum import expanded_lessons

starter_order = ["hello", "computer-parts", "variables", "program-process",
                 "design-needs", "numbers", "strings", "input", "design-roles",
                 "choices", "loops", "lists", "functions", "garden"]
starters = {item["id"]: item for item in LESSONS}
starter_traces = {
    "hello": ["Python reads print", "Text inside quotes is Hello, garden!", "Output: Hello, garden!"],
    "variables": ["plant = sunflower", "Look up plant", "Output: sunflower"],
    "numbers": ["pots = 3; seeds_per_pot = 2", "Multiply 3 × 2", "Output: 6"],
    "strings": ["name = Fern", "Join Hello, and Fern", "Output: Hello, Fern"],
    "input": ["Person types Ada", "input() returns Ada", "name = Ada", "Output: Hi, Ada"],
    "choices": ["Read the weather", "Compare it with rain", "Choose exactly one branch", "Print that branch’s message"],
    "loops": ["number = 0 → Grow!", "number = 1 → Grow!", "number = 2 → Grow!", "Range ends; stop"],
    "lists": ["basket[0] = apple", "basket[1] = pear", "basket[2] = plum", "Read position 1 → pear"],
    "functions": ["Call greet(Fern)", "Inside greet, name = Fern", "Print Hi, Fern", "Return to caller"],
    "garden": ["Read plant name", "Read weather", "Compare weather to rain", "Choose matching plant-care message"],
    "computer-parts": ["Storage holds a saved file", "RAM holds working values", "CPU follows instructions"],
    "program-process": ["Request app launch", "OS prepares a process", "Memory made available", "CPU executes the instructions"],
    "design-needs": ["Ask what users need", "Choose the required behavior", "Choose quality requirements", "Identify constraints"],
    "design-roles": ["Interface collects request", "Backend checks rules", "Database stores the record", "Response returns to interface"],
}
for item in starters.values():
    item["visual"] = starter_traces[item["id"]]
    item["walkthrough"] = item["hints"]

LESSONS = [starters[id] for id in starter_order] + expanded_lessons(lesson, activity)

BY_ID = {item["id"]: item for item in LESSONS}
PYTHON_IDS = [item["id"] for item in LESSONS if item["chapter"] == "python"]


def public_lesson(item):
    result = deepcopy(item)
    for field in ("answer", "tests", "required"):
        result.pop(field)
    if item["kind"] == "code":
        result["sample_input"] = item["tests"][0]["input"]
        result["expected_output"] = item["tests"][0]["expected"]
    else:
        result["activity"].pop("solution")
        result["activity"].pop("feedback")
    return result
