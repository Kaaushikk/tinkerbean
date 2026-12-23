"""All learner Python runs in disposable Linux containers. Never executes on the host."""
import ast
import shutil
import subprocess
import threading
import uuid

IMAGE = "python:3.12-alpine"
SCIENCE_IMAGE = "tinkerbean-science:1"
LIMIT = 24_000
MAX_PARALLEL = threading.BoundedSemaphore(2)


def runtime_status(science=False):
    image = SCIENCE_IMAGE if science else IMAGE
    if not shutil.which("docker"):
        return {"ready": False, "message": "Docker is needed to run Python safely. Start Docker Desktop, then reopen Tinkerbean."}
    try:
        result = subprocess.run(["docker", "image", "inspect", image], capture_output=True, timeout=4)
        return {"ready": result.returncode == 0, "message": "Python sandbox ready" if result.returncode == 0 else "Restart Tinkerbean with its launcher to prepare the science packages." if science else "Start Docker Desktop and run the Tinkerbean launcher to prepare Python."}
    except (OSError, subprocess.TimeoutExpired):
        return {"ready": False, "message": "Docker isn’t responding yet. Start Docker Desktop and try again."}


def run_python(code: str, stdin: str = "", science=False):
    if not MAX_PARALLEL.acquire(blocking=False):
        return {"stdout": "", "stderr": "Two programs are already running. Try again in a moment.", "exit_code": 1, "timed_out": False}
    image = SCIENCE_IMAGE if science else IMAGE
    memory = "896m" if science else "128m"
    name = "tinkerbean-run-" + uuid.uuid4().hex
    args = ["docker", "run", "--rm", "-i", "--name", name, "--network", "none",
            "--memory", memory, "--memory-swap", memory, "--cpus", "0.5", "--pids-limit", "32",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--read-only",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=8m", "--user", "65534:65534",
            "--env", "OPENBLAS_NUM_THREADS=1", "--env", "OMP_NUM_THREADS=1", "--env", "MKL_NUM_THREADS=1",
            "--pull", "never", image, "python", "-I", *([] if science else ["-S"]), "-u", "-c", code]
    chunks = {"stdout": bytearray(), "stderr": bytearray()}
    overflow = threading.Event()
    process = None
    try:
        process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        def drain(pipe, label):
            while data := pipe.read(1024):
                space = LIMIT - len(chunks[label])
                chunks[label].extend(data[:max(0, space)])
                if len(data) > space:
                    overflow.set()
                    process.kill()
                    break

        threads = [threading.Thread(target=drain, args=(process.stdout, "stdout"), daemon=True),
                   threading.Thread(target=drain, args=(process.stderr, "stderr"), daemon=True)]
        for thread in threads:
            thread.start()
        try:
            process.stdin.write(stdin.encode())
            process.stdin.close()
        except BrokenPipeError:
            pass
        timed_out = False
        try:
            process.wait(timeout=15 if science else 8)
        except subprocess.TimeoutExpired:
            timed_out = True
            process.kill()
            process.wait(timeout=3)
        for thread in threads:
            thread.join(timeout=2)
        error = chunks["stderr"].decode("utf-8", "replace")
        if timed_out:
            error = "Your program ran for too long. Check whether a loop can finish."
        if overflow.is_set():
            error = "That’s a lot of output! The program stopped after reaching the output limit."
        if process.returncode == 125 or (process.returncode != 0 and any(text in error.lower() for text in ("docker api", "docker daemon", "connect to docker", "failed to connect", "image not found", "no such image"))):
            error = "The Python sandbox isn’t ready. Start Docker Desktop and use the launcher to prepare it."
        return {"stdout": chunks["stdout"].decode("utf-8", "replace"), "stderr": error,
                "exit_code": process.returncode, "timed_out": timed_out}
    except (OSError, subprocess.TimeoutExpired):
        return {"stdout": "", "stderr": "The Python sandbox couldn’t start. Please check Docker Desktop.", "exit_code": 1, "timed_out": False}
    finally:
        if process and process.poll() is None:
            process.kill()
        try:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=4)
        except (OSError, subprocess.TimeoutExpired):
            pass
        MAX_PARALLEL.release()


def grade(item, code):
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return {"passed": False, "checks": [], "feedback": f"Python couldn’t read line {error.lineno}: {error.msg}. Check the punctuation and indentation.", "stdout": "", "stderr": str(error)}
    nodes = {type(node).__name__ for node in ast.walk(tree)}
    missing = set(item["required"]) - nodes
    if missing:
        names = {"Assign": "a variable assignment", "Mult": "multiplication (*)", "Add": "joining with +", "For": "a for loop", "List": "a list", "FunctionDef": "a function definition", "If": "an if statement", "Call": "a function call"}
        return {"passed": False, "checks": [], "feedback": "Practice this lesson’s idea by including " + ", ".join(names.get(x, x) for x in sorted(missing)) + ".", "stdout": "", "stderr": ""}
    checks, last = [], {}
    for index, test in enumerate(item["tests"]):
        last = run_python(code, test["input"], science=True) if item.get("runtime") == "science" else run_python(code, test["input"])
        output = last["stdout"].strip()
        if label := test.get("output_label"):
            prefix, equals, value = output.partition("=")
            if equals and prefix.rstrip(" \t") == label:
                output = value.lstrip(" \t")
        passed = last["exit_code"] == 0 and output == test["expected"]
        checks.append({"name": "Example" if index == 0 else f"Another example {index + 1}", "passed": passed,
                       "input": test["input"], "expected": test["expected"], "actual": last["stdout"]})
        if last["exit_code"] != 0:
            break
    passed = len(checks) == len(item["tests"]) and all(c["passed"] for c in checks)
    return {"passed": passed, "checks": checks, "stdout": last.get("stdout", ""), "stderr": last.get("stderr", ""),
            "feedback": "You made it work. A little idea, brought to life!" if passed else "Not quite yet. Compare your output with the expected message, then give it another go."}
