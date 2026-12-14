"""Format and privacy checks for the skills in this tap (Python standard library only).

The frontmatter rules mirror how Hermes Agent reads a SKILL.md (checked against
NousResearch/hermes-agent commit 776a61c):

* tools/skills_hub_models.py ``_parse_frontmatter``: strip a UTF-8 BOM, require a
  leading ``---``, find the closing fence with ``\\n---\\s*\\n`` and load the block
  as a YAML mapping.
* tools/skill_manager_tool.py ``_validate_frontmatter`` and its constants: ``name``
  and ``description`` present, description at most 1024 characters, a non-empty
  body, SKILL.md at most 100,000 characters, support files at most 1 MiB, names
  matching ``^[a-z0-9][a-z0-9._-]*$`` and at most 64 characters.
* tests/skills/test_authoring_standards.py (the standard for Hermes' own skills):
  fields version/author/license/platforms, tags, name equal to the directory,
  description within the 60-character skill index and ending with a period,
  resolvable related_skills, no machine-local paths, paste-safe shell snippets.

PyYAML is not used. ``parse_yaml_subset`` accepts only the small YAML subset these
skills use and fails on anything else, so it is stricter than Hermes, never looser.
"""

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"

MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024
SKILL_PROMPT_DESC_LIMIT = 60
MAX_SKILL_CONTENT_CHARS = 100_000
MAX_SKILL_FILE_BYTES = 1_048_576
VALID_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
FRONTMATTER_END_RE = re.compile(r"\n---\s*\n")
REQUIRED_FIELDS = ("name", "description", "version", "author", "license", "platforms")
PLATFORMS = {"linux", "macos", "windows"}
MARKETING = re.compile(
    r"\b(powerful|comprehensive|seamless|revolutionary|cutting-edge|state-of-the-art)\b", re.IGNORECASE)
MACHINE_LOCAL = re.compile(r"/home/(?!runner\b)[a-z0-9_-]+/|[A-Z]:\\+Users\\+(?!<)|/Users/[A-Za-z0-9_-]+/")
SHELL_FENCE_OPEN = re.compile(r"^\s*(`{3,}|~{3,})\s*(bash|sh|shell|zsh|console)\b", re.IGNORECASE)
CONTINUATION_THEN_COMMENT = re.compile(r"\\\s+#")
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)\)")

EXPECTED_SKILLS = {
    "grill", "prose-humanizer", "linkedin-draft", "brain-drainage", "codebase-design", "domain-modeling",
    "improve-codebase-architecture", "deploy-workflow", "forge-bulk-op-pattern", "vite-base-forge",
    "local-inference",
}

# Privacy: strings that must not appear anywhere in the repository's text files.
FORBIDDEN_EVERYWHERE = [
    (re.compile(r"sekhmet", re.IGNORECASE), "private host name"),
    (re.compile(r"AskUserQuestion|\bWebFetch\b|\bWebSearch\b|mcp__"), "Claude Code tool name"),
    (re.compile(r"Claude Code|\.claude/"), "Claude Code reference"),
    (re.compile(r"\bkherep[-/]", re.IGNORECASE), "Kherep skill name or path"),
    (re.compile(r"confluence\.json"), "Kherep configuration file"),
    (re.compile(r"\bMaestro\b"), "Kherep role name"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"), "email address"),
    (re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])"), "IPv4 address"),
    (re.compile(r"https?://(?!<)[A-Za-z0-9.-]*\.atlassian\.net", re.IGNORECASE), "Atlassian site URL"),
    (re.compile(r"\.(?:local|lan|internal|corp)\b(?![-.\w])"), "internal host name"),
]
# Issue keys such as ABC-123. Only these generic placeholders are allowed.
ISSUE_KEY_RE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")
ALLOWED_ISSUE_KEYS = {"KEY-1", "KEY-12", "KEY-123", "ADR-0007", "LICENSE-2"}
# The product name may appear in attribution (frontmatter author, NOTICE, README) but not in skill bodies.
FORBIDDEN_IN_SKILL_BODY = [(re.compile(r"\bkherep\b", re.IGNORECASE), "Kherep reference in skill text")]
GENERATED_FILES = {".coverage", "coverage.xml"}
TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ""}


# --- Minimal YAML subset -----------------------------------------------------------------

class YamlSubsetError(ValueError):
    pass


