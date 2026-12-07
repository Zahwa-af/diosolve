"""Uji kesiapan deployment ke Render (dijalankan sebelum mengunggah ke GitHub)."""

import ast
import os
import re
import runpy
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".venv", "venv", "__pycache__", ".git", "review", "questions", "mocks"}


def read_path(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def read(name):
    return read_path(os.path.join(ROOT, name))


def exists_exact_case(rel_path, base=ROOT):
    """Ada dengan huruf besar/kecil yang persis sama? Linux (server Render) membedakannya, Windows tidak."""
    current = base
    for part in rel_path.replace("\\", "/").split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            current = os.path.dirname(current)
            continue
        if not os.path.isdir(current) or part not in os.listdir(current):
            return False
        current = os.path.join(current, part)
    return True


def project_files(extensions):
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(extensions):
                yield os.path.join(folder, name)


class TestRequirements(unittest.TestCase):
    def test_every_imported_package_is_listed(self):
        listed = {
            re.split(r"[=<>;\s]", line, maxsplit=1)[0].lower()
            for line in read("requirements.txt").splitlines()
            if line.strip() and not line.startswith("#")
        }
        local = {"app", "icons", "wsgi", "diosolve", "tests"}
        for path in [os.path.join(ROOT, n) for n in ("app.py", "icons.py", "wsgi.py")] + list(
            project_files(".py")
        ):
            if os.sep + "tests" + os.sep in path or path.endswith("gunicorn.conf.py"):
                continue
            tree = ast.parse(read_path(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module]
                else:
                    continue
                for name in names:
                    top = name.split(".")[0]
                    if top in sys.stdlib_module_names or top in local or top == "__future__":
                        continue
                    self.assertIn(top.lower(), listed, f"{top} (dipakai di {os.path.basename(path)}) belum ada di requirements.txt")

    def test_gunicorn_only_outside_windows(self):
        self.assertRegex(read("requirements.txt"), r'(?m)^gunicorn==[\d.]+; platform_system != "Windows"$')


class TestServerConfig(unittest.TestCase):
    def test_gunicorn_binds_to_port_variable(self):
        with mock.patch.dict(os.environ, {"PORT": "12345"}):
            cfg = runpy.run_path(os.path.join(ROOT, "gunicorn.conf.py"))
        self.assertEqual(cfg["bind"], "0.0.0.0:12345")
        env = {k: v for k, v in os.environ.items() if k not in ("PORT", "WEB_CONCURRENCY")}
        with mock.patch.dict(os.environ, env, clear=True):
            cfg = runpy.run_path(os.path.join(ROOT, "gunicorn.conf.py"))
        self.assertEqual(cfg["bind"], "0.0.0.0:10000")  # nilai PORT bawaan Render
        self.assertEqual(cfg["workers"], 2)

    def test_render_blueprint(self):
        text = read("render.yaml")
        for line in (
            "runtime: python",
            "plan: free",
            "buildCommand: pip install -r requirements.txt",
            "startCommand: gunicorn --config gunicorn.conf.py app:app",
            "healthCheckPath: /",
        ):
            self.assertIn(line, text)
        self.assertIn("gunicorn --config gunicorn.conf.py app:app", read("Procfile"))

    def test_python_version_file(self):
        self.assertRegex(read(".python-version").strip(), r"^3\.(1[0-9])\.\d+$")

    def test_dev_server_host(self):
        from app import default_host

        clean = {k: v for k, v in os.environ.items() if k not in ("PORT", "HOST")}
        with mock.patch.dict(os.environ, clean, clear=True):
            self.assertEqual(default_host(), "127.0.0.1")  # komputer sendiri
        with mock.patch.dict(os.environ, dict(clean, PORT="10000"), clear=True):
            self.assertEqual(default_host(), "0.0.0.0")  # hosting

    def test_production_mode_and_entrypoints(self):
        from app import app
        from wsgi import application

        self.assertIs(application, app)
        self.assertFalse(app.debug)
        self.assertFalse(app.testing)


class TestPathsAndStaticFiles(unittest.TestCase):
    def test_template_and_static_references_match_exact_case(self):
        refs = []
        for path in project_files(".html"):
            text = read_path(path)
            refs += [("static/" + f) for f in re.findall(r"url_for\('static',\s*filename=['\"]([^'\"]+)", text)]
            refs += [("templates/" + f) for f in re.findall(r"\{%-?\s*(?:extends|include|import|from)\s+['\"]([^'\"]+)", text)]
        refs += [("templates/" + f) for f in re.findall(r"render_template\(\s*\"([^\"]+)\"", read("app.py"))]
        css = read("static/css/style.css")
        refs += [os.path.normpath("static/css/" + f).replace("\\", "/") for f in re.findall(r"url\(\"?([^\")]+)", css)]
        self.assertGreater(len(refs), 15)
        for ref in refs:
            self.assertTrue(exists_exact_case(ref), f"File tidak ditemukan (periksa huruf besar/kecil): {ref}")

    def test_static_files_served_with_correct_type(self):
        from app import app

        client = app.test_client()
        for url, kind in [
            ("/static/css/style.css", "text/css"),
            ("/static/js/main.js", "javascript"),
            ("/static/img/favicon.svg", "image/svg+xml"),
            ("/static/fonts/inter-latin-wght-normal.woff2", "font/woff2"),
        ]:
            response = client.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertGreater(len(response.data), 100, url)
            self.assertIn(kind, response.content_type, url)
            response.close()

    def test_every_template_compiles(self):
        from app import app

        names = app.jinja_env.list_templates()
        self.assertGreaterEqual(len(names), 9)
        for name in names:
            app.jinja_env.get_template(name)


class TestNoSecrets(unittest.TestCase):
    PATTERNS = [
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"\bsk-[A-Za-z0-9]{20,}",
        r"\bAKIA[0-9A-Z]{16}\b",
        r"\bgh[pousr]_[A-Za-z0-9]{30,}",
        r"(?i)\b(password|passwd|api_key|apikey|secret_key|access_token)\s*[=:]\s*['\"][^'\"]{4,}['\"]",
    ]

    def test_gitignore_excludes_local_and_secret_files(self):
        lines = read(".gitignore").splitlines()
        for entry in (".venv/", "__pycache__/", ".env"):
            self.assertIn(entry, lines)

    def test_no_secret_in_project_files(self):
        exts = (".py", ".html", ".css", ".js", ".md", ".txt", ".yaml", ".yml", ".json", ".bat", ".cfg", ".toml")
        for path in project_files(exts):
            if path.endswith("test_deploy.py"):
                continue
            text = read_path(path)
            for pattern in self.PATTERNS:
                self.assertIsNone(re.search(pattern, text), f"Kemungkinan rahasia di {path}")
        self.assertFalse(exists_exact_case(".env"), "File .env tidak boleh ada di folder proyek yang diunggah")


if __name__ == "__main__":
    unittest.main()
