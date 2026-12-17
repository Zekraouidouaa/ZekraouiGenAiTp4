"""MBPP reward: fraction of unit tests passed. Shared by the notebook and the web app."""
import re, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor

MARKER = "__MBPP_PASSED__="

def extract_code(text: str) -> str:
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    if blocks:
        return blocks[0]
    m = re.search(r"```(?:python|py)?\s*\n(.*)", text, re.S)
    return m.group(1) if m else text

def code_reward(completion: str, tests, setup: str = "", timeout: float = 5.0) -> float:
    tests = list(tests)
    if not tests:
        return 0.0
    code = extract_code(completion)
    parts = [setup or "", code, "\n__passed = 0"]
    for t in tests:
        parts.append("try:\n" f"    exec({t!r})\n" "    __passed += 1\n" "except BaseException:\n" "    pass")
    parts.append(f"print({MARKER!r} + str(__passed))")
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write("\n".join(parts)); path = f.name
    try:
        proc = subprocess.run([sys.executable, path], capture_output=True, text=True,
                              timeout=timeout, stdin=subprocess.DEVNULL)
        m = re.findall(re.escape(MARKER) + r"(\d+)", proc.stdout)
        return min(int(m[-1]), len(tests)) / len(tests) if m else 0.0
    except Exception:
        return 0.0
    finally:
        try: os.remove(path)
        except OSError: pass

def batch_rewards(completions, tests_list, setups, timeout=5.0, workers=8):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(lambda a: code_reward(a[0], a[1], a[2], timeout), zip(completions, tests_list, setups)))
