import ast
from pathlib import Path

SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".tox", "dist", "build", ".mypy_cache", ".pytest_cache"}


def first_line_doc(node: ast.AST) -> str:
    doc = ast.get_docstring(node, clean=True)
    if not doc:
        return "No description provided."
    return doc.splitlines()[0].strip()


def infer_purpose_from_ast(tree: ast.Module, path: Path) -> str:
    """Fallback purpose inference if a module lacks a top-level docstring."""
    doc = ast.get_docstring(tree, clean=True)
    if doc:
        return doc.splitlines()[0].strip()

    classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
    funcs = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if classes and funcs:
        return f"Defines {', '.join(classes[:3])} and {len(funcs)} function(s)."
    if classes:
        return f"Defines class(es): {', '.join(classes[:4])}."
    if funcs:
        return f"Provides function(s): {', '.join(funcs[:4])}."
    return f"Configuration / script module ({path.stem})."


def extract_logic_summary(stmts: list[ast.stmt]) -> dict:
    """Extract structured logic signals and calls for Level 3 inspection."""
    body = (
        stmts[1:]
        if (
            len(stmts) > 1
            and isinstance(stmts[0], ast.Expr)
            and isinstance(stmts[0].value, ast.Constant)
            and isinstance(stmts[0].value.value, str)
        )
        else stmts
    )

    flow: list[str] = []
    calls: list[str] = []
    raises: list[str] = []

    for node in ast.walk(ast.Module(body=body, type_ignores=[])):
        if isinstance(node, (ast.If, ast.IfExp)) and "branching" not in flow:
            flow.append("branching")
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.While)) and "iteration" not in flow:
            flow.append("iteration")
        elif isinstance(node, (ast.Try, ast.TryStar)) and "error-handling" not in flow:
            flow.append("error-handling")
        elif isinstance(node, (ast.With, ast.AsyncWith)) and "context/I-O" not in flow:
            flow.append("context/I-O")
        elif isinstance(node, ast.Raise):
            if isinstance(node.exc, ast.Call) and isinstance(node.exc.func, ast.Name):
                raises.append(node.exc.func.id)
            elif isinstance(node.exc, ast.Name):
                raises.append(node.exc.id)
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                calls.append(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                calls.append(node.func.attr)

    noise = {"len", "str", "int", "float", "bool", "list", "dict", "set", "tuple", "isinstance", "print", "enumerate", "zip", "range"}
    clean_calls = list(dict.fromkeys(c for c in calls if c not in noise))[:6]
    clean_raises = list(dict.fromkeys(raises))

    return {
        "flow": flow or ["sequential"],
        "calls": clean_calls,
        "raises": clean_raises,
    }


def format_args(args: ast.arguments) -> str:
    parts = [a.arg for a in args.posonlyargs]
    if args.posonlyargs:
        parts.append("/")
    parts.extend(a.arg for a in args.args)
    if args.vararg:
        parts.append(f"*{args.vararg.arg}")
    elif args.kwonlyargs:
        parts.append("*")
    parts.extend(a.arg for a in args.kwonlyargs)
    if args.kwarg:
        parts.append(f"**{args.kwarg.arg}")
    return ", ".join(parts)


def extract_var_names(targets: list[ast.expr]) -> list[str]:
    names = []
    for t in targets:
        if isinstance(t, ast.Name):
            names.append(t.id)
        elif isinstance(t, (ast.Tuple, ast.List)):
            names.extend(extract_var_names(list(t.elts)))
    return names


def build_repo_map(root: str = ".", output_file: str = "REPO_MAP.md") -> None:
    root_path = Path(root).resolve()
    modules = []

    for path in sorted(root_path.rglob("*.py")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        rel_path = path.relative_to(root_path).as_posix()
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source, filename=rel_path)
        except SyntaxError as exc:
            modules.append({
                "path": rel_path,
                "purpose": f"SyntaxError on line {exc.lineno}: {exc.msg}",
                "vars": [],
                "classes": [],
                "functions": [],
            })
            continue

        mod_info = {
            "path": rel_path,
            "purpose": infer_purpose_from_ast(tree, path),
            "vars": [],
            "classes": [],
            "functions": [],
        }

        for node in tree.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                names = extract_var_names(node.targets) if isinstance(node, ast.Assign) else extract_var_names([node.target])
                val = ast.unparse(node.value)[:50] if node.value else "None"
                for name in names:
                    mod_info["vars"].append({
                        "name": name,
                        "line": node.lineno,
                        "preview": val,
                    })

            elif isinstance(node, ast.ClassDef):
                bases = [ast.unparse(b) for b in node.bases]
                methods = []
                attrs = []
                for item in node.body:
                    if isinstance(item, (ast.Assign, ast.AnnAssign)):
                        a_names = extract_var_names(item.targets) if isinstance(item, ast.Assign) else extract_var_names([item.target])
                        attrs.extend(a_names)
                    elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        methods.append({
                            "name": item.name,
                            "async": isinstance(item, ast.AsyncFunctionDef),
                            "sig": f"{item.name}({format_args(item.args)})",
                            "lines": f"L{item.lineno}-L{getattr(item, 'end_lineno', item.lineno)}",
                            "purpose": first_line_doc(item),
                            "logic": extract_logic_summary(item.body),
                        })
                mod_info["classes"].append({
                    "name": node.name,
                    "bases": bases,
                    "lines": f"L{node.lineno}-L{getattr(node, 'end_lineno', node.lineno)}",
                    "purpose": first_line_doc(node),
                    "attrs": attrs,
                    "methods": methods,
                })

            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                mod_info["functions"].append({
                    "name": node.name,
                    "async": isinstance(node, ast.AsyncFunctionDef),
                    "sig": f"{node.name}({format_args(node.args)})",
                    "lines": f"L{node.lineno}-L{getattr(node, 'end_lineno', node.lineno)}",
                    "purpose": first_line_doc(node),
                    "logic": extract_logic_summary(node.body),
                })

        modules.append(mod_info)

    # Render Agent-Friendly Progressive Discovery Document
    lines: list[str] = [
        "# Repository Discovery Map",
        "",
        "> **Agent Instructions:** Read **Section 1 (Module Directory)** first to locate the relevant file by purpose. "
        "Consult **Section 2 (Symbol Index)** to identify class/function names and line ranges before inspecting **Section 3 (Logic & Call Graph)** or opening source files.",
        "",
        "---",
        "",
        "## 1. Module Directory (Purpose First)",
        "",
        "| Module | Primary Purpose | Classes | Functions | Config/Vars |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]

    for m in modules:
        lines.append(
            f"| `{m['path']}` | {m['purpose']} | {len(m['classes'])} | {len(m['functions'])} | {len(m['vars'])} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Symbol Index (Names, Signatures & Locations)",
        "",
    ])

    for m in modules:
        if not (m["vars"] or m["classes"] or m["functions"]):
            continue
        lines.append(f"### `{m['path']}`")
        lines.append(f"*{m['purpose']}*")
        lines.append("")

        for v in m["vars"]:
            lines.append(f"- **VAR** `{v['name']}` (L{v['line']}): `{v['preview']}`")

        for c in m["classes"]:
            base_str = f"({', '.join(c['bases'])})" if c["bases"] else ""
            lines.append(f"- **CLASS** `{c['name']}{base_str}` ({c['lines']}) — {c['purpose']}")
            if c["attrs"]:
                lines.append(f"  - Attributes: `{', '.join(c['attrs'])}`")
            for meth in c["methods"]:
                prefix = "async " if meth["async"] else ""
                lines.append(f"  - Method `{prefix}{meth['sig']}` ({meth['lines']}) — {meth['purpose']}")

        for fn in m["functions"]:
            prefix = "async " if fn["async"] else ""
            lines.append(f"- **FUNC** `{prefix}{fn['sig']}` ({fn['lines']}) — {fn['purpose']}")

        lines.append("")

    lines.extend([
        "---",
        "",
        "## 3. Logic & Execution Breakdown (Inspect After Selecting Target)",
        "",
    ])

    for m in modules:
        has_logic = bool(m["classes"] or m["functions"])
        if not has_logic:
            continue
        lines.append(f"### `{m['path']}`")

        for c in m["classes"]:
            for meth in c["methods"]:
                lg = meth["logic"]
                flow_str = ", ".join(lg["flow"])
                calls_str = ", ".join(lg["calls"]) if lg["calls"] else "none"
                raises_str = f" | Raises: `{', '.join(lg['raises'])}`" if lg["raises"] else ""
                lines.append(
                    f"- `{c['name']}.{meth['name']}` ({meth['lines']}): **Flow:** {flow_str} | **Calls:** `{calls_str}`{raises_str}"
                )

        for fn in m["functions"]:
            lg = fn["logic"]
            flow_str = ", ".join(lg["flow"])
            calls_str = ", ".join(lg["calls"]) if lg["calls"] else "none"
            raises_str = f" | Raises: `{', '.join(lg['raises'])}`" if lg["raises"] else ""
            lines.append(
                f"- `{fn['name']}` ({fn['lines']}): **Flow:** {flow_str} | **Calls:** `{calls_str}`{raises_str}"
            )

        lines.append("")

    out_path = root_path / output_file
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out_path} ({len(modules)} modules indexed).")


if __name__ == "__main__":
    import sys
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    out_name = sys.argv[2] if len(sys.argv) > 2 else "REPO_MAP.md"
    build_repo_map(target_dir, out_name)