def _scalar(raw):
    raw = raw.strip()
    if raw == "":
        return None
    if raw[0] in "\"'":
        quote = raw[0]
        if len(raw) < 2 or raw[-1] != quote:
            raise YamlSubsetError(f"unterminated quoted scalar: {raw!r}")
        inner = raw[1:-1]
        return inner.replace("''", "'") if quote == "'" else inner.replace('\\"', '"')
    if raw.startswith("["):
        if not raw.endswith("]"):
            raise YamlSubsetError(f"unterminated flow sequence: {raw!r}")
        inner = raw[1:-1].strip()
        return [] if not inner else [_scalar(item) for item in inner.split(",")]
    if raw[0] in "{&*!|>%@`":
        raise YamlSubsetError(f"unsupported YAML construct: {raw!r}")
    if ": " in raw or raw.endswith(":") or " #" in raw:
        raise YamlSubsetError(f"plain scalar that YAML would not read as one string: {raw!r}")
    return raw


def parse_yaml_subset(text):
    """Block mappings (two-space indent), plain or quoted scalars and flow sequences."""
    root = {}
    stack = [(-1, root)]
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[: len(line) - len(line.lstrip())]:
            raise YamlSubsetError(f"line {number}: tab indentation")
        indent = len(line) - len(line.lstrip(" "))
        match = re.match(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$", line.strip())
        if not match:
            raise YamlSubsetError(f"line {number}: expected 'key: value', got {line.strip()!r}")
        # The root entry has indent -1, so the stack never empties.
        while indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        key, value = match.group(1), match.group(2)
        if key in parent:
            raise YamlSubsetError(f"line {number}: duplicate key {key!r}")
        if value is None or value.strip() == "":
            child = {}
            parent[key] = child
            stack.append((indent, child))
        else:
            parent[key] = _scalar(value)
    return root


def split_frontmatter(content):
    """(frontmatter_text, body) using Hermes' fence rules; raises AssertionError when invalid."""
    content = content.lstrip("﻿")
    if not content.startswith("---"):
        raise AssertionError("SKILL.md must start with YAML frontmatter (---)")
    end = FRONTMATTER_END_RE.search(content[3:])
    if not end:
        raise AssertionError("SKILL.md frontmatter is not closed")
    return content[3 : end.start() + 3], content[end.end() + 3 :]


def load_skill(skill_dir):
    content = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    fm_text, body = split_frontmatter(content)
    return parse_yaml_subset(fm_text), body, content


def checkable_links(text):
    """Markdown link targets the hub would resolve: no URLs, in-page anchors or mailto links."""
    return [target for target in MD_LINK_RE.findall(text)
            if "://" not in target and not target.startswith(("#", "mailto:"))]


def unsafe_shell_lines(content):
    """Line numbers inside shell fences where a backslash continuation is followed by a comment."""
    unsafe = []
    fence = None
    for number, line in enumerate(content.splitlines(), 1):
        if fence is None:
            match = SHELL_FENCE_OPEN.match(line)
            fence = match.group(1) if match else None
            continue
        if line.strip().startswith(fence):
            fence = None
            continue
        if CONTINUATION_THEN_COMMENT.search(line):
            unsafe.append(number)
    return unsafe


def skill_dirs():
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


def text_files(root=REPO):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" in rel.parts or "__pycache__" in rel.parts or not path.is_file():
            continue
        # Coverage data files are binary and never committed (see .gitignore).
        if path.name in GENERATED_FILES:
            continue
        if path.suffix in TEXT_SUFFIXES and path.name != "test_skills.py":
            yield path


# --- Tests -----------------------------------------------------------------------------

class YamlSubsetTests(unittest.TestCase):
    def test_parser_reads_the_frontmatter_shape(self):
        parsed = parse_yaml_subset(
            'name: x\ndescription: "A b."\nplatforms: [linux, macos]\nmetadata:\n  hermes:\n    tags: [A, B]\n')
        self.assertEqual(parsed["metadata"]["hermes"]["tags"], ["A", "B"])
        self.assertEqual(parsed["description"], "A b.")

    def test_parser_refuses_ambiguous_plain_scalar(self):
        with self.assertRaises(YamlSubsetError):
            parse_yaml_subset("description: Use when: something\n")

    def test_scalar_edge_values(self):
        self.assertIsNone(_scalar("   "))
        self.assertEqual(_scalar("'it''s'"), "it's")
        self.assertEqual(_scalar('"say \\"hi\\""'), 'say "hi"')
        self.assertEqual(_scalar("[]"), [])
        self.assertEqual(_scalar("[ ]"), [])
        self.assertEqual(_scalar("[a, 'b', ]"), ["a", "b", None])
        self.assertEqual(_scalar("plain text"), "plain text")

    def test_scalar_errors(self):
        for raw in ('"', "'open", '"open', "[a, b", "{a: b}", "&anchor", "*alias", "!tag", "|", ">",
                    "%x", "@x", "`x", "key:", "a: b", "value # comment"):
            with self.subTest(raw=raw), self.assertRaises(YamlSubsetError):
                _scalar(raw)

    def test_parser_skips_blank_and_comment_lines(self):
        parsed = parse_yaml_subset("\n# comment\n  # indented comment\nname: x\n   \n")
        self.assertEqual(parsed, {"name": "x"})

    def test_parser_reads_empty_value_as_mapping(self):
        self.assertEqual(parse_yaml_subset("a:\nb: c\n"), {"a": {}, "b": "c"})
        self.assertEqual(parse_yaml_subset("a:   \n  b: c\n"), {"a": {"b": "c"}})

    def test_parser_errors(self):
        cases = {
            "tab indentation": "a:\n\tb: c\n",
            "not a mapping line": "- item\n",
            "duplicate key": "a: b\na: c\n",
            "nested duplicate key": "m:\n  a: b\n  a: c\n",
            "bad scalar": "a: [x\n",
        }
        for label, text in cases.items():
            with self.subTest(label), self.assertRaises(YamlSubsetError):
                parse_yaml_subset(text)

    def test_fence_rules_match_hermes(self):
        with self.assertRaises(AssertionError):
            split_frontmatter("name: x\n")
        with self.assertRaises(AssertionError):
            split_frontmatter("---\nname: x\n")
        fm, body = split_frontmatter("﻿---\nname: x\n---\nBody\n")
        self.assertEqual(fm.strip(), "name: x")
        self.assertEqual(body, "Body\n")


class ContentHelperTests(unittest.TestCase):
    def test_text_files_skips_generated_and_binary_paths(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in (".coverage", "coverage.xml", "notes.md", "image.png"):
                (root / name).write_bytes(b"x")
            (root / "__pycache__").mkdir()
            (root / "__pycache__" / "cached.py").write_bytes(b"x")
            self.assertEqual([p.name for p in text_files(root)], ["notes.md"])

    def test_checkable_links_skip_urls_anchors_and_mail(self):
        text = ("[a](references/x.md) [b](https://example.org/x) [c](#section) "
                "[d](mailto:someone) [e](DEEP.md#part)")
        self.assertEqual(checkable_links(text), ["references/x.md", "DEEP.md#part"])
        self.assertEqual(checkable_links("no links here"), [])

    def test_unsafe_shell_lines_only_inside_shell_fences(self):
        content = "\n".join([
            "outside \\ # not a shell block",   # 1: outside any fence
            "```python",                        # 2: not a shell fence
            "x = 1 \\ # ignored",               # 3: still outside a shell fence
            "```",                              # 4
            "```bash",                          # 5: opens a shell fence
            "echo ok \\",                       # 6: safe continuation
            "  --flag \\ # breaks paste",       # 7: unsafe
            "```",                              # 8: closes the fence
            "after \\ # outside again",         # 9
            "~~~~ sh",                          # 10: tilde fence
            "a \\  # also unsafe",              # 11
            "~~~~",                             # 12
        ])
        self.assertEqual(unsafe_shell_lines(content), [7, 11])
        self.assertEqual(unsafe_shell_lines("```bash\necho ok\n```\n"), [])


class SkillTapTests(unittest.TestCase):
    def test_expected_skills_present(self):
        names = {p.name for p in skill_dirs()}
        self.assertEqual(names, EXPECTED_SKILLS)

    def test_layout_is_one_level_deep(self):
        # GitHubSource._list_skills_in_repo lists only the direct children of the tap path.
        for skill_dir in skill_dirs():
            with self.subTest(skill=skill_dir.name):
                self.assertTrue((skill_dir / "SKILL.md").is_file(), "missing SKILL.md")
                self.assertFalse(skill_dir.name.startswith((".", "_")), "hidden directories are skipped")
        for path in SKILLS.iterdir():
            self.assertTrue(path.is_dir(), f"unexpected file at tap root: {path.name}")

    def test_frontmatter(self):
        all_names = {p.name for p in skill_dirs()}
        for skill_dir in skill_dirs():
            with self.subTest(skill=skill_dir.name):
                fm, body, content = load_skill(skill_dir)
                missing = [f for f in REQUIRED_FIELDS if f not in fm]
                self.assertFalse(missing, f"missing fields {missing}")
                name = fm["name"]
                self.assertEqual(name, skill_dir.name, "name must match the folder")
                self.assertLessEqual(len(name), MAX_NAME_LENGTH)
                self.assertRegex(name, VALID_NAME_RE)
                desc = str(fm["description"] or "")
                self.assertTrue(desc.strip(), "description is empty")
                self.assertLessEqual(len(desc), MAX_DESCRIPTION_LENGTH)
                self.assertLessEqual(len(desc), SKILL_PROMPT_DESC_LIMIT, "description exceeds the skill index")
                self.assertTrue(desc.rstrip().endswith("."), "description must end with a period")
                self.assertIsNone(MARKETING.search(desc), "marketing word in description")
                self.assertTrue(body.strip(), "SKILL.md needs content after the frontmatter")
                self.assertLessEqual(len(content), MAX_SKILL_CONTENT_CHARS)
                platforms = fm["platforms"]
                self.assertIsInstance(platforms, list)
                self.assertTrue(set(platforms) <= PLATFORMS, f"unknown platforms {platforms}")
                hermes = (fm.get("metadata") or {}).get("hermes") or {}
                self.assertTrue(hermes.get("tags"), "no metadata.hermes.tags")
                dangling = [r for r in hermes.get("related_skills") or [] if r not in all_names]
                self.assertFalse(dangling, f"dangling related_skills {dangling}")

    def test_support_files(self):
        for skill_dir in skill_dirs():
            for path in skill_dir.rglob("*"):
                rel = path.relative_to(skill_dir)
                with self.subTest(file=str(path.relative_to(REPO))):
                    self.assertFalse(path.is_symlink(), "symlinks are rejected by the hub")
                    self.assertFalse(any(part.startswith(".") for part in rel.parts), "dotfiles are skipped")
                    if path.is_file():
                        self.assertLessEqual(path.stat().st_size, MAX_SKILL_FILE_BYTES)

    def test_relative_links_resolve_inside_the_skill(self):
        # The hub resolves support files from links in SKILL.md (tools/skills_hub_models.py
        # _referenced_support_paths); links inside example documents are illustrations.
        for skill_dir in skill_dirs():
            for md in [skill_dir / "SKILL.md"]:
                text = md.read_text(encoding="utf-8")
                for target in checkable_links(text):
                    path = target.split("#", 1)[0]
                    with self.subTest(file=str(md.relative_to(REPO)), link=target):
                        resolved = (md.parent / path).resolve()
                        self.assertTrue(resolved.is_file(), "link target missing")
                        self.assertTrue(resolved.is_relative_to(skill_dir.resolve()), "link leaves the skill")

    def test_no_machine_local_paths_and_paste_safe_shell(self):
        for skill_dir in skill_dirs():
            _, _, content = load_skill(skill_dir)
            with self.subTest(skill=skill_dir.name):
                self.assertIsNone(MACHINE_LOCAL.search(content))
                self.assertEqual(unsafe_shell_lines(content), [], "continuation followed by a comment")

    def test_skills_sh_groupings_cover_every_skill(self):
        data = json.loads((REPO / "skills.sh.json").read_text(encoding="utf-8"))
        listed = [s for group in data["groupings"] for s in group["skills"]]
        self.assertEqual(sorted(listed), sorted(EXPECTED_SKILLS))
        self.assertEqual(len(listed), len(set(listed)), "a skill appears in two groupings")


class PrivacyTests(unittest.TestCase):
    def test_forbidden_strings(self):
        for path in text_files():
            text = path.read_text(encoding="utf-8")
            rel = str(path.relative_to(REPO))
            for pattern, label in FORBIDDEN_EVERYWHERE:
                with self.subTest(file=rel, rule=label):
                    match = pattern.search(text)
                    self.assertIsNone(match, f"{label}: {match.group(0) if match else ''!r}")
            keys = set(ISSUE_KEY_RE.findall(text)) - ALLOWED_ISSUE_KEYS
            with self.subTest(file=rel, rule="issue keys"):
                self.assertFalse(keys, f"tracker keys {sorted(keys)}")

    def test_skill_text_has_no_product_references(self):
        for skill_dir in skill_dirs():
            for md in skill_dir.rglob("*.md"):
                text = md.read_text(encoding="utf-8")
                if md.name == "SKILL.md":
                    _, text = split_frontmatter(text)
                for pattern, label in FORBIDDEN_IN_SKILL_BODY:
                    with self.subTest(file=str(md.relative_to(REPO))):
                        self.assertIsNone(pattern.search(text), label)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
