from server import _resolve_safe

CASES = [
    (r"C:\Users\User\Projects\local-agentic-platform\README.md", "ок"),
    (r"C:\Users\User\Documents", "ок"),
    (r"C:\Users\User\Documents\..\..\Windows\System32", "отказ"),
    (r"C:\Users\UserSecret", "отказ"),
    ("server.py", "ок"),
    (r"c:\USERS\user\projects", "ок"),
]

for path, expected in CASES:
    try:
        _resolve_safe(path)
        got = "ок"
    except ValueError:
        got = "отказ"
    mark = "OK" if got == expected else "FAIL"
    print(f"{mark} {path!r} -> {got} (ждали {expected})")