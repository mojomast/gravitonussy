"""Procedural legacy repository generator with dark matter injection."""
import ast
import random
import uuid
from typing import Dict, List, Optional, Tuple


FUNC_TEMPLATES = [
    "def {name}(x):\n    return x * 2\n",
    "def {name}(a, b):\n    return a + b\n",
    "def {name}(items):\n    return [i for i in items if i > 0]\n",
    "def {name}(data):\n    return sorted(data, reverse=True)\n",
    "def {name}(n):\n    return n ** 2\n",
]

CLASS_TEMPLATES = [
    "class {name}:\n    def __init__(self, value):\n        self.value = value\n",
    "class {name}:\n    def process(self, x):\n        return x + 1\n",
]


def generate_module_content(name: str, imports: List[str], is_dm: bool) -> str:
    lines = []
    for imp in imports:
        lines.append(f"from {imp.replace('.py', '')} import func_0")
    lines.append("")
    n_funcs = random.randint(2, 5) if not is_dm else random.randint(1, 3)
    for i in range(n_funcs):
        template = random.choice(FUNC_TEMPLATES)
        lines.append(template.format(name=f"func_{i}"))
    if random.random() > 0.5:
        template = random.choice(CLASS_TEMPLATES)
        lines.append(template.format(name=f"Class_{name.replace('.py', '')}"))
    return "\n".join(lines)


def generate_test_content(module: str, is_dm: bool) -> str:
    base = module.replace(".py", "")
    if is_dm:
        return f"import {base}\ndef test_stub():\n    assert True\n"
    return f"import {base}\ndef test_func_0():\n    assert {base}.func_0(2) == 4\n"


def generate_doc_content(module: str) -> str:
    return f"## {module}\nProvides utility functions.\n"


def count_ast_nodes(source: str) -> int:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return 1
    count = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Call, ast.Assign, ast.If, ast.For, ast.While, ast.Return)):
            count += 1
    return max(1, count)


def spawn_repo(n_modules: int, n_dm: int, seed: Optional[int] = None) -> Tuple[dict, dict]:
    if seed is not None:
        random.seed(seed)
    else:
        seed = random.randint(0, 1_000_000)
        random.seed(seed)

    modules = [f"mod_{i:02d}.py" for i in range(n_modules)]
    graph: Dict[str, List[str]] = {}
    for i, m in enumerate(modules):
        predecessors = modules[:i]
        k = min(i, random.randint(0, 3))
        graph[m] = random.sample(predecessors, k=k) if k > 0 and predecessors else []

    dm_set = set(random.sample(modules, min(n_dm, n_modules)))

    files: Dict[str, str] = {}
    tests: Dict[str, str] = {}
    docs: Dict[str, str] = {}
    visible_mass: Dict[str, int] = {}

    for m in modules:
        is_dm = m in dm_set
        content = generate_module_content(m, graph[m], is_dm)
        files[m] = content
        visible_mass[m] = count_ast_nodes(content)
        tests[f"test_{m}"] = generate_test_content(m, is_dm)
        docs[f"{m}.md"] = generate_doc_content(m)

    meta = {
        "id": str(uuid.uuid4())[:8],
        "modules": modules,
        "dark_matter": sorted(dm_set),
        "graph": graph,
        "seed": seed,
        "visible_mass": visible_mass,
        "files": files,
        "tests": tests,
        "docs": docs,
        "detections": set(),
        "extractions": [],
    }
    return meta, files
