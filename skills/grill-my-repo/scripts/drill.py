"""Mask an if condition and compare branch decisions on JSON fixtures."""
import argparse
import ast
import hashlib
import json
import operator
import sys
from pathlib import Path

OPS = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
       ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
       ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b}


def evaluate(node, env):
    """Interpret a small grammar on plain JSON data. Never import target modules."""
    read = lambda arg: evaluate(arg, env)
    match node:
        case ast.Constant(value=value) if type(value) in (str, int, float, bool, type(None)):
            return value
        case ast.Name(id=name):
            return env[name]
        case ast.UnaryOp(op=ast.Not(), operand=x):
            return not read(x)
        case ast.UnaryOp(op=ast.USub(), operand=x):
            return -read(x)
        case ast.Subscript(value=obj, slice=index):
            return read(obj)[read(index)]
        case ast.Call(func=ast.Name(id="len"), args=[arg], keywords=[]):
            return len(read(arg))
        case ast.Call(func=ast.Attribute(value=obj, attr="get"), args=args, keywords=[]) if len(args) in (1, 2):
            return dict.get(read(obj), *map(read, args))
        case ast.BoolOp(op=op, values=values):
            for value in values:
                result = read(value)
                if bool(result) == isinstance(op, ast.Or):
                    break
            return result
        case ast.Compare(left=lhs, ops=ops, comparators=rhs):
            left = read(lhs)
            for op, expr in zip(ops, rhs):
                right = read(expr)
                if isinstance(op, (ast.Is, ast.IsNot)) and (left is None or right is None
                        or isinstance(expr, ast.Constant) and expr.value is None):
                    ok = (left is right) == isinstance(op, ast.Is)
                elif type(op) in OPS:
                    ok = OPS[type(op)](left, right)
                else:
                    raise ValueError("unsupported comparison")
                if not ok:
                    return False
                left = right
            return True
    raise ValueError("unsupported expression")


def challenge(source, line, cases):
    test = next((n.test for n in ast.walk(ast.parse(source))
                 if isinstance(n, ast.If) and n.lineno == line), None)
    if not test or not isinstance(cases, list) or not 2 <= len(cases) <= 50:
        raise ValueError("select an if line and 2-50 fixtures")
    expected = [bool(evaluate(test, case)) for case in cases]
    if not all(isinstance(case, dict) for case in cases) or len(set(expected)) != 2:
        raise ValueError("fixtures must cover both branches")
    rows = source.splitlines()
    start = rows[test.lineno - 1].encode()[:test.col_offset].decode()
    end = rows[test.end_lineno - 1].encode()[test.end_col_offset:].decode()
    masked = rows[max(0, line - 4):test.lineno - 1] + [start + "____" + end]
    masked += rows[test.end_lineno:test.end_lineno + 3]
    digest = hashlib.sha256(json.dumps([source, line, cases], sort_keys=True).encode()).hexdigest()
    return {"id": digest[:16], "snippet": "\n".join(masked), "cases": len(cases)}, expected


def check(source, line, payload):
    cases = payload["cases"]
    prompt, expected = challenge(source, line, cases)
    if "answer" not in payload:
        return prompt
    if payload["id"] != prompt["id"]:
        raise ValueError("source or fixtures changed, regenerate the question")
    answer = payload["answer"].strip()
    if len(answer) > 1000:
        raise ValueError("answer too long")
    expr = ast.parse(answer, mode="eval").body
    failures = []
    for case, want in zip(cases, expected):
        try:
            got = bool(evaluate(expr, case))
        except (KeyError, TypeError, IndexError) as exc:
            got = type(exc).__name__
        if got != want:
            failures.append({"input": case, "expected": want, "actual": got})
    return {"passed": len(cases) - len(failures), "total": len(cases),
            "counterexample": failures[0] if failures else None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("line", type=int)
    args = parser.parse_args()
    try:
        if args.file.suffix != ".py" or args.file.stat().st_size > 1_000_000:
            raise ValueError("expected a Python source file up to 1 MB")
        payload = json.loads(sys.stdin.buffer.read(100_001).decode("utf-8-sig"))
        print(json.dumps(check(args.file.read_text(encoding="utf-8-sig"), args.line, payload)))
    except (SyntaxError, KeyError, IndexError, TypeError, ValueError, RecursionError, OSError) as exc:
        parser.error(f"ungraded: {type(exc).__name__}: {exc}")
