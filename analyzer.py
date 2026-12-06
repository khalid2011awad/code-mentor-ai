import ast
import io
import threading
import traceback
from contextlib import redirect_stdout

EXEC_TIMEOUT_SECONDS = 2.0


class ExecutionTimeoutError(Exception):
    pass


def _build_ast_summary(tree: ast.AST) -> dict[str, int]:
    functions = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)))
    loops = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.For, ast.While)))
    conditions = sum(1 for node in ast.walk(tree) if isinstance(node, ast.If))
    assignments = sum(1 for node in ast.walk(tree) if isinstance(node, ast.Assign))
    return {
        "functions": functions,
        "loops": loops,
        "conditions": conditions,
        "assignments": assignments,
    }


def _extract_line_text(code: str, line_number: int | None) -> str | None:
    if not line_number or line_number < 1:
        return None
    lines = code.splitlines()
    if line_number <= len(lines):
        return lines[line_number - 1].strip()
    return None


def analyze_python_code(code: str) -> dict:
    if not code or not code.strip():
        return {
            "status": "empty",
            "message": "الرجاء كتابة أو لصق كود بايثون أولاً قبل الضغط على زر التحليل.",
        }

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        line_no = exc.lineno
        return {
            "status": "error",
            "error_type": "SyntaxError",
            "line_number": line_no,
            "offending_line": _extract_line_text(code, line_no),
            "message": exc.msg or str(exc),
            "traceback_text": traceback.format_exc(),
        }

    stdout_buffer = io.StringIO()
    exec_globals: dict = {"__name__": "__main__"}
    exec_error: list[BaseException] = []
    exec_tb_text: list[str] = [""]

    try:
        compiled = compile(tree, filename="<student_code>", mode="exec")
    except Exception as exc:
        line_no = getattr(exc, "lineno", None)
        return {
            "status": "error",
            "error_type": type(exc).__name__,
            "line_number": line_no,
            "offending_line": _extract_line_text(code, line_no),
            "message": str(exc) or type(exc).__name__,
            "traceback_text": traceback.format_exc(),
        }

    def _runner() -> None:
        try:
            with redirect_stdout(stdout_buffer):
                exec(compiled, exec_globals)
        except BaseException as exc:
            exec_error.append(exc)
            exec_tb_text[0] = traceback.format_exc()

    worker = threading.Thread(target=_runner, daemon=True)
    worker.start()
    worker.join(timeout=EXEC_TIMEOUT_SECONDS)

    if worker.is_alive():
        return {
            "status": "error",
            "error_type": "ExecutionTimeoutError",
            "line_number": None,
            "offending_line": None,
            "message": f"تجاوز تنفيذ الكود الحد الزمني المسموح ({EXEC_TIMEOUT_SECONDS:.0f} ثوانٍ) — تحقق من عدم وجود حلقة لا نهائية.",
            "traceback_text": "ExecutionTimeoutError: Code execution exceeded time limit.",
        }

    if exec_error:
        exc = exec_error[0]
        tb_list = traceback.extract_tb(exc.__traceback__)
        student_line = None
        for frame in reversed(tb_list):
            if frame.filename == "<student_code>":
                student_line = frame.lineno
                break

        return {
            "status": "error",
            "error_type": type(exc).__name__,
            "line_number": student_line,
            "offending_line": _extract_line_text(code, student_line),
            "message": str(exc) or type(exc).__name__,
            "traceback_text": exec_tb_text[0],
        }

    line_count = len(code.splitlines())
    ast_summary = _build_ast_summary(tree)

    return {
        "status": "success",
        "message": "تم تحليل وتنفيذ كود بايثون بنجاح دون أي أخطاء!",
        "executed_code": code,
        "stdout": stdout_buffer.getvalue(),
        "line_count": line_count,
        "ast_summary": ast_summary,
    }