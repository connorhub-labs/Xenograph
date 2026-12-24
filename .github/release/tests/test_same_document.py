"""Two builds that add the same document ID (release.split_documents)."""
import os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import release  # noqa: E402

IDENT = ["-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "core.autocrlf=false"]


class SameDocumentTwice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = self.tmp.name
        self.env = {k: os.environ.get(k) for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL")}
        os.environ.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org", GIT_COMMITTER_NAME="t",
                          GIT_COMMITTER_EMAIL="t@example.org")
        self.g("init", "-q", "-b", "main")
        self.put("data/topics/t.yaml", "id: t\nsources:\n  - doc-old\n")
        self.commit("base")

    def tearDown(self):
        for k, v in self.env.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        self.tmp.cleanup()

    def g(self, *a):
        return subprocess.run(["git", "-C", self.r, *IDENT, *a], check=True, capture_output=True, text=True).stdout

    def put(self, f, text):
        full = os.path.join(self.r, f)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", newline="") as fh:
            fh.write(text)

    def get(self, f):
        with open(os.path.join(self.r, f)) as fh:
            return fh.read()

    def commit(self, m):
        self.g("add", "-A")
        self.g("commit", "-qm", m)

    def branch(self, name, files):
        self.g("checkout", "-q", "-b", name, "main")
        for f, t in files.items():
            self.put(f, t)
        self.commit(name)
        self.g("update-ref", "refs/remotes/origin/build/" + name, "HEAD")
        self.g("checkout", "-q", "main")

    def merge(self, name):
        good, files = release.merge_one(self.r, name, check_in_resolver=False)
        if good:
            self.g("commit", "-q", "--no-edit")
        return good, files

    def two(self, dir_a, dir_b, text_b="id: doc-list\ntitle: entry B\n"):
        self.branch("e-a1950", {f"data/documents/{dir_a}/doc-list.yaml": "id: doc-list\ntitle: entry A\n",
                                "data/events/a.yaml": "id: a\nsource: doc-list\n"})
        self.branch("e-b1960", {f"data/documents/{dir_b}/doc-list.yaml": text_b,
                                "data/events/b.yaml": "id: b\nsource: doc-list\nother: doc-list-page-2\n"})
        self.assertTrue(self.merge("e-a1950")[0])
        return self.merge("e-b1960")

    def check_split(self, dir_a, dir_b):
        self.assertTrue(self.two(dir_a, dir_b)[0])
        self.assertEqual(self.get(f"data/documents/{dir_a}/doc-list.yaml"), "id: doc-list\ntitle: entry A\n")
        self.assertEqual(self.get(f"data/documents/{dir_b}/doc-list-b1960.yaml"), "id: doc-list-b1960\ntitle: entry B\n")
        self.assertEqual(self.get("data/events/a.yaml"), "id: a\nsource: doc-list\n")
        self.assertEqual(self.get("data/events/b.yaml"), "id: b\nsource: doc-list-b1960\nother: doc-list-page-2\n")
        self.assertEqual(len(self.g("ls-files", "data/documents").split()), 2)
        self.assertEqual(self.g("status", "--porcelain"), "")

    def test_other_year(self):
        self.check_split("1950", "2026")

    def test_same_path(self):
        self.check_split("1950", "1950")

    def test_identical_kept_once(self):
        self.assertTrue(self.two("1950", "2026", "id: doc-list\ntitle: entry A\n")[0])
        self.assertEqual(self.g("ls-files", "data/documents").split(), ["data/documents/1950/doc-list.yaml"])
        self.assertIn("source: doc-list\n", self.get("data/events/b.yaml"))

    def test_shared_file_same_line_needs_judgement(self):
        for n in ("a", "b"):
            self.branch(f"e-{n}", {f"data/documents/19{n}/doc-list.yaml": f"id: doc-list\ntitle: {n}\n",
                                   "data/topics/t.yaml": "id: t\nsources:\n  - doc-old\n  - doc-list\n"})
        self.assertTrue(self.merge("e-a")[0])
        self.assertFalse(self.merge("e-b")[0])

    def test_same_person_still_conflicts(self):
        for n in ("a", "b"):
            self.branch(f"e-{n}", {"data/people/p.yaml": f"id: p\nname: {n}\n"})
        self.assertTrue(self.merge("e-a")[0])
        self.assertFalse(self.merge("e-b")[0])


if __name__ == "__main__":
    unittest.main()
