"""These tests run real containers. They do not execute learner Python on the host."""
import pytest
from backend.curriculum import BY_ID
from backend.runner import grade, run_python, runtime_status

pytestmark = pytest.mark.skipif(not runtime_status()['ready'], reason='Docker engine / Python image unavailable')

SOLUTIONS = {
    'hello': 'print("Hello, Bean!")',
    'variables': 'friend = "Bean"\nprint(friend)',
    'numbers': 'seeds = 4 * 3\nprint(seeds)',
    'strings': 'name = "Bean"\nprint("Good morning, " + name)',
    'input': 'name = input()\nprint("Hello, " + name)',
    'choices': 'weather = input()\nif weather == "rain":\n    print("Watered!")\nelse:\n    print("Time to water!")',
    'loops': 'for n in range(3):\n    print("Grow, Bean!")',
    'lists': 'herbs = ["basil", "mint", "thyme"]\nfor herb in herbs:\n    print(herb)',
    'functions': 'def greet(name):\n    print("Hello, " + name)\ngreet(input())',
    'garden': 'plant = input()\nweather = input()\nif weather == "rain":\n    print("Your " + plant + " is watered!")\nelse:\n    print("Time to water your " + plant + "!")',
}


@pytest.mark.parametrize('id', SOLUTIONS)
def test_reviewed_curriculum_has_a_working_solution(id):
    result = grade(BY_ID[id], SOLUTIONS[id])
    assert result['passed'], result


@pytest.mark.parametrize(('pots', 'passed'), [(4, True), (5, False)])
def test_counting_seedlings_accepts_a_label_but_checks_the_count(pots, passed):
    code = f'pots = {pots}\nseeds_in_each_pod = 3\nprint("seeds = ", pots * seeds_in_each_pod)'
    result = grade(BY_ID['numbers'], code)
    assert result['stdout'].strip() == f'seeds =  {pots * 3}', result
    assert result['passed'] is passed, result


def test_runtime_blocks_network_and_runs_as_nonroot():
    result = run_python('import os, socket\nprint(os.getuid())\ntry:\n    socket.create_connection(("1.1.1.1", 80), timeout=1)\n    print("network allowed")\nexcept OSError:\n    print("network blocked")')
    assert result['exit_code'] == 0
    assert result['stdout'].strip() == '65534\nnetwork blocked'


def test_runtime_limits_infinite_loop_and_output():
    result = run_python('while True: pass')
    assert result['timed_out']
    result = run_python('while True: print("x" * 1000)')
    assert len(result['stdout']) <= 24000 and 'output limit' in result['stderr']
