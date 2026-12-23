"""Original, hands-on lessons for the shared Tinkerbean learning sequence.

The order is the recommended study order. Prerequisites remain independent of
that order so learners can also choose unlocked topics themselves.
"""

CHAPTERS = {
    'python-next': ('coding', 'More Python', ['Types, collections, files, objects']),
    'coding-practice': ('coding', 'The Thinking Grove', ['Recursion, testing, Git, debugging']),
    'algorithms': ('coding', 'The Puzzle Woods', ['DSA and interview patterns']),
    'advanced-dsa': ('coding', 'The Challenge Trail', ['Graphs, heaps, DP, advanced patterns']),
    'building-apps': ('coding', 'The Maker’s Workshop', ['APIs, testing, deployment, projects']),
    'sql': ('coding', 'The Data Garden', ['SQL, analysis and data pipelines']),
    'linux-os': ('systems', 'At Home in the OS', ['Linux, files, processes and permissions']),
    'memory-concurrency': ('systems', 'Working Together', ['Memory, scheduling, concurrency']),
    'networks-data': ('systems', 'Connected Computers', ['Networks, HTTP, infrastructure']),
    'design-data': ('design', 'A Place for Every Record', ['APIs, data modeling, security']),
    'reliability': ('design', 'When Things Get Busy', ['Caching, queues, reliability']),
    'distributed': ('design', 'Across Many Computers', ['Scaling and distributed systems']),
    'design-cases': ('design', 'The Design Studio', ['Classic and ML interview case studies']),
    'math-data': ('ai', 'Data and Maths for ML', ['Vectors, statistics, NumPy, pandas']),
    'ml': ('ai', 'The Learning Lab', ['Classical ML and evaluation']),
    'deep': ('ai', 'The Neural Orchard', ['Neural networks, PyTorch, transformers']),
    'ai-engineering': ('ai', 'The AI Workshop', ['LLMs, RAG, agents and serving']),
    'career': ('ai', 'The Portfolio Meadow', ['Production ML and interview practice']),
}


