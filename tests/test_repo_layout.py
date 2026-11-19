import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = ["analysis", "reasons-canvas", "generate", "prompt-update", "sync", "code-review"]
SECTIONS = ["## 목적", "## 입력", "## 출력", "## 절차", "## 멈춰야 할 때", "## 완료 보고"]
CANVAS_SECTIONS = [
    "## R — Requirements",
    "## E — Entities",
    "## A — Approach",
    "## S — Structure",
    "## O — Operations",
    "## N — Norms",
    "## S — Safeguards",
]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_every_command_file_exists_with_sections():
    for name in COMMANDS:
        text = read(f"spdd/commands/spdd-{name}.md")
        missing = [s for s in SECTIONS if s not in text]
        assert not missing, f"spdd-{name}.md에 없는 섹션: {missing}"


def test_agents_md_lists_exactly_these_commands():
    names = set(re.findall(r"spdd-([a-z-]+[a-z])", read("AGENTS.md")))
    assert names == set(COMMANDS)


def test_canvas_template_has_reasons_sections():
    text = read("spdd/template/reasons-canvas.md")
    positions = [text.find(s) for s in CANVAS_SECTIONS]
    assert -1 not in positions, f"없는 섹션: {[s for s, p in zip(CANVAS_SECTIONS, positions) if p == -1]}"
    assert positions == sorted(positions)


def test_commands_reference_only_existing_templates():
    for name in COMMANDS:
        for ref in re.findall(r"spdd/template/[\w-]+\.md", read(f"spdd/commands/spdd-{name}.md")):
            assert (ROOT / ref).exists(), f"spdd-{name}.md가 없는 템플릿을 가리킴: {ref}"


def test_requirements_docs_have_required_sections():
    files = sorted((ROOT / "requirements").glob("OPSW-*.md"))
    assert [f.name[:8] for f in files] == [f"OPSW-00{n}" for n in range(2, 10)]
    for f in files:
        text = f.read_text(encoding="utf-8")
        missing = [s for s in ["담당:", "## 유저 스토리", "## 인수 조건", "## 범위 밖", "## 참고"] if s not in text]
        assert not missing, f"{f.name}에 없는 항목: {missing}"


SPDD_DOCS = ["AGENTS.md", *[f"spdd/commands/spdd-{n}.md" for n in COMMANDS]]


def test_spdd_filenames_have_no_glob_brackets():
    # [Feat] 같은 대괄호는 셸 glob과 PowerShell 경로에서 문자 클래스로 해석되어 파일을 못 찾는다
    for rel in SPDD_DOCS:
        assert not re.search(r"\[(Analysis|Feat|Fix|Test|<Type>)\]", read(rel)), rel


def test_no_slash_command_form_is_advertised():
    # 네이티브 래퍼가 없으므로 /spdd-… 형태는 각 도구에서 '알 수 없는 명령'이 된다
    for rel in SPDD_DOCS:
        assert not re.search(r"(?<![\w/])/spdd-", read(rel)), rel
