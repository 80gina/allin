"""진짜 git 저장소(임시 폴더)와 가짜 AI 서버로 검사한다. 키나 인터넷이 필요 없다.

    python -m unittest discover tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from gitgen import convention, format_rules, git_info, safety  # noqa: E402

FAKE_KEY = "test-key-not-real"


class FakeAI(BaseHTTPRequestHandler):
    status = 200
    answer = "feat: 인사 함수 추가\n\n- hello.py 에 greet 함수를 추가"
    requests = []

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        FakeAI.requests.append((self.path, self.headers["x-goog-api-key"], json.loads(body)))
        if FakeAI.status == 200:
            data = {"candidates": [{"content": {"parts": [{"text": FakeAI.answer}]}}]}
        else:
            data = {"error": {"message": "API key not valid"}}
        payload = json.dumps(data).encode()
        self.send_response(FakeAI.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


class CliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeAI)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "tester")
        self.git("config", "user.email", "tester@example.com")
        (self.repo / "hello.py").write_text("print('hi')\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "init")
        FakeAI.status, FakeAI.requests = 200, []
        FakeAI.answer = "feat: 인사 함수 추가\n\n- hello.py 에 greet 함수를 추가"

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def change(self, text="def greet():\n    return 'hi'\n"):
        (self.repo / "hello.py").write_text(text, encoding="utf-8")

    def cli(self, *args, key=FAKE_KEY, base=None):
        env = {**os.environ, "AI_API_BASE": base or self.base, "PYTHONUTF8": "1"}
        env.pop("AI_API_KEY", None)
        if key:
            env["AI_API_KEY"] = key
        done = subprocess.run([sys.executable, str(ROOT / "main.py"), *args], cwd=self.repo, env=env,
                              capture_output=True, encoding="utf-8", timeout=60)
        self.assertNotIn("Traceback", done.stdout + done.stderr)
        self.assertNotIn(FAKE_KEY, done.stdout + done.stderr)
        return done

    def test_no_changes(self):
        done = self.cli("commit")
        self.assertEqual(done.returncode, 0)
        self.assertIn("변경 사항이 없습니다", done.stdout)
        self.assertEqual(FakeAI.requests, [])

    def test_missing_key(self):
        self.change()
        done = self.cli("commit", key=None)
        self.assertEqual(done.returncode, 1)
        self.assertIn("AI_API_KEY 환경변수가 설정되지 않았습니다", done.stdout)

    def test_not_a_repository(self):
        with tempfile.TemporaryDirectory() as plain:
            self.repo, keep = Path(plain), self.repo
            done = self.cli("commit")
            self.repo = keep
        self.assertIn("Git 저장소가 아닙니다", done.stdout)

    def test_commit_calls_once_with_options(self):
        self.change()
        done = self.cli("commit", "--model", "my-model", "--temperature", "0.9", "--max-tokens", "300")
        self.assertIn("--- Commit Message ---\nfeat: 인사 함수 추가", done.stdout)
        self.assertEqual(len(FakeAI.requests), 1)
        path, key, body = FakeAI.requests[0]
        self.assertEqual(path, "/models/my-model:generateContent")
        self.assertEqual(key, FAKE_KEY)
        self.assertEqual(body["generationConfig"], {"temperature": 0.9, "maxOutputTokens": 300})
        self.assertIn("def greet", body["contents"][0]["parts"][0]["text"])

    def test_pr_has_three_sections(self):
        self.change()
        FakeAI.answer = "feat: 인사 기능\n## Why\n- 인사가 필요함\n## What\n- greet 추가"
        done = self.cli("pr")
        for header in ("## Why", "## What", "## How to Test"):
            self.assertIn(header, done.stdout)
        self.assertIn("현재 브랜치: main", done.stdout)
        self.assertIn("'How to Test' 항목이 비어", done.stdout)

    def test_safe_mode_hides_secrets(self):
        self.change('API_KEY = "abcd1234secretvalue"\nmail = "someone@example.com"\n')
        done = self.cli("commit")
        sent = FakeAI.requests[0][2]["contents"][0]["parts"][0]["text"]
        self.assertNotIn("abcd1234secretvalue", sent)
        self.assertNotIn("someone@example.com", sent)
        self.assertIn("비밀값 2곳 가림", done.stdout)
        self.cli("commit", "--no-safe-mode")
        self.assertIn("abcd1234secretvalue", FakeAI.requests[1][2]["contents"][0]["parts"][0]["text"])

    def test_auth_error(self):
        self.change()
        FakeAI.status = 401
        done = self.cli("commit")
        self.assertEqual(done.returncode, 1)
        self.assertIn("HTTP 401 인증 실패", done.stdout)

    def test_network_error(self):
        self.change()
        done = self.cli("commit", base="http://127.0.0.1:9")
        self.assertEqual(done.returncode, 1)
        self.assertIn("네트워크 오류", done.stdout)

    def test_does_not_commit(self):
        self.change()
        self.cli("commit")
        log = subprocess.run(["git", "log", "--oneline"], cwd=self.repo, capture_output=True, encoding="utf-8")
        self.assertEqual(len(log.stdout.splitlines()), 1)


class RuleTest(unittest.TestCase):
    def test_extra_secret_patterns(self):
        text = "\n".join(["xoxb-1234567890-abcdefgh", "Authorization: Bearer abcdefghijklmnopqrstuvwxyz",
                          "postgres://admin:fakepass@db.local/app", "900101-1234567"])
        masked, count = safety.mask(text)
        self.assertEqual(count, 4)
        for secret in ("xoxb-", "abcdefghijklmnop", "fakepass", "1234567"):
            self.assertNotIn(secret, masked)

    def test_convention(self):
        team = convention.load(ROOT / "convention.example.json")
        self.assertIn("feat, fix, docs", convention.prompt_text(team))
        self.assertEqual(convention.apply_prefix("feat: 추가", team), "[영드림] feat: 추가")
        self.assertEqual(convention.apply_prefix("[영드림] fix: 수정", team), "[영드림] fix: 수정")

    def test_title_limits(self):
        title, _, notes = format_rules.commit_message("feat: " + "가" * 100, [])
        self.assertEqual(len(title), 72)
        self.assertTrue(notes)
        title, _, _ = format_rules.pull_request("feat: " + "가" * 100)
        self.assertEqual(len(title), 80)

    def test_code_fence_removed(self):
        title, body, _ = format_rules.commit_message("```\nfix: 오타\n\n* README.md 수정\n```", [])
        self.assertEqual((title, body), ("fix: 오타", "- README.md 수정"))

    def test_secret_file_and_limits(self):
        diff = "diff --git a/.env b/.env\n+X=1\n" + "".join(
            f"diff --git a/f{i}.txt b/f{i}.txt\n" + "+line\n" * 30 for i in range(12))
        text, _, report = safety.apply(diff, [("M", ".env")])
        self.assertEqual(report.skipped, 1)
        self.assertNotIn("+X=1", text)
        self.assertTrue(report.truncated)
        self.assertLessEqual(len(text.splitlines()), safety.MAX_LINES)

    def test_parse_status(self):
        branch, files = git_info.parse_status("## feature/x...origin/feature/x\n M a.py\n?? b.py\nR  old -> new\n")
        self.assertEqual(branch, "feature/x")
        self.assertEqual(files, [("M", "a.py"), ("??", "b.py"), ("R", "new")])


if __name__ == "__main__":
    unittest.main()