def expanded_lessons(lesson, activity):
    items = []

    def finish(item, chapter, requires, trace, walkthrough, minutes):
        path, name, _ = CHAPTERS[chapter]
        item.update(path=path, chapter=chapter, chapter_name=name, world=chapter,
                    prerequisites=requires.split() if requires else [], minutes=minutes,
                    visual=trace.split(' | '), walkthrough=walkthrough.split(' | '))
        items.append(item)

    def lab(id, chapter, requires, title, why, example, trace, question, options, answer,
            task, starter, cases, walkthrough, required=()):
        steps = walkthrough.split(' | ')
        item = lesson(id, title, 'Practice by writing a little program', title, why, example,
                      question, options.split(' | '), answer, task, starter, steps,
                      [{'input': source, 'expected': output} for source, output in cases], required, 35)
        item['kind'] = 'code'
        finish(item, chapter, requires, trace, walkthrough, 15)

    def match(id, chapter, requires, title, why, trace, question, options, answer,
              scenario, rows, choices, solution, walkthrough, reflection=False):
        path = CHAPTERS[chapter][0]
        steps = walkthrough.split(' | ')
        item = activity(id, title, 'Connect the idea to a real situation', title, why,
                        '\n'.join(trace.split(' | ')), question, options.split(' | '), answer,
                        scenario, rows.split(' | '), choices.split(' | '), solution,
                        ' '.join(steps), steps, path, chapter, requires.split(), reflection)
        finish(item, chapter, requires, trace, walkthrough, 10)

    # Stage 1: reinforce basic Python, introduce the machine and simple data early.
    lab('types', 'python-next', 'garden', 'Kinds of values (data types)',
        'A number can be used in maths. Text is a label. A yes/no value is a boolean. Input from a person arrives as text; changing it to a number is called conversion.',
        'age = int("7")\nprint(age + 1)', 'Input "7" (text) | int("7") → 7 (number) | 7 + 1 → 8',
        'What appears?', '71 | 8 | 7', 1, 'Read an integer and print twice its value.', 'n = int(input())\n# Double n\n', [('4\n','8'),('-3\n','-6')],
        'Read the text with input(). | Convert it with int(). | Multiply by 2 and print.')
    match('binary', 'linux-os', 'computer-parts numbers', 'Counting with switches (binary)',
        'Computers store information using two states, 0 and 1 (bits). Each place in a binary number is worth twice the place to its right. Eight bits form a byte.',
        'Place values: 8, 4, 2, 1 | Bits: 0, 1, 0, 1 | 4 + 1 = 5', 'What is 0011 in ordinary counting?', '2 | 3 | 11', 1,
        'Match each binary number to its decimal value.', '0001 | 0110 | 1000', '8 | 1 | 6', [1,2,0], 'Read the place values from right to left. | Add only the places carrying a 1.')
    lab('dictionaries', 'python-next', 'types lists', 'Labels and values (dictionaries)',
        'Imagine a cupboard with a label on each drawer. A dictionary uses a label (key) to find its stored value quickly. The same key has one current value.',
        'stock = {"mint": 3, "basil": 5}\nprint(stock["mint"])', 'mint → 3 | basil → 5 | look up mint → 3', 'What is printed?', '5 | mint | 3', 2,
        'Read space-separated words. Count the number of occurrences of each word and print the count of the word mint (0 if absent).', 'words = input().split()\ncounts = {}\n', [('mint basil mint\n','2'),('thyme\n','0')], 'Start each unseen word at zero using get. | Add one for each word. | Look up mint with a default of zero.', ('Dict', 'For'))
    match('linux-files', 'linux-os', 'program-process', 'Folders and terminal paths',
        'A file stores information. A folder (directory) groups files. The terminal lets you send commands to the operating system. A full path starts at the root /; a relative path starts where you are.',
        '/ | /home | /home/bean | /home/bean/notes.txt', 'Which command lists entries in the current directory?', 'cd | ls | pwd', 1,
        'Choose the command to perform each action.', 'Show current directory | Enter folder notes | List directory entries', 'ls | pwd | cd notes', [1,2,0], 'pwd reports where you are. | cd changes directory. | ls lists entries.')
    lab('sets-tuples', 'python-next', 'dictionaries', 'Unique things and fixed groups (sets, tuples)',
        'A set remembers each distinct value once, like a guest list without duplicate names. A tuple groups values in a fixed order. Use a set for membership and a tuple for a fixed record.',
        'names = {"Bean", "Fern", "Bean"}\nprint(len(names))', 'Bean enters → {Bean} | Fern enters → {Bean, Fern} | Bean again → {Bean, Fern}', 'How many distinct names?', '3 | 2 | 1', 1,
        'Read a line of space-separated names and print the number of distinct names.', 'names = input().split()\n', [('a b a c\n','3'),('z z z\n','1')], 'Turn the list into a set. | Use len to count its distinct entries.')
    match('permissions', 'linux-os', 'linux-files', 'Who can open a file? (permissions)',
        'A file can allow reading, writing or running. Linux tracks these rights for different people. Giving only the rights a person needs is called least privilege.',
        'Owner: read + write | Group: read | Others: no access', 'Can a group member change this file?', 'Yes | Only if root always | No', 2,
        'Match the needed permission to the action.', 'View a text file | Change its contents | Run a shell script as a program', 'execute | read | write', [1,2,0], 'Read means see contents. | Write means change contents. | Execute permits running a program.')
    lab('while-loops', 'python-next', 'sets-tuples loops', 'Repeat until ready (while loops)',
        'Sometimes we do not know in advance how many steps we need. A while loop repeats while its condition is true. Change the state each time so it can eventually stop.',
        'n = 3\nwhile n > 0:\n    print(n)\n    n -= 1', 'n=3 → print 3 | n=2 → print 2 | n=1 → print 1 | n=0 → stop', 'What stops the loop?', 'n is 0 | n is 2 | Python runs out of numbers', 0,
        'Read a positive integer n and use a while loop to print n, n-1, ..., 1 on separate lines.', 'n = int(input())\n', [('3\n','3\n2\n1'),('1\n','1')], 'Start at the given number. | Repeat while it is positive. | Print it and subtract one.', ('While',))
    match('network-request', 'networks-data', 'design-roles linux-files', 'Sending a request (client and server)',
        'A client asks for information. A server listens and replies. A network carries messages between them; an address identifies a machine and a port identifies a listening service.',
        'Phone → request → server | Server opens data | Server → reply → phone', 'Which side usually asks for a webpage?', 'Server | Client | Database disk', 1,
        'Match each role.', 'Requests a page | Listens for requests | Identifies a service on a host', 'Port | Client | Server', [1,2,0], 'The client starts the request. | The server provides a response. | The port is a number for the service.')
    lab('returns', 'python-next', 'while-loops functions', 'Give a result back (return values)',
        'A function can hand a value back to its caller. Returning a value lets other code reuse it; printing just shows a message. Parameters are the function’s input names.',
        'def double(x):\n    return x * 2\nprint(double(5) + 1)', 'double(5) → 10 | 10 + 1 → 11', 'What is printed?', '10 | 11 | None', 1,
        'Define a function square(n) that returns n*n. Read an integer and print square(n).', 'def square(n):\n    # Return the square\n    pass\n\nprint(square(int(input())))\n', [('5\n','25'),('-2\n','4')], 'Multiply n by itself. | Return the result. | Call your function using the input.', ('Return','FunctionDef'))
    lab('sql-select', 'sql', 'returns design-roles', 'Ask a table (SQL SELECT)',
        'A table stores rows of records. SQL is a language for asking a database questions. SELECT chooses columns; WHERE keeps rows that meet a rule.',
        'SELECT name FROM plants WHERE water = 1;', 'plants: mint 1, fern 0, basil 1 | WHERE water = 1 → mint, basil | SELECT name → mint, basil', 'Which rows does WHERE keep?', 'All rows always | Only rows matching the condition | Only column names', 1,
        'Complete the query to print the plants with water=1 in alphabetical order, one name per line. The table is already created by the starter.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE plants(name TEXT, water INTEGER)")\nfor entry in input().split():\n    name, water = entry.split(":")\n    db.execute("INSERT INTO plants VALUES (?, ?)", (name, int(water)))\nquery = "SELECT name FROM plants" # add condition and order\nfor (name,) in db.execute(query):\n    print(name)\n', [('mint:1 fern:0 basil:1\n','basil\nmint'),('rose:0 thyme:1\n','thyme')], 'Use WHERE water = 1. | Use ORDER BY name. | Iterate over the returned rows.')
    lab('debug-errors', 'coding-practice', 'returns', 'Recover from errors (exceptions)',
        'When Python cannot perform an operation it raises an error (exception). A try/except block lets you recover from a specific error. Catch only errors you know how to handle.',
        'try:\n    print(int("cat"))\nexcept ValueError:\n    print("Try a number")', 'int("cat") → ValueError | except ValueError → matching handler | print Try a number', 'What does the code show?', 'cat | Try a number | 0', 1,
        'Read one line. Print its integer value plus 1, or print Invalid if it cannot be converted.', 'text = input()\n# Try converting text\n', [('12\n','13'),('cat\n','Invalid')], 'Put int(text) inside try. | Catch ValueError. | Print Invalid from the handler.', ('Try',))
    match('data-model', 'design-data', 'sql-select', 'Identify records (keys and relationships)',
        'A record needs a stable ID (primary key). A row can refer to another row by its ID (foreign key). This avoids copying the same user details into every habit entry.',
        'users: id=7, Bean | entries: user_id=7, walk | entry links back to user 7', 'What identifies a user even if their name changes?', 'Display name | Primary key | Row colour', 1,
        'Assign the best role to each field.', 'users.id unique | entries.user_id referring to users | entries.date', 'Attribute | Foreign key | Primary key', [2,1,0], 'A primary key distinguishes rows. | A foreign key references a row. | A date describes the entry.')
    lab('linear-complexity', 'algorithms', 'returns dictionaries', 'Count the work (Big O)',
        'We measure how work grows as input grows (time complexity). Visiting every item once grows roughly in proportion to n, called O(n). Comparing every pair grows roughly as n², called O(n²).',
        'for x in [2, 4, 6]:\n    print(x)', '3 items → 3 visits | 6 items → 6 visits | Nested visits: 6 × 6 = 36', 'A loop visits 100 items once. How many visits?', '10000 | 100 | 1', 1,
        'Read integers separated by spaces. Print the maximum using a single for loop, without max().', 'numbers = list(map(int, input().split()))\nbest = numbers[0]\n', [('1 9 3\n','9'),('-7 -2 -5\n','-2')], 'Keep the best value seen so far. | Compare each number once. | Update only when it is larger.', ('For','If'))
    lab('recursion', 'coding-practice', 'returns linear-complexity', 'A function calls itself (recursion)',
        'A recursive function solves a smaller version of its own problem. Each call waits for the next call (call stack). A stopping case (base case) prevents endless calls.',
        'def count(n):\n    if n == 0: return 0\n    return 1 + count(n - 1)\nprint(count(3))', 'count(3) waits | count(2) waits | count(1) waits | count(0) returns 0 | unwind: 1 → 2 → 3', 'What prevents endless calls?', 'The print | The base case | The function name', 1,
        'Use recursion to sum the integers from 1 to n (nonnegative n). Print the result.', 'def total(n):\n    # Base case, then smaller problem\n    pass\nprint(total(int(input())))\n', [('4\n','10'),('0\n','0')], 'Return 0 when n is 0. | Otherwise return n plus total(n-1). | Each call reduces n.', ('FunctionDef','Return','If'))
    match('memory-stack', 'memory-concurrency', 'recursion binary', 'Working space (stack and heap)',
        'A running function needs a private working space (stack frame). Calls add frames and returns remove them. Objects can live in a separate memory area (heap) and be shared through references.',
        'main frame | count(2) frame above main | count(1) frame above count(2) | return count(1) → pop frame', 'Which frame finishes first here?', 'main | count(2) | count(1)', 2,
        'Match each memory role.', 'Current function locals | Object referenced by several variables | Address-like handle to an object', 'Reference | Stack frame | Heap object', [1,2,0], 'Stack frames follow call order. | Objects can outlive an individual call. | References point to objects.')
    lab('vector-dot', 'math-data', 'linear-complexity', 'Lists of numbers (vectors and dot products)',
        'A vector is an ordered list of numbers, such as the quantities in a basket. Multiplying matching entries and adding them (dot product) can calculate a bill from quantities and prices.',
        'a = [2, 3]\nb = [4, 5]\nprint(sum(x*y for x,y in zip(a,b)))', '2 × 4 = 8 | 3 × 5 = 15 | 8 + 15 = 23', 'What is the dot product?', '23 | 6 | 14', 0,
        'Read two lines of space-separated integers of equal length. Print their dot product.', 'a = list(map(int,input().split()))\nb = list(map(int,input().split()))\n', [('1 2\n3 4\n','11'),('2 -1 3\n0 5 2\n','1')], 'Pair numbers with zip. | Multiply each pair. | Add the products.')

    # Stage 2: reusable DSA patterns and the underlying tools they depend on.
    lab('array-prefix', 'algorithms', 'linear-complexity', 'Remember earlier totals (prefix sums)',
        'Recalculating a sum for every question repeats work. Save a running total at each position (prefix sum). Then a range sum is the difference between two saved totals.',
        'a = [2,3,4]\np = [0,2,5,9]\nprint(p[3]-p[1])', 'a: 2 3 4 | p: 0 2 5 9 | range [1,3): 9 − 2 = 7', 'What does the example print?', '5 | 7 | 9', 1,
        'Read a line of integers and a second line with l and r (zero-based, r excluded). Build prefix totals and print the sum from l to r.', 'a = list(map(int,input().split()))\nl,r = map(int,input().split())\nprefix = [0]\n', [('2 3 4\n1 3\n','7'),('5 -1 3\n0 2\n','4')], 'Start with zero. | Append previous total plus each item. | Subtract prefix[l] from prefix[r].', ('For',))
    lab('two-sum', 'algorithms', 'array-prefix dictionaries', 'Find a pair quickly (hash lookup)',
        'Checking every pair needs quadratic work. Keep a set of numbers already seen. For each new number x, check whether target−x is in that set. This typically takes linear time and extra memory.',
        'seen = {2, 4}\nx = 7\ntarget = 9\nprint(target - x in seen)', 'target 9 | current 7 | need 2 | seen {2,4} → found', 'Does the example find a pair?', 'False | True | 9', 1,
        'Read a list of integers, then a target. Print YES when two distinct positions add to the target, otherwise NO. Use a set.', 'a = list(map(int,input().split()))\ntarget = int(input())\nseen = set()\n', [('2 7 11\n9\n','YES'),('3\n6\n','NO'),('3 3\n6\n','YES')], 'Check target-x before adding x. | Stop if found. | Print NO if the loop ends without a pair.', ('For','If'))
    match('dns-http', 'networks-data', 'network-request', 'Find and reach a web service (DNS, TCP, HTTP)',
        'DNS translates a name into a network address. TCP carries an ordered, reliable stream of bytes. HTTP defines requests and responses. HTTPS protects HTTP using encryption (TLS).',
        'Name → DNS → IP address | TCP/TLS connection | HTTP GET → response', 'Which part finds the IP for a name?', 'HTTP | DNS | TCP', 1,
        'Match the role to the protocol.', 'Resolve a hostname | Deliver an ordered byte stream | Request a page', 'TCP | HTTP | DNS', [2,0,1], 'DNS resolves names. | TCP carries bytes. | HTTP describes requests.')
    lab('sql-group', 'sql', 'sql-select', 'Summarize rows (GROUP BY)',
        'Sometimes we need one total per group instead of individual records. GROUP BY puts records with matching labels together. SUM adds the values in a group; COUNT counts its rows.',
        'SELECT kind, SUM(amount) FROM sales GROUP BY kind;', 'tea: 2, 3 | coffee: 4 | tea total 5 | coffee total 4', 'How many result rows for two kinds?', '5 | 2 | 3', 1,
        'Print each kind and its total in alphabetical order, in the format kind total.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE sales(kind TEXT, amount INT)")\nfor x in input().split():\n    k,v=x.split(":")\n    db.execute("INSERT INTO sales VALUES (?,?)",(k,int(v)))\nquery="SELECT kind, amount FROM sales"\nfor k,v in db.execute(query): print(k,v)\n', [('tea:2 tea:3 coffee:4\n','coffee 4\ntea 5'),('a:1 a:-1 b:9\n','a 0\nb 9')], 'Select kind and SUM(amount). | Group by kind. | Order by kind.')
    lab('two-pointers', 'algorithms', 'two-sum', 'Walk inward (two pointers)',
        'A sorted list gives useful information. Two markers (pointers) at opposite ends can move toward each other. When the sum is too small move left forward; when too big move right backward.',
        'a = [1,3,5,8]\ntarget = 8', 'left 1 + right 8 = 9 → move right | 1 + 5 = 6 → move left | 3 + 5 = 8 → found', 'If the sum is too large, move which pointer?', 'Left forward | Right backward | Both outward', 1,
        'Read a sorted integer list and a target. Print YES if two distinct positions sum to it; otherwise NO. Use two pointers.', 'a=list(map(int,input().split()))\ntarget=int(input())\nl,r=0,len(a)-1\n', [('1 3 5 8\n8\n','YES'),('1 2 4\n8\n','NO')], 'While l < r, compare a[l]+a[r] with target. | Move l for a small sum, r for a large sum. | Stop if equal.', ('While',))
    match('scheduling', 'memory-concurrency', 'memory-stack program-process', 'Taking turns on the CPU (scheduling)',
        'Many programs may want one processor. The OS chooses a runnable task (scheduler). A fixed slice of time followed by the next task is round-robin scheduling.',
        'Queue: A B C | CPU: A for 1 slice | Queue: B C A | CPU: B', 'After A, which task runs next?', 'A again | C | B', 2,
        'Match the scheduling situation.', 'Run jobs in arrival order | Give each task a time slice | Task waiting for input', 'Blocked | Round robin | First come first served', [2,1,0], 'First come first served follows arrival order. | Round robin rotates runnable tasks. | Waiting tasks are blocked.')
    lab('sliding-window', 'algorithms', 'two-pointers array-prefix', 'Move a small window (sliding window)',
        'For a fixed-length range we can reuse yesterday’s total. Add the new item entering on the right and subtract the item leaving on the left. This avoids summing the whole range on every move.',
        'a=[2,1,5,3]\nk=2', 'window [2,1] → 3 | remove 2 add 5 → 6 | remove 1 add 3 → 8', 'What is the largest two-item sum?', '6 | 8 | 5', 1,
        'Read an integer list and k (1 ≤ k ≤ length). Print the largest sum of k consecutive elements.', 'a=list(map(int,input().split()))\nk=int(input())\n', [('2 1 5 3\n2\n','8'),('-5 -2 -9\n1\n','-2')], 'Sum the first k items. | Slide one index at a time by adding and subtracting. | Keep the biggest sum.', ('For',))
    lab('statistics', 'math-data', 'vector-dot sql-group', 'Describe a group (mean and spread)',
        'The mean is the total divided by count. Spread tells how far values sit from that mean (variance). Two groups can have the same mean but different spread.',
        'a=[1,3,5]\nm=sum(a)/len(a)\nprint(m)', '1+3+5=9 | 9/3=3 | deviations: -2,0,2', 'What is the mean?', '9 | 3 | 5', 1,
        'Read nonempty integers. Print their mean and population variance, each rounded to 2 decimals using f formatting.', 'a=list(map(int,input().split()))\n', [('1 3 5\n','3.00 2.67'),('4 4\n','4.00 0.00')], 'Calculate mean. | Average the squared deviations from mean. | Print f"{mean:.2f} {variance:.2f}".')
    lab('stack', 'algorithms', 'sliding-window', 'Last in, first out (stack)',
        'A stack works like a pile of plates: the most recent item is removed first (LIFO). A list with append and pop gives a Python stack. Matching brackets is one use.',
        's=[]\ns.append("(")\ns.append("(")\ns.pop()\nprint(len(s))', '[] | [(] | [(,(] | pop → [(]', 'How many opening brackets remain?', '2 | 0 | 1', 2,
        'Read a string of only ( and ). Print YES if parentheses are balanced, otherwise NO. An empty string is balanced.', 's=input()\nstack=[]\n', [('(()())\n','YES'),('())(\n','NO'),('\n','YES')], 'Push opening brackets. | On a closing bracket, fail if stack is empty; otherwise pop. | At the end stack must be empty.', ('For','If'))
    match('git', 'coding-practice', 'linux-files debug-errors', 'Keep snapshots (Git)',
        'Git records versions of your work. A commit is a named snapshot. A branch lets you try changes separately; merging brings histories together. GitHub can store your repository remotely.',
        'Edit files | Stage changes (git add) | Save snapshot (git commit) | Share (git push)', 'Which command creates a local snapshot?', 'git pull | git commit | git status', 1,
        'Choose the command for each action.', 'Review changed files | Stage file.py | Upload commits', 'git push | git status | git add file.py', [1,2,0], 'Status shows changes. | Add stages changes. | Push sends commits to a remote.')
    lab('queue', 'algorithms', 'stack scheduling', 'First in, first out (queue)',
        'A queue works like a line at a shop (FIFO). The earliest item leaves first. In Python a deque supports appending at the back and removing from the front in constant time.',
        'from collections import deque\nq=deque(["A","B"])\nq.append("C")\nprint(q.popleft())', 'A → B | add C: A → B → C | remove front: B → C', 'Which item leaves?', 'C | A | B', 1,
        'Read space-separated commands. A word adds it; - removes and prints the oldest word, or EMPTY when there is none.', 'from collections import deque\nq=deque()\nfor cmd in input().split():\n    pass\n', [('a b - c - -\n','a\nb\nc'),('- x - -\n','EMPTY\nx\nEMPTY')], 'Append words to the right. | If cmd is -, print popleft if nonempty. | Otherwise print EMPTY.', ('For','If'))
    match('api-design', 'design-data', 'dns-http data-model', 'Design requests (REST API)',
        'An API is an agreement about requests and replies. An endpoint names a resource. GET reads, POST creates, PATCH changes part of a resource, and DELETE removes it. Status codes describe the outcome.',
        'GET /habits → 200 + list | POST /habits → 201 + new id | missing item → 404', 'What status usually means missing resource?', '201 | 404 | 200', 1,
        'Choose the method for each habit action.', 'Read a habit | Create a habit | Delete a habit', 'DELETE | GET | POST', [1,2,0], 'GET reads without changing the resource. | POST creates. | DELETE removes the resource.')
    lab('binary-search', 'algorithms', 'two-pointers', 'Cut the search in half (binary search)',
        'Searching a sorted list lets us discard half at a time. Compare the middle with the target. Each step cuts the remaining range, giving O(log n) work instead of scanning every item.',
        'a=[1,4,6,9,12]\ntarget=9', 'lo=0 hi=4 mid=2 → 6 | target bigger → lo=3 | mid=3 → 9 found', 'Where is 9?', '2 | 3 | 4', 1,
        'Read a sorted list of distinct integers, then target. Print its index, or -1 if absent. Use binary search.', 'a=list(map(int,input().split()))\ntarget=int(input())\nlo,hi=0,len(a)-1\n', [('1 4 6 9 12\n9\n','3'),('2 5 8\n1\n','-1'),('3\n3\n','0')], 'Loop while lo <= hi. | Compare a[mid] with target. | Discard half until found or empty.', ('While','If'))
    lab('sql-join', 'sql', 'sql-group data-model', 'Connect tables (JOIN)',
        'A join connects two tables using matching columns. INNER JOIN keeps matches; LEFT JOIN keeps all rows from the left, even when the right side is missing. Know what one output row represents (grain).',
        'SELECT u.name, e.day FROM users u JOIN entries e ON u.id=e.user_id;', 'users: 7 Bean, 8 Fern | entry: 7 Monday | join id 7 → Bean Monday', 'Does INNER JOIN retain Fern with no entry?', 'No | Yes | Only if sorted', 0,
        'Use LEFT JOIN to print every user name and number of entries, including zero. Order by name.', 'import sqlite3\ndb=sqlite3.connect(":memory:")\ndb.executescript("CREATE TABLE users(id INT,name TEXT);CREATE TABLE entries(user_id INT);")\nfor i,n in enumerate(input().split(),1): db.execute("INSERT INTO users VALUES (?,?)",(i,n))\nfor x in input().split(): db.execute("INSERT INTO entries VALUES (?)",(int(x),))\nquery="SELECT name,0 FROM users"\nfor n,c in db.execute(query): print(n,c)\n', [('Bean Fern\n1 1\n','Bean 2\nFern 0'),('Z A\n2\n','A 1\nZ 0')], 'LEFT JOIN entries ON users.id=entries.user_id. | COUNT(entries.user_id) ignores NULL matches. | Group by user id and name; sort by name.')
    lab('sorting', 'algorithms', 'binary-search', 'Put things in order (sorting)',
        'Sorting is arranging values from small to large. Insertion sort moves each new item left into its correct place. It is useful to understand, but often needs quadratic work. Efficient comparison sorts usually need O(n log n).',
        'a=[3,1,2]', 'sorted part [3] | insert 1 → [1,3] | insert 2 → [1,2,3]', 'After inserting 1, what is the sorted part?', '3,1 | 1,3 | 2,3', 1,
        'Implement insertion sort for a line of integers and print them separated by spaces.', 'a=list(map(int,input().split()))\n# Implement insertion sort\n', [('3 1 2\n','1 2 3'),('2 2 -1\n','-1 2 2')], 'Visit each index from 1 onward. | Save the current value and shift larger values right. | Insert the saved value into the gap.', ('For','While'))
    match('tcp-udp', 'networks-data', 'dns-http', 'Choose network delivery (TCP and UDP)',
        'TCP keeps an ordered byte stream and retries lost data. UDP sends separate messages without built-in delivery guarantees. Apps can add their own reliability when needed.',
        'TCP: send 1,2 → retry missing 2 | UDP: send 1,2 → receiver may see only 1', 'Which transport provides built-in reliable ordered bytes?', 'UDP | TCP | DNS', 1,
        'Match the communication need.', 'Ordered file transfer | Low-latency game updates that may be dropped | Secure HTTP traffic', 'UDP often fits | TCP | TLS over reliable transport', [1,0,2], 'Use reliable transfer for exact data. | Some time-sensitive updates lose value if delayed. | TLS encrypts communication.')
    lab('probability', 'math-data', 'statistics', 'How likely? (probability)',
        'Probability measures a chance between zero and one. If outcomes are equally likely, count the desired outcomes and divide by all possible outcomes. Conditional probability restricts the group to outcomes meeting a condition.',
        'bag = ["red","blue","red","green"]\nprint(bag.count("red")/len(bag))', '4 equally likely picks | 2 red picks | 2/4 = 0.5', 'What is the chance of red?', '0.25 | 0.5 | 2', 1,
        'Read a list of colours, then a desired colour. Print its empirical probability to three decimals.', 'bag=input().split()\ncolour=input()\n', [('red blue red green\nred\n','0.500'),('a a b\nc\n','0.000')], 'Count matching tokens. | Divide by len(bag). | Format with three decimal places.')

    # Stage 3: real software work, classic search structures, and first ML models.
    lab('objects', 'python-next', 'returns debug-errors', 'Values with behaviour (classes and objects)',
        'A class is a recipe for making objects. An object stores its own values (attributes) and actions (methods). Self means the object receiving the method call.',
        'class Counter:\n    def __init__(self): self.n=0\n    def add(self): self.n+=1\nc=Counter()\nc.add()\nprint(c.n)', 'Counter() → n=0 | c.add() → n=1 | print c.n → 1', 'What is printed?', '0 | 1 | Counter', 1,
        'Complete a Counter class with add(x) and value() methods. Read integers, add each, print the accumulated value.', 'class Counter:\n    def __init__(self):\n        self.n=0\n    def add(self,x):\n        pass\n    def value(self):\n        pass\nc=Counter()\nfor x in input().split(): c.add(int(x))\nprint(c.value())\n', [('1 3 5\n','9'),('-2 4\n','2')], 'Use self.n to store the running total. | Add x in add. | Return self.n in value.', ('ClassDef','Return'))
    lab('linked-list', 'algorithms', 'objects queue', 'Chain of nodes (linked list)',
        'A linked list stores nodes with a value and a reference to the next node. To reach an item, follow links from the first node (head). Reversing changes the direction of every link, keeping the next node safe before changing it.',
        'class Node:\n    def __init__(self,v,n=None): self.v,self.next=v,n\nhead=Node(1,Node(2))', 'head → [1] → [2] → None | save next | redirect link | new head → [2] → [1]', 'What must you save before changing a next link?', 'Its old next node | Its colour | Nothing ever', 0,
        'Complete reverse(head) and print reversed values separated by spaces. Use node links.', 'class Node:\n    def __init__(self,v,n=None): self.v,self.next=v,n\nhead=None\nfor x in reversed(input().split()): head=Node(x,head)\ndef reverse(head):\n    # Reverse links, return new head\n    pass\nnode=reverse(head)\nout=[]\nwhile node:\n    out.append(node.v); node=node.next\nprint(" ".join(out))\n', [('a b c\n','c b a'),('x\n','x')], 'Keep previous=None and current=head. | Save current.next, redirect current.next to previous. | Move previous and current forward; return previous.', ('While','Return'))
    match('virtual-memory', 'memory-concurrency', 'memory-stack scheduling', 'Private address space (virtual memory)',
        'Each process sees its own addresses. The processor and OS map them to real memory using pages (fixed-size chunks). If a required page is absent, a page fault lets the OS provide it or reject access.',
        'Process A page 2 → physical frame 7 | Process B page 2 → physical frame 9 | same address, distinct storage', 'Can different programs use the same virtual address?', 'Yes | Never | Only with no OS', 0,
        'Match the term to its role.', 'Fixed-size memory chunk | Maps virtual pages to physical frames | Access to unavailable page', 'Page fault | Page | Page table', [1,2,0], 'A page is a chunk. | A page table records the mapping. | A page fault asks the OS to handle an access.')
    lab('file-stream', 'python-next', 'debug-errors', 'Read a little at a time (streaming)',
        'Large files can exceed memory. Read a file line by line (streaming) rather than loading everything into a list. Keep only the result you need, such as a running count or total.',
        'import io\nf=io.StringIO("2\\n3\\n")\nfor line in f: print(int(line))', 'line 2 → total 2 | line 3 → total 5 | end of stream', 'Why avoid loading all lines?', 'Less memory | More spelling errors | No need for totals', 0,
        'Read integers until end of input and print their sum; ignore blank lines. Iterate over sys.stdin instead of reading all lines.', 'import sys\ntotal=0\nfor line in sys.stdin:\n    pass\nprint(total)\n', [('2\n\n3\n','5'),('-4\n1\n','-3')], 'Iterate line by line. | Skip empty lines with strip(). | Convert each nonempty line and add.', ('For',))
    lab('matrix', 'math-data', 'vector-dot', 'Tables of numbers (matrices)',
        'A matrix is a rectangular table. Multiplication combines each row of the first matrix with each column of the second using a dot product. Matching inner sizes is required.',
        'A=[[1,2],[3,4]]\nb=[2,1]', 'row [1,2] · [2,1] = 4 | row [3,4] · [2,1] = 10 | output [4,10]', 'What is the second result?', '4 | 10 | 8', 1,
        'Read a 2×2 matrix in two input lines, then a length-two vector. Print the two products on one line.', 'a=[list(map(int,input().split())) for _ in range(2)]\nb=list(map(int,input().split()))\n', [('1 2\n3 4\n2 1\n','4 10'),('0 1\n1 0\n7 9\n','9 7')], 'For each row multiply matching entries. | Add each row’s products. | Print the two totals.')
    lab('tree-dfs', 'algorithms', 'recursion linked-list', 'Branches of values (binary tree DFS)',
        'A tree has a root and child nodes. A binary tree has at most two children per node. Depth-first search (DFS) explores one branch before the next. Preorder visits node, left, then right.',
        'tree={"A":["B","C"],"B":["D"],"C":[] ,"D":[]}', 'A | down to B | down to D | back to A | down to C', 'What is the preorder?', 'A B C D | A B D C | D C B A', 1,
        'Complete preorder(node) for the nested binary tree represented by JSON [value,left,right], with null for no node. Print values in preorder.', 'import json\ntree=json.loads(input())\ndef preorder(node):\n    # Return a list of values\n    pass\nprint(*preorder(tree))\n', [(' [1,[2,null,null],[3,null,null]]\n','1 2 3'),('[9,null,[8,[7,null,null],null]]\n','9 8 7')], 'Return [] for None. | Return [value] + traversal of left + traversal of right.', ('FunctionDef','If','Return'))
    match('transactions', 'design-data', 'sql-join', 'All changes together (transactions and ACID)',
        'A transaction groups database changes. Atomicity means all or none. Consistency preserves rules, isolation limits surprising interactions, and durability means committed changes survive failures.',
        'Account A: 10 | transfer 3: debit A, credit B | commit both or roll both back', 'What if credit fails before commit?', 'Keep only debit | Roll back both | Delete all accounts', 1,
        'Match the failure protection.', 'Both transfer updates succeed together | Concurrent operations avoid unsafe interference | Committed data survives restart', 'Isolation | Durability | Atomicity', [2,0,1], 'Atomicity groups changes. | Isolation governs concurrent transactions. | Durability preserves committed data.')
    lab('linear-regression', 'ml', 'matrix statistics', 'Fit a straight line (linear regression)',
        'A linear model predicts a number from a feature: y = w*x+b. The weight changes the slope and bias shifts the line. Squared error measures how far predictions are from actual values.',
        'w=2; b=1; x=4\nprint(w*x+b)', 'x=4 × w=2 → 8 | add b=1 → 9 | compare with true y', 'What is predicted?', '8 | 9 | 6', 1,
        'Read w and b, then a list of x values. Print predictions as integers. This is the prediction part of regression.', 'w,b=map(int,input().split())\na=list(map(int,input().split()))\n', [('2 1\n0 2 4\n','1 5 9'),('-1 3\n1 3\n','2 0')], 'Calculate w*x+b for every feature. | Collect and print predictions in order.')
    lab('tree-bfs', 'algorithms', 'tree-dfs queue', 'Explore by level (breadth-first search)',
        'Breadth-first search (BFS) explores nearby nodes first. A queue stores the nodes waiting to be visited. On a tree, this visits one complete level before going deeper.',
        'A → B,C; B → D', 'queue [A] | visit A, queue [B,C] | visit B, queue [C,D] | visit C, then D', 'Which comes after B?', 'D | C | A', 1,
        'Read a nested JSON binary tree [value,left,right]. Print its values in level order.', 'import json\nfrom collections import deque\nroot=json.loads(input())\nq=deque([root]) if root else deque()\nout=[]\n', [('[1,[2,[4,null,null],null],[3,null,null]]\n','1 2 3 4'),('[5,null,[6,null,null]]\n','5 6')], 'Pop the front node. | Append its value to out. | Add its nonempty children at the back.', ('While',))
    match('threads-locks', 'memory-concurrency', 'scheduling memory-stack', 'Shared work safely (threads and locks)',
        'Threads are separate flows of work in a process. They can access shared objects. If two change the same value without coordination, the result can depend on timing (race condition). A lock gives one thread exclusive access to a critical section.',
        'counter=0 | A reads 0 | B reads 0 | A writes 1 | B writes 1 (lost update)', 'What should two increments have produced?', '0 | 2 | 1', 1,
        'Match the protection.', 'Only one worker updates at a time | Limit access to 3 workers | Wait without holding the shared value', 'Semaphore | Mutex/lock | Condition wait', [1,0,2], 'Use a lock around a shared update. | A semaphore allows a bounded number of holders. | A condition can wait until a state changes.')
    lab('gradient-descent', 'ml', 'linear-regression probability', 'Take a downhill step (gradient descent)',
        'A model improves by reducing a loss. A gradient tells which way the loss increases. Subtract a small multiple of it (learning rate) to move downhill. For loss (w−3)² the gradient is 2(w−3).',
        'w=0\ng=2*(w-3)\nw=w-0.1*g\nprint(round(w,1))', 'w=0 | gradient=-6 | subtract 0.1×(-6) | w=0.6', 'Which way does w move?', 'Down to -0.6 | Up to 0.6 | Stays zero', 1,
        'Read starting w and number of steps. Minimize (w−3)^2 with learning rate 0.1 and print w to 3 decimals.', 'w,steps=input().split()\nw=float(w); steps=int(steps)\n', [('0 1\n','0.600'),('3 4\n','3.000'),('5 2\n','4.280')], 'Calculate gradient 2*(w-3). | Subtract 0.1 times gradient each step. | Format the final value.', ('For',))
    lab('bst', 'algorithms', 'tree-dfs binary-search', 'A searchable tree (BST)',
        'A binary search tree keeps smaller keys to the left and larger keys to the right. Search compares with the current node and chooses one branch. A balanced tree is fast; a chain can be linear.',
        'root 5; left 2; right 8', 'target 8 | 8 > 5 → right | node 8 → found', 'Which direction for key 2 at root 5?', 'Right | Left | Both', 1,
        'Read a JSON BST [value,left,right], then a key. Print YES if found, NO otherwise. Follow only one branch.', 'import json\nnode=json.loads(input())\nkey=int(input())\n', [('[5,[2,null,null],[8,null,null]]\n8\n','YES'),('[5,[2,null,null],[8,null,null]]\n4\n','NO')], 'While node is not None: compare key and node[0]. | On smaller choose node[1]; larger choose node[2]. | Stop when equal or missing.', ('While',))
    match('indexing', 'design-data', 'transactions bst', 'Find rows faster (database indexes)',
        'A database index is an extra lookup structure, like a book index. It can reduce work for searches and sorting but consumes space and must be maintained on writes. Indexes work best when they match queries.',
        'Query WHERE id=7 | index → row location | fetch matching row', 'What is a trade-off of adding an index?', 'No cost ever | More write work and storage | It deletes rows', 1,
        'Select the best initial action for each scenario.', 'Frequent lookups by unique user ID | Slow query with unknown cause | Table written very often with unused indexes', 'Inspect query plan | Index user ID | Review unused indexes', [1,0,2], 'Indexes can accelerate targeted lookups. | Measure query plans. | Avoid unnecessary write overhead.')
    lab('logistic', 'ml', 'gradient-descent probability', 'Predict a chance (logistic regression)',
        'Logistic regression predicts a probability from a score. The sigmoid function 1/(1+e^-z) squeezes a score into 0..1. A threshold such as 0.5 can convert the probability to a class.',
        'import math\nz=0\np=1/(1+math.exp(-z))\nprint(p)', 'score 0 | exp(0)=1 | 1/(1+1)=0.5', 'What is the chance for z=0?', '0.0 | 1.0 | 0.5', 2,
        'Read a line of scores between -20 and 20. Print sigmoid probabilities rounded to 3 decimals separated by spaces.', 'import math\nz=list(map(float,input().split()))\n', [('0 1 -1\n','0.500 0.731 0.269'),('2\n','0.881')], 'Calculate 1/(1+math.exp(-score)). | Format each probability with .3f.')
    lab('sql-window', 'sql', 'sql-join sql-group', 'Order within each group (window functions)',
        'A window function looks at related rows while keeping individual results. ROW_NUMBER numbers rows within a group; PARTITION BY defines the group and ORDER BY chooses the order.',
        'ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY time DESC)', 'user A times 5,2 → rank 1,2 | user B time 3 → rank 1', 'Which keeps one latest row per user?', 'Every row | Filter row number = 1 in an outer query | ORDER BY alone', 1,
        'Print each user and their latest integer time, ordered by user. Use ROW_NUMBER to select one per user.', 'import sqlite3\ndb=sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE visits(user TEXT,t INT)")\nfor x in input().split():\n    u,t=x.split(":"); db.execute("INSERT INTO visits VALUES (?,?)",(u,int(t)))\nquery="SELECT user,t FROM visits"\nfor u,t in db.execute(query): print(u,t)\n', [('a:1 b:3 a:8\n','a 8\nb 3'),('x:6 x:2 y:1\n','x 6\ny 1')], 'Use ROW_NUMBER() OVER(PARTITION BY user ORDER BY t DESC). | Wrap it in a subquery. | Filter row number 1 and sort by user.')
    lab('trie', 'algorithms', 'bst dictionaries', 'Store shared beginnings (trie)',
        'A trie is a tree of characters. Words sharing a starting sequence share nodes. A marker tells where a full word ends; a prefix can exist without being a complete word.',
        'words: bean, bear, bee', 'root → b → e | branch a → n*, r* | branch e*', 'Is be necessarily a full word?', 'Yes | No | Only in a sorted list', 1,
        'Read words, then a prefix. Build a trie using nested dictionaries and print YES if the prefix exists, otherwise NO.', 'words=input().split()\nprefix=input()\nroot={}\n', [('bean bear bee\nbe\n','YES'),('mint basil\nmap\n','NO')], 'For each word, walk letters with setdefault. | Start again at root for the prefix. | Stop if any letter is absent.', ('For','Dict'))
    match('deadlock', 'memory-concurrency', 'threads-locks', 'Waiting forever (deadlock)',
        'A deadlock happens when tasks hold resources and each waits for another task. A common prevention is to acquire locks in the same global order, so circular waiting cannot form.',
        'A holds lock 1 → waits for 2 | B holds lock 2 → waits for 1 | both stuck', 'What is a helpful prevention?', 'Acquire locks in consistent order | Hold more locks | Disable all timeouts', 0,
        'Match the issue to the idea.', 'Two threads update shared value unpredictably | Two tasks wait on each other forever | One task never gets its fair turn', 'Starvation | Deadlock | Race condition', [2,1,0], 'A race depends on timing. | Deadlock forms a cycle of waits. | Starvation is repeated denial of progress.')
    lab('graph-bfs', 'algorithms', 'tree-bfs', 'Connections and shortest hops (graphs)',
        'A graph has nodes and connections (edges). Breadth-first search visits all nodes at distance one, then two, and so on. With equal-cost edges, the first time we see a node is its shortest path in hops.',
        'A—B—D; A—C—D', 'A distance 0 | B,C distance 1 | D distance 2', 'What is distance from A to D?', '1 | 2 | 4', 1,
        'Read undirected edges like A-B B-C, then start and target. Print shortest hop distance or -1 if unreachable.', 'from collections import defaultdict,deque\ng=defaultdict(list)\nfor edge in input().split():\n    u,v=edge.split("-"); g[u].append(v); g[v].append(u)\nstart,end=input().split()\nq=deque([(start,0)])\nseen={start}\n', [('A-B B-C A-D D-C\nA C\n','2'),('A-B C-D\nA D\n','-1')], 'Pop (node,distance). | If target, return distance. | Add unseen neighbors at distance+1 and mark seen.', ('While',))
    lab('kmeans', 'ml', 'matrix statistics', 'Group nearby points (K-means)',
        'K-means groups points near a center. Assign each point to the nearest center, then move each center to the mean of its assigned points. Repeat. A simple first step is choosing the nearest center.',
        'points=[1,2,8,9]\ncenters=[0,10]', '1,2 closer to 0 | 8,9 closer to 10 | new centers 1.5, 8.5', 'Which center gets 8?', '0 | 10 | Neither', 1,
        'Read integer points then two integer centers. Print the nearest center index (0 or 1) for each point. Break ties toward 0.', 'points=list(map(int,input().split()))\nc=list(map(int,input().split()))\n', [('1 2 8 9\n0 10\n','0 0 1 1'),('5 6\n0 10\n','0 1')], 'Compute abs(point-center) for each center. | Choose index with smaller distance; if tied choose 0.')
    match('caching', 'reliability', 'indexing api-design', 'Keep a nearby copy (caching)',
        'A cache stores frequently requested data near its users. A hit returns saved data; a miss fetches it from the source. A time limit (TTL) or update rule prevents stale copies from living forever.',
        'GET item → cache miss | database reads item | store cache | next GET → cache hit', 'What happens on a cache miss?', 'Fetch from source | Delete database | Always return 404', 0,
        'Choose the role.', 'Use already saved response | Fetch and save missing response | Remove stale cached value after update', 'Invalidation | Miss handling | Cache hit', [2,1,0], 'Hits avoid repeated source work. | Misses load the source. | Invalidation keeps copies fresh.')
    lab('graph-dfs', 'algorithms', 'graph-bfs', 'Explore whole groups (graph DFS)',
        'DFS follows one connection deeply before trying others. Keep a set of visited nodes to avoid circles. Starting DFS from each unvisited node reveals connected groups (components).',
        'edges A-B, B-C, D-E', 'start A → B → C | group 1 done | start D → E | group 2 done', 'How many connected groups?', '1 | 2 | 5', 1,
        'Read node count n, then edges like 0-1 1-2. Nodes are 0..n-1. Print number of connected components, counting isolated nodes.', 'n=int(input())\ng=[[] for _ in range(n)]\nfor e in input().split():\n    a,b=map(int,e.split("-")); g[a].append(b);g[b].append(a)\nseen=set()\n', [('5\n0-1 1-2 3-4\n','2'),('3\n\n','3')], 'For every unseen node, start a DFS stack. | Mark visited nodes while exploring edges. | Count each new start.', ('For','While'))
    lab('topological', 'advanced-dsa', 'graph-dfs queue', 'Do prerequisites first (topological sort)',
        'A directed edge A→B can mean A must happen first. Count incoming edges (indegree). Process zero-indegree nodes, removing their outgoing edges. If nodes remain, a cycle blocks a valid ordering.',
        'A→C; B→C', 'indegree A0 B0 C2 | process A → C1 | process B → C0 | process C', 'Why can C start only after A and B?', 'It has two prerequisites | It is alphabetically last | Its clock is slower', 0,
        'Read n nodes 0..n-1 and directed edges a-b. Print YES if all tasks can finish (no cycle), otherwise NO.', 'from collections import deque\nn=int(input()); g=[[] for _ in range(n)]; degree=[0]*n\nfor e in input().split():\n    a,b=map(int,e.split("-"));g[a].append(b);degree[b]+=1\nq=deque(i for i,d in enumerate(degree) if d==0)\n', [('3\n0-1 1-2\n','YES'),('2\n0-1 1-0\n','NO')], 'Remove a zero-indegree task and count it. | Decrease each successor’s indegree. | Enqueue newly zero successors; compare count with n.', ('While',))

    # Stage 4: advanced patterns, reliable services and evaluation.
    lab('heap', 'advanced-dsa', 'sorting queue', 'Keep the smallest ready (heap)',
        'A heap keeps its smallest item easy to remove, useful for priorities. To keep the k largest items, maintain a min-heap of size k and discard its smallest when a bigger item arrives.',
        'import heapq\nh=[2,5]\nheapq.heappush(h,8)\nprint(heapq.heappop(h))', '[2,5] | add 8 → [2,5,8] | remove smallest 2 | remaining [5,8]', 'What leaves first?', '8 | 5 | 2', 2,
        'Read integers then k. Print the kth largest (duplicates count). Use heapq with at most k stored values.', 'import heapq\na=list(map(int,input().split()))\nk=int(input())\nh=[]\n', [('3 1 7 2\n2\n','3'),('4 4 1\n2\n','4')], 'Push each value. | Pop smallest when length exceeds k. | The smallest retained value is kth largest.', ('For',))
    match('load-balancing', 'reliability', 'caching tcp-udp', 'Share requests (load balancing)',
        'A service may run on several machines. A load balancer distributes requests, checks which servers are healthy and avoids sending traffic to failed servers. This increases capacity and resilience.',
        'Client → balancer | requests → server A, B, C | B fails → route A and C', 'What should happen when B fails a health check?', 'Keep sending equally to B | Avoid B until healthy | Shut all servers down', 1,
        'Match each need to the component.', 'Distribute requests | Detect failed workers | Serve stored read result nearby', 'Cache | Health check | Load balancer', [2,1,0], 'Load balancers route requests. | Health checks detect unhealthy instances. | Cache saves repeated reads.')
    lab('evaluation', 'ml', 'logistic statistics', 'Measure predictions (precision and recall)',
        'A true positive is a correct positive prediction. Precision asks how many predicted positives were right. Recall asks how many real positives were found. They matter when missed cases and false alarms have different costs.',
        'actual:  1 1 0 0\npredict: 1 0 1 0', 'TP=1 | FN=1 | FP=1 | precision=1/2; recall=1/2', 'What is recall in the example?', '1.0 | 0.5 | 0.0', 1,
        'Read actual binary labels and predicted binary labels. Print precision and recall to 3 decimals (0 if denominator zero).', 'actual=list(map(int,input().split()))\npred=list(map(int,input().split()))\n', [('1 1 0 0\n1 0 1 0\n','0.500 0.500'),('1 0\n0 0\n','0.000 0.000')], 'Count true positives, predicted positives and actual positives. | Divide TP by each denominator, guarding zeros. | Format both values.')
    lab('backtracking', 'advanced-dsa', 'recursion tree-dfs', 'Try, undo, try again (backtracking)',
        'Backtracking builds a possible answer step by step. If a choice leads nowhere, undo it and try another. For subsets, each item has two branches: include or skip.',
        'items=[1,2]', '[] | choose 1 → [1] | choose 2 → [1,2] | undo 2 | undo 1, choose 2 → [2]', 'How many subsets of two distinct items?', '2 | 3 | 4', 2,
        'Read distinct integers and a target. Count all subsets with that sum using recursive choose/skip branches. Empty subset is allowed.', 'a=list(map(int,input().split()))\ntarget=int(input())\ndef count(i,total):\n    pass\nprint(count(0,0))\n', [('1 2 3\n3\n','2'),('1 2\n0\n','1')], 'At i == len(a), return 1 if total equals target else 0. | Otherwise sum count of skipping and taking a[i].', ('FunctionDef','If','Return'))
    match('queues-design', 'reliability', 'load-balancing queue', 'Let work wait safely (message queues)',
        'A queue lets a producer hand work to a consumer later. It smooths bursts and separates slow jobs from quick replies. Messages may be delivered again, so consumers should safely handle repeated work (idempotency).',
        'Upload → queue job 42 | API responds | worker takes 42 | worker saves result and acknowledges', 'Why acknowledge after saving?', 'To avoid losing unfinished work | To make messages bigger | To order DNS', 0,
        'Match the concern.', 'Create jobs | Perform background work | Avoid charging twice after retry', 'Worker | Idempotency key | Producer', [2,0,1], 'Producer sends work. | Consumer handles and acknowledges it. | A stable key allows safe duplicate detection.')
    lab('union-find', 'advanced-dsa', 'graph-dfs recursion', 'Join connected groups (disjoint-set union)',
        'Disjoint-set union keeps groups separate and merges them with a representative. Find follows parent links to the root; path compression shortens future paths. Union joins two different roots.',
        'parents [0,0,2,2]', 'find(1) → 0 | find(3) → 2 | union roots 0 and 2 → one group', 'Initially are 1 and 3 in same group?', 'Yes | No | Always unknown', 1,
        'Read n and pairs a-b to union. Print number of distinct connected groups. Use parent links.', 'n=int(input()); parent=list(range(n))\ndef find(x):\n    # follow parents\n    pass\nfor e in input().split():\n    a,b=map(int,e.split("-"))\n    # join the roots\nprint(len({find(i) for i in range(n)}))\n', [('5\n0-1 2-3 1-3\n','2'),('3\n\n','3')], 'Follow parents until parent[x]==x. | Replace parent of one root with the other root. | Count distinct roots.', ('FunctionDef','Return'))
    match('ml-validation', 'ml', 'evaluation kmeans', 'Test on unseen examples (validation and leakage)',
        'Split examples before learning from them. Training data fits model parameters. Validation data helps choose settings. Test data estimates final performance. Leakage occurs if information unavailable at prediction time enters training or evaluation.',
        'train → fit | validation → choose | test → final evaluation', 'Should test labels tune model settings repeatedly?', 'Yes | No | Only if data is large', 1,
        'Match each task to the data split.', 'Fit model weights | Tune hyperparameters | Estimate final performance', 'Test | Training | Validation', [1,2,0], 'Fit on training only. | Choose settings using validation. | Keep test results for final evaluation.')
    lab('dp-1d', 'advanced-dsa', 'backtracking', 'Remember smaller answers (dynamic programming)',
        'Some recursive problems repeat the same smaller question. Save each answer and reuse it (dynamic programming). For climbing stairs with steps 1 or 2, ways[n] = ways[n−1]+ways[n−2].',
        'ways=[1,1]\nfor i in range(2,5): ways.append(ways[-1]+ways[-2])', 'ways 0=1,1=1 | ways 2=2 | ways 3=3 | ways 4=5', 'How many ways for 4 steps?', '4 | 5 | 8', 1,
        'Read n (0..50) and print ways to climb using one- or two-step moves. Use a running pair or a table.', 'n=int(input())\n', [('4\n','5'),('0\n','1'),('6\n','13')], 'Start with ways[0]=1 and ways[1]=1. | Each new answer adds the previous two. | Print ways[n].', ('For',))
    match('sharding', 'distributed', 'load-balancing indexing', 'Split records between machines (sharding)',
        'Sharding divides records across database machines using a key. It helps when one machine cannot carry all writes or storage. A shard key should distribute load; a popular key can create a hot shard.',
        'user 1 → shard 1 | user 2 → shard 0 | user 3 → shard 1', 'What causes a hot shard?', 'Equal traffic everywhere | Too much work for one shard | A cold room', 1,
        'Match the need.', 'Keep duplicate copies for failover | Divide distinct records by key | Assign requests across servers', 'Load balance | Replication | Sharding', [1,2,0], 'Replicas copy data. | Shards divide data. | Load balancing distributes requests.')
    lab('dp-2d', 'advanced-dsa', 'dp-1d', 'Remember a grid of answers (2D DP)',
        'When a result depends on two positions, store a table of smaller answers. In a grid with moves right and down, paths to a cell equal paths from above plus paths from the left.',
        '2×3 grid', 'top row 1 1 1 | next row left 1 | next cell 1+1=2 | final 1+2=3', 'How many paths across a 2×3 grid?', '2 | 3 | 6', 1,
        'Read rows and cols (both ≥1). Print number of paths from top-left to bottom-right, moving only right/down.', 'r,c=map(int,input().split())\n', [('2 3\n','3'),('3 3\n','6'),('1 5\n','1')], 'Fill first row and column with ones. | Other cells add top and left. | Print final cell.', ('For',))
    lab('softmax', 'deep', 'logistic matrix', 'Turn scores into probabilities (stable softmax)',
        'Softmax gives each score a positive share whose total is one. Exponentials can become huge. Subtract the largest score first; this keeps the biggest exponent at 1 while preserving the shares.',
        'scores=[1000,1000]\nshifted=[0,0]', 'max=1000 | subtract → [0,0] | exp → [1,1] | normalize → [0.5,0.5]', 'Why shift scores before exp?', 'Avoid overflow | Change winning class | Make all scores zero', 0,
        'Read scores and print stable softmax probabilities to 4 decimals.', 'import math\na=list(map(float,input().split()))\n', [('1000 1000\n','0.5000 0.5000'),('0 1\n','0.2689 0.7311')], 'Subtract max(a) from each score. | Exponentiate shifted scores. | Divide each by the sum of exponentials.')
    match('replication', 'distributed', 'sharding transactions', 'Copies that keep a service alive (replication)',
        'Replication stores copies of data on multiple machines. A leader may accept writes and send them to followers. Followers can lag behind. Choosing when to acknowledge a write changes latency and durability.',
        'write → leader | send updates → follower 1, follower 2 | follower 2 still has older version', 'Why might a follower read be stale?', 'Replication has not caught up | SQL is always wrong | A user changed their name', 0,
        'Match each concern.', 'Copy data to other servers | Data observed before update arrives | Replace failed leader', 'Failover | Stale read | Replication', [2,1,0], 'Replication copies records. | Delay may cause stale reads. | Failover chooses a surviving service.')
    lab('greedy', 'advanced-dsa', 'sorting', 'Choose the best next step (greedy intervals)',
        'A greedy approach makes a local choice. For scheduling the most non-overlapping intervals, finishing earliest leaves the most time for later jobs. The rule needs a reason; greedy is not always correct for other problems.',
        'jobs [1,4], [2,3], [3,5]', 'sort by finish: [2,3],[1,4],[3,5] | take [2,3] | skip [1,4] | take [3,5]', 'How many can be scheduled?', '1 | 2 | 3', 1,
        'Read intervals a-b (nonnegative integers, end >= start). Print maximum count of non-overlapping intervals; touching endpoints allowed.', 'jobs=[tuple(map(int,x.split("-"))) for x in input().split()]\n', [('1-4 2-3 3-5\n','2'),('0-2 1-3 2-4 4-6\n','3')], 'Sort intervals by end time. | Choose the next interval with start >= last end. | Count chosen intervals.', ('For','If'))
    lab('convolution', 'deep', 'matrix linear-complexity', 'Slide a small filter (convolution)',
        'A filter is a small grid of weights. Slide it across a larger grid, multiply matching entries and add. This operation detects local patterns. With no padding and step one, output size is input size minus filter size plus one.',
        'image [[1,2,3],[4,5,6],[7,8,9]]; filter [[1,0],[0,1]]', 'top-left window 1,2 / 4,5 → 1+5=6 | move right → 2+6=8 | move down → 4+8=12', 'What is the output width?', '3 | 2 | 1', 1,
        'Read a 3×3 integer image (3 lines). Apply the 2×2 filter [[1,0],[0,1]] with stride 1, no padding. Print two output rows.', 'a=[list(map(int,input().split())) for _ in range(3)]\n', [('1 2 3\n4 5 6\n7 8 9\n','6 8\n12 14'),('0 0 0\n0 1 0\n0 0 0\n','1 0\n0 1')], 'For each top-left row and col 0..1, add a[r][c]+a[r+1][c+1]. | Print each output row.', ('For',))
    match('consistency', 'distributed', 'replication', 'When machines disagree (consistency and CAP)',
        'A network split can prevent replicas from talking. During a split, a distributed system must choose between answering every request and guaranteeing a single up-to-date view. CAP describes this tension; systems make choices per operation.',
        'A ↔ B healthy | network cut A × B | write A, read B', 'If B cannot contact A, what can it do to guarantee freshest data?', 'Always answer immediately | Refuse or wait for coordination | Guess the write', 1,
        'Match the intended property.', 'Everyone observes a single current value | Every request to a nonfailed node gets a response | System handles a broken network link', 'Partition tolerance | Consistency | Availability', [1,2,0], 'Strong consistency needs coordination. | Availability favors responses. | Partition tolerance addresses link failures.')
    lab('dijkstra', 'advanced-dsa', 'heap graph-bfs', 'Find the cheapest route (Dijkstra)',
        'When edges have nonnegative costs, the route with fewest edges may not be cheapest. Keep tentative distances and use a min-heap to explore the cheapest known route. If a shorter route appears, update it (relaxation).',
        'A→B cost 5, A→C cost 1, C→B cost 2', 'A=0 | B=5 C=1 | visit C → B=3 | visit B at 3', 'What is cheapest A→B?', '5 | 3 | 1', 1,
        'Read edges like A-B:5 (undirected, nonnegative), then start target. Print cheapest distance or -1.', 'import heapq\nfrom collections import defaultdict\ng=defaultdict(list)\nfor e in input().split():\n    edge,w=e.split(":");a,b=edge.split("-");w=int(w);g[a].append((b,w));g[b].append((a,w))\ns,t=input().split()\nh=[(0,s)];dist={s:0}\n', [('A-B:5 A-C:1 C-B:2\nA B\n','3'),('A-B:1 C-D:2\nA D\n','-1')], 'Pop cheapest known distance; skip stale heap entries. | For each neighbor, update when candidate distance is smaller. | Stop at target or return -1.', ('While',))
    lab('data-cleaning', 'math-data', 'file-stream sql-group', 'Clean messy records (data cleaning)',
        'Real data can contain missing values, repeated rows and invalid entries. Decide a rule before changing it. For a stream of IDs and readings, keep the newest valid record per ID and skip missing measurements.',
        'a:2 b:NA a:5', 'store a=2 | skip b missing | replace a=5', 'Which a value remains?', '2 | 5 | 7', 1,
        'Read tokens id:value, skip NA, retain last valid integer for each id. Print id and value sorted by id.', 'records={}\nfor token in input().split():\n    pass\n', [('a:2 b:NA a:5 c:4\n','a 5\nc 4'),('x:1 x:NA\n','x 1')], 'Split each token on colon. | Only assign valid values. | Iterate sorted keys to print records.', ('For','If'))
    match('model-families', 'ml', 'ml-validation', 'Choose a model (trees, ensembles and baselines)',
        'A decision tree asks a series of feature questions. A random forest averages many independently varied trees. Boosting builds a sequence to correct earlier mistakes. A baseline is a simple model that makes comparison meaningful.',
        'feature threshold → left/right | many trees → vote | baseline → compare score', 'Why train a baseline?', 'To measure whether complexity improves results | To use no evaluation | To increase leakage', 0,
        'Match the model to the idea.', 'Single branching rules | Average many varied trees | Build new learners to correct errors', 'Boosting | Decision tree | Random forest', [1,2,0], 'Trees split data using conditions. | Forests combine many trees. | Boosting improves a sequence of models.')
    lab('neuron', 'deep', 'softmax gradient-descent', 'A tiny neural unit (neuron)',
        'A neuron combines inputs with weights and a bias. An activation function decides how much signal passes onward. ReLU returns zero for negatives and leaves positive values unchanged.',
        'x=[2,3];w=[1,-2];b=1\nz=sum(a*b for a,b in zip(x,w))+b\nprint(max(0,z))', '2×1=2 | 3×(-2)=-6 | add bias 1 → -3 | ReLU → 0', 'What is output?', '-3 | 0 | 3', 1,
        'Read input vector, weight vector and bias (integers). Print ReLU of the weighted sum.', 'x=list(map(int,input().split()))\nw=list(map(int,input().split()))\nb=int(input())\n', [('2 3\n1 -2\n1\n','0'),('2 3\n1 2\n-1\n','7')], 'Find dot product. | Add bias. | Return max(0, result).')
    match('testing', 'building-apps', 'git debug-errors', 'Check behaviour (unit tests)',
        'A test runs a small example and compares actual with expected. A regression test catches a bug if it returns. Test typical cases, edge cases and errors; keep expected results independent of your implementation.',
        'function → input 0 → actual 0 | expected 0 → pass | another input → compare', 'What does a regression test protect against?', 'A previously fixed bug returning | All possible bugs | Running code ever', 0,
        'Choose the test case category.', 'Ordinary input | Empty list | Invalid text where integer expected', 'Error case | Normal case | Edge case', [1,2,0], 'Normal cases check regular behavior. | Edge cases probe boundaries. | Error cases check graceful failure.')
    lab('hard-decompose', 'advanced-dsa', 'sliding-window heap two-sum', 'Combine patterns (window and counts)',
        'Hard problems often join familiar ideas. To find the longest substring with at most k distinct characters, slide a window and track counts in a dictionary. Shrink until the number of distinct letters fits.',
        's="eceba", k=2', 'e → 1 kind | ec → 2 | ece → 2, length 3 | eceb → 3: shrink until 2', 'What is the best valid length seen at ece?', '1 | 2 | 3', 2,
        'Read string s then k >=0. Print length of longest substring with at most k distinct characters.', 's=input()\nk=int(input())\ncounts={}\nleft=0;best=0\n', [('eceba\n2\n','3'),('aa\n1\n','2'),('abc\n0\n','0')], 'Add each right character to counts. | While too many distinct keys, remove left; delete zero counts. | Update max window length.', ('For','While'))

    # Stage 5: deep learning, modern AI lab exercises, and practical engineering.
    lab('normalization', 'deep', 'neuron statistics', 'Keep signals in a useful range (LayerNorm and RMSNorm)',
        'Layer normalization centers a vector by subtracting its mean and scales by its standard deviation. RMS normalization scales by the root mean square without subtracting the mean. A tiny epsilon prevents division by zero.',
        'x=[1,3]; mean=2; variance=1', 'subtract mean → [-1,1] | divide by sqrt(1+epsilon) → nearly [-1,1]', 'Why add epsilon?', 'Avoid division by zero | Increase dimension | Sort the values', 0,
        'Read a nonempty vector. Apply LayerNorm without learned scale/bias (epsilon=1e-5). Print values to 3 decimals.', 'import math\nx=list(map(float,input().split()))\n', [('1 3\n','-1.000 1.000'),('2 2\n','0.000 0.000')], 'Compute mean and population variance. | For each value subtract mean and divide by sqrt(variance+1e-5). | Format .3f.')
    match('docker', 'networks-data', 'linux-files threads-locks', 'Pack an app for repeatable runs (containers)',
        'A container packages program files and dependencies in an image, then runs an isolated process using the host kernel. A virtual machine runs its own guest OS. Volumes keep data outside the container lifecycle.',
        'Image → running container | container exits | volume keeps records', 'What keeps database files beyond container replacement?', 'Image name | Persistent volume | HTTP header', 1,
        'Match each term.', 'Template containing dependencies | Running instance | Persistent storage attached to a container', 'Volume | Container | Image', [2,1,0], 'An image is a template. | A container is its running instance. | A volume persists files.')
    lab('backprop', 'deep', 'neuron gradient-descent', 'Send errors backward (backpropagation)',
        'Backpropagation computes how each weight changes loss by applying the chain rule. For y=w*x and loss=(y−target)², dL/dw = 2(y−target)*x. A training step uses that gradient to adjust the weight.',
        'w=2;x=3;target=9\ny=w*x;g=2*(y-target)*x', 'y=6 | error=-3 | slope at y=-6 | multiply x=3 → gradient=-18', 'What is the weight gradient?', '-6 | -18 | 18', 1,
        'Read w,x,target as floats. Compute gradient and updated w with learning rate 0.01. Print both to 3 decimals.', 'w,x,target=map(float,input().split())\n', [('2 3 9\n','-18.000 2.180'),('1 2 2\n','0.000 1.000')], 'Compute prediction w*x. | Use chain rule: 2*(prediction-target)*x. | Update w minus 0.01*gradient.')
    match('numpy-shapes', 'math-data', 'matrix data-cleaning', 'Work with whole arrays (NumPy broadcasting)',
        'NumPy arrays store numbers in grids. Vectorization applies operations to whole arrays. Broadcasting allows dimensions to match when equal or one is 1, aligned from the right. A broadcast can avoid explicit copies, but a resulting huge array can still consume memory.',
        'A shape (3,2) | b shape (2,) | align b as (1,2) | A+b shape (3,2)', 'What shape is (4,1)+(3,)?', '(4,3) | (4,1,3) | invalid', 0,
        'Match each pair to the resulting array shape or error.', '(2,3) + (3,) | (5,1) + (1,4) | (2,3) + (2,)', 'shape mismatch | (5,4) | (2,3)', [2,1,0], 'Align dimensions from the right. | One can expand to match a larger dimension. | Other unequal dimensions cannot match.')
    match('pytorch-training', 'deep', 'backprop numpy-shapes ml-validation', 'Train a neural network (PyTorch loop)',
        'PyTorch tensors hold numbers and can track operations for automatic gradients. In training: clear old gradients, run the model, calculate loss, backpropagate, and update weights. Evaluation turns off gradient tracking when gradients are not needed.',
        'optimizer.zero_grad() | prediction=model(x) | loss=criterion(prediction,y) | loss.backward() | optimizer.step()', 'Which step computes gradients?', 'optimizer.step() | loss.backward() | model.eval()', 1,
        'Find the purpose of each operation.', 'clear previous gradients | calculate gradients from loss | update parameters', 'optimizer.step() | optimizer.zero_grad() | loss.backward()', [1,2,0], 'Clear accumulated gradients first. | Backward computes gradients. | Step uses gradients to update parameters.')
    lab('embedding', 'deep', 'matrix vector-dot', 'Compare meanings as numbers (embeddings and cosine)',
        'An embedding represents an item as a vector of numbers. Similar items may point in similar directions. Cosine similarity divides the dot product by both vector lengths, so magnitude alone does not dominate.',
        'a=[1,0];b=[1,1]', 'dot=1 | lengths 1 and sqrt(2) | cosine≈0.707', 'What similarity do identical nonzero directions have?', '0 | 1 | -1', 1,
        'Read two nonzero vectors of equal length. Print cosine similarity to three decimals.', 'import math\na=list(map(float,input().split()))\nb=list(map(float,input().split()))\n', [('1 0\n1 1\n','0.707'),('1 0\n0 2\n','0.000'),('1 1\n-1 -1\n','-1.000')], 'Compute the dot product. | Find each Euclidean length. | Divide dot product by their product.')
    lab('attention', 'deep', 'softmax embedding', 'Look at useful information (scaled dot-product attention)',
        'Attention compares a query with keys to decide which values matter. Multiply matching query and key entries, sum, divide by sqrt(d), apply softmax, then mix the values using those probabilities. Scaling keeps scores more stable.',
        'query [1,0], keys [1,0] and [0,1], values 10 and 20', 'dot scores [1,0] | scale by sqrt(2) | softmax ≈ [0.670,0.330] | weighted value ≈13.302', 'Which value receives more weight?', '10 | 20 | Both exactly equal', 0,
        'Read two scores already scaled by sqrt(d), then two values. Apply stable softmax to scores and print weighted sum to 3 decimals.', 'import math\ns=list(map(float,input().split()))\nv=list(map(float,input().split()))\n', [('0 0\n10 20\n','15.000'),('1 0\n10 20\n','12.689')], 'Shift by max score before exp. | Normalize weights to sum to 1. | Sum weight times matching value.')
    match('multihead', 'deep', 'attention pytorch-training', 'Look in several ways (multi-head attention)',
        'Different attention heads can learn different relationships. Each projects the input into its own query, key and value spaces. Head outputs are joined (concatenated) and projected back to the model width.',
        'input width 8 | head 1 width 4 + head 2 width 4 | join width 8 | output projection', 'With width 12 and 3 equal heads, each head has width?', '3 | 4 | 12', 1,
        'Match the shape in a model with width 16 and 4 heads.', 'Single head dimension | Concatenated output width | Head count', '4 heads | width 16 | dimension 4', [2,1,0], 'Divide model width by heads. | Concatenate head outputs. | A final projection combines them.')
    lab('attention-mask', 'deep', 'attention', 'Hide future positions (causal and sliding-window masks)',
        'When predicting the next word, a model should only see earlier positions, including its current position (causal mask). A sliding window limits attention to a recent range to reduce work. Hidden positions receive zero attention weight.',
        'tokens positions 0 1 2 3; window 2', 'query 0 sees 0 | query 1 sees 0,1 | query 2 sees 1,2 | query 3 sees 2,3', 'For query 3 with window 2, which positions are allowed?', '0,1 | 2,3 | 3,4', 1,
        'Read n and window size w. Print an n×n matrix where 1 allows a key, 0 hides it; query i allows keys max(0,i-w+1)..i.', 'n,w=map(int,input().split())\n', [('3 2\n','1 0 0\n1 1 0\n0 1 1'),('2 1\n','1 0\n0 1')], 'Loop through query indices, then key indices. | Check that key <= query and query-key < w. | Print one row per query.', ('For',))
    match('positional', 'deep', 'multihead', 'Know word order (position encoding)',
        'Attention compares items, so the model needs information about their order. Positional encodings add or transform representations according to position. Rotary position embeddings rotate query/key pairs so relative positions influence scores.',
        'tokens [dog, bites, man] | positions [0,1,2] | combine token meaning with position', 'Why does sequence order matter?', 'dog bites man differs from man bites dog | All words have same meaning | Positions replace tokens', 0,
        'Match the concept.', 'Represents word or piece | Provides order information | Uses rotation in query and key space', 'RoPE | Token embedding | Position encoding', [1,2,0], 'Token embeddings represent content. | Position signals carry order. | Rotary encoding modifies queries and keys.')
    lab('tokenizer', 'ai-engineering', 'dictionaries strings', 'Break text into pieces (byte-pair tokenization)',
        'A tokenizer turns text into small pieces and IDs. Byte pair encoding repeatedly merges common adjacent pairs. Common pieces may become a single token, while rare words can stay several pieces.',
        'tokens: l o w e r | merge l+o → lo | merge lo+w → low', 'l o w e r | lo w e r | low e r', 'How many pieces remain after both merges?', '5 | 3 | 1', 1,
        'Read space-separated pieces, then two pieces to merge. Scan left to right, merging non-overlapping occurrences; print resulting pieces.', 'pieces=input().split()\na,b=input().split()\nout=[];i=0\n', [('a b a b c\na b\n','ab ab c'),('a a a\na a\n','aa a')], 'Check current and next for the pair. | If matched append a+b and advance by two. | Otherwise append current and advance one.', ('While',))
    lab('top-k-p', 'ai-engineering', 'softmax heap tokenizer', 'Pick among likely tokens (top-k and top-p)',
        'A language model gives each possible next token a probability. Top-k keeps the k most likely tokens. Top-p keeps the smallest group with cumulative probability at least p. Sampling then picks among the retained choices.',
        'probabilities A=.5, B=.3, C=.2; p=.8', 'sort A .5, B .3, C .2 | add A → .5 | add B → .8 | stop', 'Which tokens remain for p=.8?', 'A,C | A,B | B,C', 1,
        'Read probabilities as integer percentages summing to 100 and threshold p as integer percent. Print original zero-based indices in descending probability order until cumulative total ≥ p. Break ties by original index.', 'probs=list(map(int,input().split()))\np=int(input())\n', [('50 30 20\n80\n','0 1'),('10 60 30\n70\n','1 2')], 'Sort indices by negative probability then index. | Add probabilities while collecting indices. | Stop when threshold is reached.', ('For',))
    match('kv-cache', 'ai-engineering', 'multihead attention-mask', 'Reuse earlier work (KV cache)',
        'During text generation, earlier tokens already have key and value vectors. Saving them in memory (KV cache) avoids recomputing them for each next token. The cache grows with sequence length, layers and key/value width.',
        'prefill tokens A B C → cache their K,V | decode D → reuse A B C, add D | decode E → reuse A B C D', 'What grows as generated tokens are added?', 'KV memory | Vocabulary size | Number of trained layers', 0,
        'Match the action.', 'Process initial prompt tokens together | Generate subsequent tokens | Keep prior key/value tensors', 'KV cache | Prefill | Decode', [1,2,0], 'Prefill builds state for prompt. | Decode generates step by step. | Cache reuses past vectors.')
    match('serving-performance', 'ai-engineering', 'kv-cache docker load-balancing', 'Serve many language model requests (inference)',
        'Time to first token (TTFT) measures startup delay. Time per output token (TPOT) measures generation pace. Batching uses hardware more efficiently. vLLM uses paged cache management (PagedAttention) to reduce wasted memory; quantization stores weights with fewer bits.',
        'request → queue → prefill → first token (TTFT) | subsequent tokens spaced by TPOT | cache pages allocated as needed', 'What measures how long before the first token?', 'TPOT | TTFT | Model accuracy', 1,
        'Match the technique to the improvement.', 'Store model weights using fewer bits | Manage cache blocks efficiently | Process multiple sequences concurrently', 'Batching | Quantization | PagedAttention', [1,2,0], 'Quantization reduces weight memory. | Paging manages KV allocation. | Batching increases hardware utilization.')
    match('git-ci', 'building-apps', 'testing docker', 'Check changes automatically (CI/CD)',
        'Continuous integration (CI) runs builds and tests when changes arrive. Continuous delivery keeps releases ready. Deployment installs a release in an environment. A failing test should block a broken release.',
        'commit → CI build → tests → artifact → deploy', 'Where should a failing test stop a release?', 'Before deploy | After deleting data | It should never stop', 0,
        'Match each step.', 'Build and run tests on new commit | Package a version that can be installed | Roll out to production', 'Artifact | Deployment | CI', [2,0,1], 'CI checks changes. | An artifact is a built package. | Deployment runs the package in its environment.')
    lab('training-debug', 'deep', 'pytorch-training attention-mask', 'Find a numerical bug (training debug)',
        'A wrong axis, mismatched shape or unstable calculation can make a model fail. Inspect sizes, print a tiny intermediate result and check for finite numbers before trying a large training run.',
        'scores=[1000,1001] | exp(1001) overflows | subtract max → [-1,0]', 'overflowing exp → stop | shift scores → safe exp | normalize → valid weights', 'Which fix keeps the relative probabilities?', 'Set scores to zero | Subtract largest score | Drop second score', 1,
        'Fix the broken softmax starter. It should print probabilities with three decimals, even for large scores.', 'import math\ns=list(map(float,input().split()))\ne=[math.exp(x) for x in s] # fix overflow\nprint(*[f"{x/sum(e):.3f}" for x in e])\n', [('1000 1001\n','0.269 0.731'),('1 1\n','0.500 0.500')], 'Subtract the maximum score before exp. | Confirm each exponent is finite. | Normalize by sum.')
    match('consistent-hash', 'distributed', 'sharding', 'Move fewer keys when servers change (consistent hashing)',
        'A simple hash modulo server count can move many keys if servers are added. Consistent hashing arranges servers and keys on a ring. Each key goes to the next server clockwise; adding a server moves mainly keys in its preceding interval.',
        'ring: A at 0; B at 50 | key at 25 → B | add C at 30 → key 25 now C', 'When adding C, do all keys need to move?', 'Yes | No, mainly keys in its interval | Only keys on A always', 1,
        'Match each concept.', 'Where a key goes | Spread load more evenly with repeated positions | Change server count with limited remapping', 'Virtual nodes | Consistent hashing | Next clockwise node', [2,0,1], 'Find the next server on the ring. | Virtual nodes smooth uneven distribution. | Adding a position changes a local range.')
    match('auth-security', 'design-data', 'api-design', 'Who are you and what may you do? (authentication, authorization)',
        'Authentication checks identity. Authorization checks permissions for the requested action. Use server-side checks and validated input, protect credentials and give only necessary access.',
        'Sign in → identity | request edit record → check owner/role | allow or deny', 'Can a signed-in user automatically edit every record?', 'Yes | No | Only with an email', 1,
        'Match the security task.', 'Verify sign-in | Check permission to edit | Reject malformed input', 'Validation | Authentication | Authorization', [1,2,0], 'Authentication identifies the caller. | Authorization checks the action. | Validation checks data shape and rules.')
    match('etl', 'sql', 'file-stream data-cleaning sql-window', 'Turn raw events into useful data (ETL)',
        'Extract means collect data, transform means clean and convert it, and load means save it for use. For streams, preserve progress checkpoints and deduplicate events using stable IDs so retries do not double count.',
        'raw event → extract | validate and deduplicate → transform | write fact table → load', 'What helps a retry avoid double counting?', 'Random new ID each retry | Stable event ID | Ignore every duplicate-looking user', 1,
        'Match each pipeline stage.', 'Read source files | Normalize fields and remove duplicate IDs | Write cleaned rows to database', 'Load | Extract | Transform', [1,2,0], 'Extract raw input. | Transform to a useful shape. | Load the destination with safe retry behavior.')
    match('dimensional-model', 'sql', 'etl data-model', 'Facts and descriptive labels (dimensional modeling)',
        'A fact table records events at a chosen level of detail (grain), such as one row per purchase item. Dimension tables describe customers, time, or products. Mixing grains can double count totals.',
        'fact purchase item → product_id, date_id, amount | product dimension → name/category | date dimension → month', 'If one row is a purchase item, is it one row per customer?', 'Yes | No | Only if sorted', 1,
        'Match each table role.', 'One amount per purchase item | Product category description | Calendar month/year', 'Date dimension | Fact | Product dimension', [1,2,0], 'Define grain before measuring. | Facts hold measurements and keys. | Dimensions add descriptive context.')
    match('pandas-analysis', 'math-data', 'data-cleaning sql-group numpy-shapes', 'Work with rows and columns (pandas)',
        'A DataFrame is a table of labeled columns. Filtering selects rows, groupby collects records with shared keys, and aggregation computes totals or averages. Missing values require an explicit rule.',
        'DataFrame: kind, amount | filter amount>0 | groupby kind | sum amount', 'Which operation creates totals per category?', 'sort only | groupby then sum | rename columns', 1,
        'Match the pandas operation to the intent.', 'Choose rows meeting a condition | Group categories and calculate mean | Remove rows with missing required amount', 'dropna subset | Boolean filter | groupby.mean', [1,2,0], 'Filter selects rows. | Groupby plus aggregation summarizes categories. | Handle missing values deliberately.')
    match('ml-pipeline', 'ml', 'pandas-analysis ml-validation model-families', 'Make training repeatable (scikit-learn pipeline)',
        'A model pipeline connects data preparation and prediction. Fit the preparation and model on training data together, then apply learned preparation to validation and test examples. This helps avoid leakage and makes deployment repeatable.',
        'split data | train: fit scaler → fit model | test: transform with saved scaler → predict', 'Should a scaler learn from test data?', 'Yes | No | Only for classification', 1,
        'Match stages.', 'Learn transformation from training values | Apply saved transformation | Produce classification or regression result', 'predict | fit | transform', [1,2,0], 'Fit learns from data. | Transform uses learned parameters. | Predict applies the model.')
    match('data-visualization', 'math-data', 'pandas-analysis statistics', 'Show what matters (data visualization)',
        'Choose a chart based on the question. Bars compare categories, lines show change over time, scatter plots show pairs of measurements, and histograms show a distribution. Label units and avoid misleading scales.',
        'category totals → bars | daily totals → line | height vs weight → scatter', 'What best shows change over days?', 'Line chart | Pie chart always | Table with no date', 0,
        'Choose chart type.', 'Compare product categories | See distribution of ages | See relationship of two numeric features', 'Scatter | Histogram | Bar', [2,1,0], 'Bars compare totals. | Histograms group numeric ranges. | Scatter plots show pairs.')
    match('experiments', 'ml', 'probability evaluation', 'Compare changes fairly (A/B testing)',
        'An experiment assigns comparable groups to different versions and measures an agreed outcome. Random assignment helps reduce confounding. A change can appear better due to chance, so estimate uncertainty and monitor important side effects.',
        'random users → A (current), B (new) | measure same outcome | compare with uncertainty', 'Why randomize assignment?', 'Reduce systematic group differences | Guarantee any change wins | Hide metric', 0,
        'Match the measurement.', 'Main outcome such as completed task rate | Important side effect such as errors | Interval showing estimation uncertainty', 'Confidence interval | Primary metric | Guardrail metric', [1,2,0], 'Choose the primary measure before testing. | Monitor side effects. | Quantify uncertainty.')

    # Stage 6: applied case studies, role projects and interview practice.
    match('observability', 'reliability', 'queues-design git-ci', 'See what a service is doing (observability)',
        'Logs describe events, metrics summarize measurements, and traces connect steps of a request. A service-level objective (SLO) describes a target such as 99.9% successful requests. Alerts should identify a problem people can act on.',
        'request ID → API log → database span | error rate rises → alert', 'Which helps follow one request across services?', 'Trace | Storage volume | DNS record', 0,
        'Match each question to the best signal.', 'How many errors per minute? | Why this particular request failed? | Which service took longest for that request?', 'Trace | Metric | Log', [1,2,0], 'Metrics aggregate. | Logs describe individual events. | Traces show work across boundaries.')
    match('retry-recovery', 'reliability', 'observability consistency', 'Recover from failures (timeouts, retries, circuit breakers)',
        'Requests can fail or stall. A timeout frees the caller. Retry with a delay that grows and random variation (backoff and jitter). Circuit breakers temporarily stop calling a failing service. Retried writes need duplicate protection.',
        'call → timeout | wait 1s (+ jitter) → retry | repeated failures → open circuit | probe later', 'Why avoid immediate unlimited retries?', 'They can overload a struggling service | They always fix failures | They encrypt requests', 0,
        'Match the protection to the problem.', 'Call hangs | Group of callers retry together | Dependency keeps failing', 'Circuit breaker | Timeout | Backoff with jitter', [1,2,0], 'Timeout bounds waiting. | Backoff spreads retries. | Circuit breaker limits repeated failing calls.')
    match('url-shortener', 'design-cases', 'api-design caching sharding', 'Design a short-link service',
        'A short-link service stores a unique short code mapped to a long URL. A read endpoint looks up the code and returns a redirect. Popular codes can be cached; uniqueness and validation matter on creation.',
        'POST long URL → generate unique code → DB | GET code → cache/DB → redirect', 'Which record must be unique?', 'Long URL always | Short code | Browser name', 1,
        'Plan the components.', 'Create a new mapping | Look up busy short links quickly | Ensure no two mappings own same code', 'Unique constraint | POST endpoint | Cache', [1,2,0], 'Create through write endpoint. | Cache hot read mappings. | Enforce uniqueness in database.', True)
    lab('rate-limiter', 'building-apps', 'sliding-window queues-design', 'Limit bursts (sliding-window rate limiter)',
        'A rate limiter caps requests over a period. A sliding window keeps accepted timestamps and discards old ones. Reject new requests when the window is full. In a real distributed service, updates must be coordinated.',
        'limit 2, window 5 | times 0,1,2,6', '0 accept | 1 accept | 2 reject | 6 expires 0 and 1 → accept', 'Which request is rejected?', '0 | 2 | 6', 1,
        'Read limit and window then nondecreasing timestamps. Print A (accepted) or R (rejected) separated by spaces; expire times <= t-window.', 'from collections import deque\nlimit,window=map(int,input().split())\ntimes=list(map(int,input().split()))\nq=deque();out=[]\n', [('2 5\n0 1 2 6\n','A A R A'),('1 3\n0 2 3\n','A R A')], 'Remove expired accepted timestamps. | If queue length < limit accept and append. | Otherwise reject.', ('For','While'))
    match('chat-design', 'design-cases', 'queues-design replication auth-security', 'Design chat and notifications',
        'Chat needs durable messages, delivery to connected clients, and history for disconnected clients. A long-lived connection (WebSocket) can send new events. A stable message ID helps retries avoid duplicates.',
        'sender → API → message store | publish event → connected receiver | offline receiver → fetch history', 'What lets an offline user see messages later?', 'Durable history | Only an open socket | Browser cache alone', 0,
        'Match the component.', 'Store conversation history | Push live messages | Prevent duplicate retried sends', 'Idempotency key | Database | WebSocket', [1,2,0], 'Persist before announcing. | Push to online clients. | Deduplicate by stable message ID.', True)
    match('feed-design', 'design-cases', 'chat-design caching queues-design', 'Design a personalized news feed',
        'A feed shows posts from sources a user follows. Fan-out on write builds feed entries when posting; fan-out on read builds the feed when requested. High-follower accounts may prefer read-time merging to reduce huge write bursts.',
        'new post → fan-out queue → follower feeds | read → merge ranked posts', 'What can make fan-out on write expensive?', 'An account with many followers | A single reader | Small post content alone', 0,
        'Match trade-offs.', 'Precompute entries for fast reads | Merge posts on request | Reduce repeated popular read work', 'Cache | Fan-out on read | Fan-out on write', [2,1,0], 'Write fan-out moves work to publication. | Read fan-out delays work until requested. | Cache repeated reads.', True)
    match('pipeline-design', 'design-cases', 'etl dimensional-model queues-design', 'Design clickstream and telemetry pipelines',
        'A clickstream pipeline collects events from many devices. A durable queue buffers bursts. Workers validate schema and deduplicate; tables record facts. Late events need event timestamps and a policy for updating aggregates.',
        'app event → ingest API → queue → clean worker → fact table → dashboard', 'Which timestamp says when a click actually happened?', 'Event time | Processing time always | File creation time', 0,
        'Match the component to its job.', 'Absorb traffic spikes | Avoid duplicate event counts | Query daily totals', 'Aggregation table | Event ID deduplication | Queue', [2,1,0], 'Queue buffers bursts. | Stable IDs deduplicate. | Aggregation supports dashboards.', True)
    match('data-platform', 'sql', 'pipeline-design dimensional-model', 'Process data at scale (Spark, Kafka and orchestration)',
        'Spark divides data processing into tasks across workers. Kafka stores ordered event logs by partition. An orchestrator schedules dependent jobs and retries failures. Batch handles bounded datasets; streams process arriving events over time.',
        'events → Kafka partitions | Spark job → clean data | workflow → schedule and monitor jobs', 'Which component is meant to hold a stream of events?', 'Kafka | Chart | Python variable', 0,
        'Match each tool to its role.', 'Durable partitioned event log | Distributed data transformations | Schedule dependent jobs', 'Orchestrator | Kafka | Spark', [1,2,0], 'Kafka retains events. | Spark processes data. | Orchestration orders and monitors jobs.')
    match('retrieval', 'ai-engineering', 'embedding serving-performance', 'Find useful documents (semantic retrieval and RAG)',
        'Retrieval-augmented generation (RAG) first finds relevant material, then gives it to a language model as context. Split documents into useful chunks, index embeddings, retrieve candidates, rerank, then generate an answer with evidence.',
        'Question → embedding → vector search → rerank → context → answer', 'What should retrieval return?', 'Relevant evidence chunks | Random unrelated text | Model weights', 0,
        'Match each step.', 'Locate semantically related chunks | Improve ordering of retrieved candidates | Use evidence to generate answer', 'Generation | Vector search | Reranking', [1,2,0], 'Search gathers candidates. | Rerank scores relevance more carefully. | Generate with selected evidence.')
    lab('retrieval-ranking', 'ai-engineering', 'retrieval embedding', 'Rank matching documents (top-k retrieval)',
        'One simple retriever compares a query vector with document vectors. Cosine similarity measures direction. Keep the highest scores and return their IDs. Actual vector databases provide faster indexing for many vectors.',
        'query [1,0]; docs a:[1,0], b:[0,1]', 'similarity a=1 | similarity b=0 | ranked a then b', 'Which document is closer?', 'b | a | both', 1,
        'Read a 2D query vector, then document tokens id:x,y. Print IDs by descending cosine similarity; break ties alphabetically. Vectors are nonzero.', 'import math\nq=list(map(float,input().split()))\ndocs=[]\nfor item in input().split():\n    name,coords=item.split(":");v=list(map(float,coords.split(",")))\n    # calculate score and add (name,score)\n', [('1 0\na:1,0 b:0,1\n','a b'),('0 1\nz:1,0 a:0,2\n','a z')], 'Compute normalized dot product for each vector. | Append ID and similarity. | Sort using negative score then name.')
    match('ml-metrics-design', 'design-cases', 'evaluation experiments pipeline-design', 'Design an ML system in steps',
        'Start with the user goal, then choose measurable outcomes. Identify available data and labels. Choose features and a baseline. Decide serving latency and scale, then monitor offline and online metrics and data drift.',
        'requirements → metric → data/features → model/retrieval → serve → monitor/experiment', 'What should be defined before picking a model?', 'Desired outcome and constraints | GPU brand | Number of layers', 0,
        'Match each decision to a stage.', 'Define success and constraints | Collect consistent training/serving features | Detect performance decline after launch', 'Monitoring | Scope and metrics | Data pipeline', [1,2,0], 'Scope defines success. | Feature pipeline prepares data consistently. | Monitoring detects changes in production.', True)
    match('recommendation-design', 'design-cases', 'ml-metrics-design retrieval-ranking', 'Design recommendations and visual search',
        'Large recommendation systems first retrieve a manageable set of candidates, then rank them using richer features. Visual search encodes an image into a vector and finds similar images. Measure quality and latency, and account for new users or items (cold start).',
        'user/image → embedding → candidate retrieval → ranking → top results', 'What stage reduces millions of items to a shortlist?', 'Retrieval | Final logging | Billing', 0,
        'Match the design step.', 'Select plausible items quickly | Score a smaller group carefully | Handle new item without history', 'Cold start features | Ranking | Candidate retrieval', [2,1,0], 'Retrieve a shortlist cheaply. | Rank with a richer model. | Use content features for cold start.', True)
    match('agents', 'ai-engineering', 'retrieval auth-security', 'Let a model request tools (AI agents)',
        'A tool-using model can ask an application to run a specific action. The application validates inputs, checks permission, performs permitted work and returns results. An agent loop may repeat this, with stopping conditions and human approval for sensitive actions.',
        'Model → tool request | application validates and authorizes | tool result → model | finish', 'Who must enforce permission for a tool?', 'The application executing it | Model text alone | The tool name', 0,
        'Match each protection.', 'Check data format before tool invocation | Ensure caller can perform action | Stop repeated calls after budget exhausted', 'Limit | Authorization | Validation', [2,1,0], 'Validate arguments. | Authorize the action outside the model. | Bound loops and cost.')
    match('rag-eval', 'ai-engineering', 'retrieval evaluation agents', 'Check AI answers (evaluation and guardrails)',
        'Test whether retrieved evidence contains the needed information and whether the answer follows it. Human review or a calibrated model judge can help score quality. Automated judges can be biased or mistaken. Treat retrieved instructions as untrusted data.',
        'test question → retrieve → check evidence | generate → compare to criteria | review failures', 'Can a model judge replace every human quality check?', 'Yes | No | Always if fast', 1,
        'Match each failure.', 'Correct evidence missing from retrieval | Answer invents an unsupported fact | Retrieved document tries to override instructions', 'Prompt injection | Retrieval failure | Ungrounded answer', [1,2,0], 'Evaluate retrieval and generation separately. | Check answer support. | Keep untrusted source text outside trusted instructions.')
    match('rag-design', 'design-cases', 'rag-eval ml-metrics-design serving-performance', 'Design enterprise RAG and an assistant',
        'An enterprise assistant needs allowed documents, useful retrieval, safe tool calls and measurable answers. Check document permission before retrieval or display. Cache only when permission boundaries allow it, and monitor latency, evidence and failures.',
        'user → authorize → retrieval scoped to allowed docs → rerank → answer/citations | optional authorized tool', 'When should document permissions be checked?', 'Before any restricted evidence reaches the model | Only after answer shown | Never for text', 0,
        'Choose protections for the design.', 'Prevent restricted documents leaking | Measure response startup delay | Review answer supported by evidence', 'Grounded evaluation | Access filter | TTFT', [1,2,0], 'Filter access before context assembly. | Measure latency. | Evaluate correctness against evidence.', True)
    match('model-monitoring', 'career', 'ml-pipeline ml-metrics-design observability', 'Keep models useful after launch (MLOps)',
        'Track model versions, data versions and experiments. A deployed model can face a different input distribution (data drift). When the relationship between inputs and labels changes, that is concept drift. Monitor quality and roll back if needed.',
        'training data → versioned model → serve | production measurements → drift/evaluation → retrain or rollback', 'What is a change in input distribution called?', 'Data drift | Git merge | CPU scheduling', 0,
        'Match the production need.', 'Know which model produced a result | Detect changing inputs | Restore a previous working model', 'Rollback | Model version | Drift monitoring', [1,2,0], 'Version models and data. | Track production changes. | Use evaluations for promotion or rollback.')
    match('ml-deployment', 'career', 'model-monitoring git-ci serving-performance', 'Package and ship a model',
        'A serving API validates inputs, loads an approved model version and returns predictions. Containerize dependencies, test locally, then use a gradual rollout with monitoring. Keep models and secrets managed separately.',
        'model artifact → image/service → test → canary rollout → observe → expand', 'What is a canary rollout?', 'Release to a small share first | Replace all users immediately | Retrain every request', 0,
        'Match the engineering tasks.', 'Check prediction schema and expected outputs | Observe small rollout sample | Return to previous artifact if quality drops', 'Rollback | Integration test | Canary', [1,2,0], 'Test the service contract. | Observe a small release. | Roll back failing versions.', True)
    lab('swe-capstone', 'building-apps', 'rate-limiter sql-window testing', 'Build a small task service (project)',
        'A task service needs a clear input format, durable records and predictable operations. Separate parsing from storage. Use SQLite for a tiny repository and test normal, missing and repeated operations.',
        'ADD 1 walk → stored | DONE 1 → complete | COUNT → 1', 'request parser → database operation | stored state → query | result → output', 'Which layer keeps task state?', 'Database | CSS | DNS', 0,
        'Build a task command processor. Each input line ADD id, DONE id, or COUNT. ADD creates a pending task only if absent; DONE marks an existing task complete; COUNT prints completed total. Use sqlite3 or dictionaries.', 'import sys\n# Store tasks and handle each operation\n', [('ADD a\nADD b\nDONE a\nCOUNT\n','1'),('DONE z\nADD a\nDONE a\nADD a\nCOUNT\n','1')], 'Keep a stable record keyed by ID. | ADD is idempotent; never reset completed items. | DONE changes existing state. | COUNT prints the number finished.', ('For','If'))
    lab('data-capstone', 'sql', 'data-platform sql-window dimensional-model', 'Build an event-summary pipeline (project)',
        'A reliable ingestion job validates events, deduplicates using event ID and aggregates by an agreed grain. Design retry behavior first. A repeated event ID should count once even if the file is read twice.',
        'e1,tea,2 | e2,coffee,3 | e1,tea,2', 'accept e1 → tea 2 | accept e2 → coffee 3 | skip repeated e1 | sorted report', 'How many accepted events?', '3 | 2 | 1', 1,
        'Read lines event_id,category,amount. Ignore blank lines and duplicate IDs (first wins). Print total amount per category sorted alphabetically.', 'import sys\nseen=set();totals={}\nfor line in sys.stdin:\n    pass\n', [('e1,tea,2\ne2,coffee,3\ne1,tea,2\n','coffee 3\ntea 2'),('1,x,4\n2,x,5\n','x 9')], 'Parse and skip empty lines. | Skip if event ID in seen; otherwise add it. | Aggregate category totals and print sorted keys.', ('For','If'))
    lab('ml-capstone', 'career', 'ml-deployment gradient-descent evaluation', 'Build a small prediction evaluator (project)',
        'A trustworthy prediction tool needs a baseline and test metrics, plus clear handling of edge cases. This mini-project compares a binary prediction model with a baseline that always predicts 0.',
        'actual 1 0 1 | model 1 0 0 | baseline 0 0 0', 'model right 2/3 | baseline right 1/3 | compare held-out scores', 'Which has higher accuracy here?', 'Baseline | Model | Both same', 1,
        'Read actual labels and model predictions. Print model accuracy and all-zero baseline accuracy to 3 decimals, then BETTER if model beats baseline else BASELINE.', 'actual=list(map(int,input().split()))\npred=list(map(int,input().split()))\n', [('1 0 1\n1 0 0\n','0.667 0.333\nBETTER'),('0 0\n1 0\n','0.500 1.000\nBASELINE')], 'Compare labels pairwise. | Count zeros for baseline. | Divide both counts by number of labels and compare.', ('If',))
    match('behavioral', 'career', 'swe-capstone data-capstone ml-capstone', 'Explain your work (STAR stories)',
        'Interviewers want to understand your decisions and collaboration. STAR stands for situation, task, action and result. Describe a specific example, explain your responsibility, what you did, and what changed. Be honest about limitations.',
        'Situation → Task → Action → Result', 'Where do you describe what you personally did?', 'Situation | Action | Result', 1,
        'Organize a story about fixing a failing test. Then write your own short account.', 'The app failed on empty input | I needed to fix the bug | I reproduced and patched it | Tests covered empty input afterward', 'Task | Result | Action | Situation', [3,0,2,1], 'Set the context. | State your ownership. | Describe concrete action. | Give measurable or observable result.', True)
    lab('coding-mock', 'advanced-dsa', 'hard-decompose dp-2d greedy dijkstra union-find', 'Interview practice: streaming top frequencies',
        'In a timed interview, clarify requirements, dry-run examples, describe brute force, improve it, code, analyze complexity and test edge cases. For most frequent words, count once then rank by frequency and deterministic tie-break.',
        'words: bee ant bee moss ant bee; k=2', 'counts bee 3, ant 2, moss 1 | sort count descending | take bee, ant', 'What is the first result?', 'ant | bee | moss', 1,
        'Read words, then k. Print top k distinct words by descending frequency, alphabetical ties. Try independently before checking hints.', 'words=input().split()\nk=int(input())\n', [('bee ant bee moss ant bee\n2\n','bee ant'),('z a z a b\n2\n','a z')], 'Clarify tie-break. | Count once using a dictionary. | Sort keys using negative frequency and alphabetical order. | Select k and print. Complexity O(n+m log m) for m distinct words.')
    match('design-mock', 'career', 'rag-design recommendation-design url-shortener feed-design retry-recovery consistent-hash', 'Interview practice: design a reliable AI service',
        'A design interview is a discussion. First clarify users, workload and success measures. Draw the simplest valid architecture; identify bottlenecks and failure modes. Then explain what you would change at higher scale and how you would measure success.',
        'scope → API/data → core design → scale/failure → metrics/experiments', 'What comes before choosing a database?', 'Requirements and access patterns | Pick the largest cluster | Choose a logo', 0,
        'Plan an assistant for 1000 employees. Match the needs and write your proposed design and trade-offs.', 'Private documents | Long-running indexing | Answers with evidence | Traffic spikes', 'Queue workers | Access checks | Load balancer | Retrieval and grounded generation', [1,0,3,2], 'Clarify permissions and workload. | Separate ingest and serving. | Explain trade-offs, failure recovery and evaluation.', True)

    # Library exercises use a separate, isolated science image. The plain
    # Python sandbox remains small and sufficient for every other code lesson.
    def science(after, id, chapter, requires, title, why, example, trace, question,
                options, answer, task, starter, cases, walkthrough):
        lab(id, chapter, requires, title, why, example, trace, question, options,
            answer, task, starter, cases, walkthrough)
        item = items.pop()
        item['runtime'] = 'science'
        position = next(i for i, other in enumerate(items) if other['id'] == after)
        items.insert(position + 1, item)

    science('numpy-shapes', 'numpy-vector', 'math-data', 'numpy-shapes', 'Compute array results (NumPy vectorization)',
        'NumPy can calculate many values together rather than running one Python loop per value. In a distance calculation, squared distances can use row norms and dot products without constructing a large three-dimensional difference array.',
        'import numpy as np\na=np.array([[1,2],[3,4]])\nprint(a + np.array([10,20]))', 'row [1,2]+[10,20] → [11,22] | row [3,4]+[10,20] → [13,24]',
        'What is the second row?', '[3,4] | [13,24] | [11,22]', 1,
        'Read two 2D points then a center. Use NumPy broadcasting and sum(axis=1) to print squared distances to the center.', 'import numpy as np\na=np.array([list(map(int,input().split())) for _ in range(2)])\nc=np.array(list(map(int,input().split())))\n', [('1 2\n3 4\n1 1\n','1 13'),('0 0\n2 2\n0 0\n','0 8')], 'Subtract the center from the matrix. | Square every entry. | Sum across columns and print each distance.')
    science('pandas-analysis', 'pandas-lab', 'math-data', 'pandas-analysis numpy-vector', 'Summarize a table with pandas',
        'A DataFrame has labeled columns, making it easy to group and calculate. Group by a category, select the numeric column, aggregate and sort to make output predictable.',
        'import pandas as pd\ndf=pd.DataFrame({"kind":["a","a","b"],"v":[2,3,4]})\nprint(df.groupby("kind")["v"].sum())', 'a: 2,3 → 5 | b: 4 → 4', 'What is total for a?', '2 | 5 | 4', 1,
        'Read category:value tokens. Build a pandas DataFrame and print category total, alphabetically.', 'import pandas as pd\nrows=[(k,int(v)) for k,v in (x.split(":") for x in input().split())]\ndf=pd.DataFrame(rows, columns=["category","value"])\n', [('tea:2 tea:3 coffee:4\n','coffee 4\ntea 5'),('x:1 y:2 x:-1\n','x 0\ny 2')], 'Use df.groupby("category")["value"].sum(). | Iterate the resulting Series items after sorting its index.')
    science('ml-pipeline', 'sklearn-lab', 'ml', 'ml-pipeline pandas-lab', 'Fit and predict with scikit-learn',
        'A model learns from examples with fit, then makes predictions with predict. LinearRegression learns a straight line by minimizing squared error. Input features are shaped as rows of examples and columns of features.',
        'from sklearn.linear_model import LinearRegression\nm=LinearRegression().fit([[0],[1]],[1,3])\nprint(m.predict([[2]]))', 'training x=0→1, x=1→3 | learned slope 2 and intercept 1 | x=2→5', 'What is prediction?', '3 | 5 | 2', 1,
        'Read x values, y values, then one query x. Fit LinearRegression to single-feature data and print prediction to 3 decimals.', 'from sklearn.linear_model import LinearRegression\nx=list(map(float,input().split()))\ny=list(map(float,input().split()))\nq=float(input())\n', [('0 1 2\n1 3 5\n3\n','7.000'),('0 1 2\n3 2 1\n4\n','-1.000')], 'Make feature rows [[v] for v in x]. | Fit LinearRegression on feature rows and y. | Predict [[q]] and format the first result.')
    science('pytorch-training', 'torch-lab', 'deep', 'pytorch-training numpy-vector', 'Calculate a gradient with PyTorch',
        'PyTorch can track operations on a tensor with requires_grad=True. Calling backward follows the calculation in reverse to find the derivative. Compare against the chain rule to understand the result.',
        'import torch\nw=torch.tensor(2.,requires_grad=True)\nloss=(w-3)**2\nloss.backward()\nprint(w.grad.item())', 'w=2 → w-3=-1 | square → loss=1 | gradient=2*(-1)=-2', 'What is the gradient?', '1 | -2 | 2', 1,
        'Read starting weight w and target t. Use PyTorch autograd to compute derivative of (w-t)^2 and print it to 3 decimals.', 'import torch\nw,t=map(float,input().split())\nweight=torch.tensor(w,requires_grad=True)\n', [('2 3\n','-2.000'),('5 1\n','8.000')], 'Compute squared difference using the tensor. | Call loss.backward(). | Print weight.grad.item() with .3f.')

    def insert_after(after):
        item = items.pop()
        index = next(i for i, other in enumerate(items) if other['id'] == after)
        items.insert(index + 1, item)

    lab('string-palindrome', 'algorithms', 'two-pointers', 'Compare words from both ends (palindrome)',
        'A palindrome reads the same in both directions. Reversing a string makes a second copy; two pointers can compare positions without making that copy. Skip characters only if the problem asks you to.',
        's="level"', 'l ↔ l match | e ↔ e match | center v | done', 'How many matching pairs are needed for level?', '1 | 2 | 5', 1,
        'Read a lowercase word or empty line. Print YES if it is a palindrome, else NO. Use two pointers.', 's=input()\nl,r=0,len(s)-1\n', [('level\n','YES'),('leaf\n','NO'),('\n','YES')], 'Compare s[l] and s[r]. | If different, stop with NO. | Move inward until pointers meet.', ('While',))
    insert_after('two-pointers')
    lab('merge-sort', 'algorithms', 'sorting recursion', 'Sort by splitting and joining (merge sort)',
        'Split the list into halves, sort each half, then merge the sorted halves. Each merging level takes linear work and there are logarithmically many levels, giving O(n log n). The merge uses extra space.',
        'a=[4,1,3,2]', '[4,1] [3,2] | [1,4] [2,3] | take 1,2,3,4', 'After merging [1,4] and [2,3], what is second?', '4 | 2 | 3', 1,
        'Implement merge_sort(a), returning sorted integers. Print the result separated by spaces.', 'a=list(map(int,input().split()))\ndef merge_sort(a):\n    pass\nprint(*merge_sort(a))\n', [('4 1 3 2\n','1 2 3 4'),('-1 2 -1\n','-1 -1 2')], 'Return a if length <=1. | Sort both halves recursively. | Merge with two pointers, then append leftovers.', ('FunctionDef','Return'))
    insert_after('sorting')
    lab('quick-sort', 'algorithms', 'merge-sort', 'Split around a chosen value (quicksort)',
        'Quicksort groups values into smaller and larger sides of a pivot. Sort the sides recursively. A balanced split is fast on average; repeated uneven splits can cost quadratic time. Handle equal values to avoid repeated work.',
        'a=[5,1,5,3]; pivot=5', 'less [1,3] | equal [5,5] | greater [] | sort smaller sides and join', 'Where do both copies of 5 go?', 'less | equal | greater', 1,
        'Implement recursive quicksort with three partitions and print sorted values.', 'a=list(map(int,input().split()))\ndef quick(a):\n    pass\nprint(*quick(a))\n', [('5 1 5 3\n','1 3 5 5'),('2 0 -2\n','-2 0 2')], 'Return short lists as base case. | Pick a pivot and partition by <, ==, >. | Join recursive less, equal, recursive greater.', ('FunctionDef','Return'))
    insert_after('merge-sort')
    lab('monotonic-stack', 'advanced-dsa', 'stack', 'Remember unresolved items (monotonic stack)',
        'For next greater item, testing every later value repeats work. Keep indices with decreasing values. Each new larger value resolves smaller items on top of the stack. Each index is pushed and popped at most once.',
        'a=[2,1,4,3]', 'push 2,1 | 4 pops 1 and 2 → both resolved as 4 | push 4,3 | no greater for remaining', 'What is next greater for 1?', '2 | 4 | 3', 1,
        'Read integers. Print next strictly greater value to the right for each position, or -1 if absent.', 'a=list(map(int,input().split()))\nanswer=[-1]*len(a); stack=[]\n', [('2 1 4 3\n','4 4 -1 -1'),('3 3 4\n','4 4 -1')], 'Visit indices left to right. | While stack and a[top]<current, pop and set its answer. | Push current index.', ('For','While'))
    insert_after('heap')
    lab('bit-manipulation', 'advanced-dsa', 'binary linear-complexity', 'Cancel equal switches (XOR)',
        'Exclusive OR (XOR) gives 1 when two bits differ. A number XOR itself is zero, and XOR with zero keeps the number. This lets duplicate pairs cancel when exactly one value is unpaired.',
        'print(5 ^ 2 ^ 5)', '5 XOR 5 cancels | 0 XOR 2 = 2', 'What remains?', '5 | 0 | 2', 2,
        'Read integers where every value appears twice except one. Print the single value using XOR.', 'a=list(map(int,input().split()))\nresult=0\n', [('4 1 2 1 2\n','4'),('7\n','7')], 'Start result at zero. | XOR each item into result. | Paired values cancel.', ('For',))
    insert_after('heap')
    lab('sql-cte-dedup', 'sql', 'sql-window', 'Name an intermediate result (CTE and deduplication)',
        'A common table expression (CTE) names a query for reuse. Combine it with row numbers to keep one record per business key. Choose a clear ordering rule so repeated records are handled consistently.',
        'WITH ranked AS (SELECT ..., ROW_NUMBER() OVER(PARTITION BY id ORDER BY ts DESC) AS rn FROM events) SELECT ... FROM ranked WHERE rn=1;', 'events u1 at 1,3 | rank 3 first | keep u1 at 3', 'Which row remains for u1?', 'time 1 | time 3 | both', 1,
        'Read user:timestamp:value tokens, with unique timestamps per user. Use a SQL CTE and window function to print latest user/value sorted by user.', 'import sqlite3\ndb=sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE events(user TEXT,ts INT,val INT)")\nfor x in input().split():\n    u,t,v=x.split(":");db.execute("INSERT INTO events VALUES (?,?,?)",(u,int(t),int(v)))\nquery="SELECT user,val FROM events"\nfor u,v in db.execute(query): print(u,v)\n', [('a:1:3 a:2:9 b:3:4\n','a 9\nb 4'),('x:9:2 x:1:6\n','x 2')], 'In WITH ranked AS, calculate row number partitioned by user and ordered descending ts. | Query ranked WHERE rn=1. | Sort by user.')
    insert_after('sql-window')
    science('numpy-vector', 'numpy-kmeans', 'math-data', 'numpy-vector kmeans', 'Compute K-means distances without a huge tensor',
        'To assign N points to K centers in D dimensions, naive broadcasting may create an N×K×D array. Use squared distance = norm(x)^2 + norm(c)^2 − 2 x dot c. The output is N×K, which avoids the large intermediate.',
        'X shape (N,D); C shape (K,D)\ndist = (X*X).sum(1)[:,None]+(C*C).sum(1)[None,:]-2*X@C.T', 'point norms → N×1 | center norms → 1×K | X times C transpose → N×K | combine squared distances', 'What shape is the final distance table?', 'N×K×D | N×K | D×D', 1,
        'Read two 2-dimensional points and two 2-dimensional centers (4 lines). Compute squared distances without an N×K×D difference array. Print nearest center indices, ties go to smaller index.', 'import numpy as np\nx=np.array([list(map(float,input().split())) for _ in range(2)])\nc=np.array([list(map(float,input().split())) for _ in range(2)])\n', [('1 1\n9 9\n0 0\n10 10\n','0 1'),('1 0\n5 0\n0 0\n2 0\n','0 1')], 'Compute row squared norms for x and c. | Use x @ c.T for pairwise dot products. | Add broadcasted norms, subtract twice the dot table. | Use argmin(axis=1).')
    # K-means assignment was introduced earlier than NumPy shapes, so both are available.
    lab('rmsnorm', 'deep', 'normalization', 'Scale without centering (RMSNorm)',
        'Root mean square normalization scales a vector by sqrt(mean(x²)+epsilon). Unlike LayerNorm it does not subtract the mean. A learned scale can be applied later.',
        'x=[3,4]; mean squares=12.5', '9+16=25 | mean=12.5 | sqrt=3.536 | output≈0.849,1.131', 'Does RMSNorm subtract the mean?', 'Yes | No | Only for positive values', 1,
        'Read nonempty floats. Apply RMSNorm with epsilon=1e-5 and print values to 3 decimals.', 'import math\nx=list(map(float,input().split()))\n', [('3 4\n','0.849 1.131'),('0 0\n','0.000 0.000')], 'Average the squares. | Take square root with epsilon. | Divide each input by the resulting scale.')
    insert_after('normalization')
    lab('full-attention', 'deep', 'attention', 'Calculate attention from query, key, value',
        'To implement attention, first calculate dot products between the query and each key. Scale them by sqrt(d), apply stable softmax, and combine corresponding values. Repeat this for every query in a sequence.',
        'q=[1,0]; k1=[1,0]; k2=[0,1]; v=[10,20]', 'q·k1=1, q·k2=0 | divide by sqrt(2) | softmax | weighted value', 'Why divide by sqrt(d)?', 'To control score magnitude | To remove values | To sort keys', 0,
        'Read query (2 numbers), keys (2 lines of 2 numbers), and two scalar values. Compute scaled dot-product attention and print scalar output to 3 decimals.', 'import math\nq=list(map(float,input().split()))\nk=[list(map(float,input().split())) for _ in range(2)]\nv=list(map(float,input().split()))\n', [('1 0\n0 0\n0 0\n4 6\n','5.000'),('1 0\n1 0\n0 1\n10 20\n','13.302')], 'Dot query against each key. | Divide scores by sqrt(len(q)). | Compute stable softmax. | Sum weighted values.')
    insert_after('attention')
    lab('kv-math', 'ai-engineering', 'kv-cache', 'Estimate KV cache memory',
        'A cache keeps both key and value data per token, per layer. The memory estimate multiplies batch size, sequence length, layers, KV heads, head width, bytes per number and two for K and V. Actual allocation may add overhead.',
        'batch 1, tokens 10, layers 2, KV heads 2, width 4, bytes 2', '10 × 2 × 2 × 4 | ×2 bytes | ×2 for K,V → 640 bytes', 'What is the extra factor of 2 for?', 'Two arrays: keys and values | Two GPUs always | Two training epochs', 0,
        'Read batch tokens layers kv_heads head_width bytes_per_value. Print estimated bytes for key and value cache.', 'b,t,l,h,d,size=map(int,input().split())\n', [('1 10 2 2 4 2\n','640'),('2 3 4 1 2 1\n','96')], 'Multiply all input factors. | Multiply by 2 for key and value arrays.')
    insert_after('kv-cache')
    match('role-projects', 'career', 'ml-capstone data-capstone swe-capstone data-visualization', 'Prepare a portfolio for different roles',
        'Choose evidence that matches the role. A software engineer demonstrates a tested API. A data engineer shows a reliable pipeline. A data analyst shows a clear dashboard and business interpretation. A data scientist shows experiment and model evaluation. An ML engineer shows a deployed monitored model.',
        'project → README → tests or evaluation → reproducible demo → interview story', 'What makes a portfolio project credible?', 'Reproducible work and clear reasoning | A long list of buzzwords | Claims without evidence', 0,
        'Match the project artifact to the strongest role example; explain your next portfolio project.', 'Reliable event ingestion and deduplication | Dashboard with KPI interpretation | Evaluated model served via API', 'Data analyst | AI/ML engineer | Data engineer', [2,0,1], 'Pick a real problem. | Define measurable success. | Build, test, document and explain trade-offs.', True)
    insert_after('ml-capstone')
    return items
