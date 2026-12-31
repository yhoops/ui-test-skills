import argparse
import keyword
import re
from pathlib import Path


def render(source: str, line: int, params: str, timeout: int) -> str:
    fields = [field.strip() for field in params.split("|")]
    if len(fields) != 7 or not all(fields):
        raise ValueError("Expected test|fixture|button|status|ready|count|delta")
    test, fixture, button, status, ready, count, delta = fields
    if not re.fullmatch(r"test_[a-zA-Z0-9_]+", test) or re.search(rf"\bdef\s+{test}\b", source):
        raise ValueError("Expected a new test_ function name")
    reserved = {"before", "actual", "By", "WebDriverWait", "int"}
    if not fixture.isascii() or not fixture.isidentifier() or keyword.iskeyword(fixture) or fixture in reserved:
        raise ValueError("Invalid or conflicting fixture name")
    if not re.fullmatch(r"[+-]?[1-9][0-9]*", delta) or timeout <= 0:
        raise ValueError("Expected a nonzero integer delta and positive timeout")

    lines = source.splitlines()
    if not 1 <= line <= len(lines):
        raise ValueError("Select the line containing the existing name assertion")
    assertion = lines[line - 1].strip()
    pattern = (
        rf"assert {re.escape(fixture)}\.find_element\(By\.ID,\s*"
        r'''(['"])([^'"\\]+)\1\)\.text\s*==\s*(['"])[^'"\\]+\3'''
    )
    match = re.fullmatch(pattern, assertion)
    if not match:
        raise ValueError("Expected a literal name assertion on this fixture using By.ID")
    if len({button, status, count, match[2]}) != 4:
        raise ValueError("Button, status, count and name must have distinct IDs")

    amount = int(delta)
    change = f"+ {amount}" if amount > 0 else f"- {abs(amount)}"
    return f"""def {test}({fixture}):
    before = int({fixture}.find_element(By.ID, {count!r}).text)
    assert {fixture}.find_element(By.ID, {status!r}).text != {ready!r}
    {fixture}.find_element(By.ID, {button!r}).click()
    WebDriverWait({fixture}, {timeout}).until(
        lambda driver: driver.find_element(By.ID, {status!r}).text == {ready!r}
    )
    {assertion}
    actual = int({fixture}.find_element(By.ID, {count!r}).text)
    assert actual == before {change}"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Print a Selenium count test for an existing pytest module.")
    parser.add_argument("source", type=Path)
    parser.add_argument("line", type=int, help="line number of the existing name assertion")
    parser.add_argument("params", help="test|fixture|button|status|ready|count|delta")
    parser.add_argument("--timeout", type=int, default=5)
    args = parser.parse_args()
    try:
        source = args.source.read_text(encoding="utf-8-sig")
        print(render(source, args.line, args.params, args.timeout))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
