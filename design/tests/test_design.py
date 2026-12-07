"""Tests for design/scripts. Run: python3 -m unittest discover -s design/tests -v"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
CHECK = str(SCRIPTS / "check-consumer")
GIT = ["git", "-c", "user.email=t@example.com", "-c", "user.name=t"]


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def init_consumer(tmp, css="a{color:var(--gold)}\n"):
    run(["git", "init", "-q", "-b", "main"], tmp)
    (tmp / "src").mkdir()
    (tmp / "src" / "app.css").write_text(css)
    vendored = tmp / "design" / "vendor"
    vendored.mkdir(parents=True)
    (vendored / "tokens.css").write_bytes(b":root{--gold:#d6bd85}\n")
    import hashlib
    h = hashlib.sha256((vendored / "tokens.css").read_bytes()).hexdigest()
    (tmp / "design.lock.json").write_text(json.dumps({
        "source": "runeops/kitguide", "ref": "abc",
        "files": {"design/vendor/tokens.css": {"from": "design/dist-tokens/tokens.css", "sha256": h}}}))
    run(["git", "add", "-A"], tmp)
    run(GIT + ["commit", "-qm", "base"], tmp)


class BuildTokens(unittest.TestCase):
    def test_outputs_are_fresh(self):
        r = run(["python3", str(SCRIPTS / "build-tokens"), "--check"], ".")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_lua_output_quotes_keys_and_is_valid(self):
        lua = (SCRIPTS.parent / "dist-tokens/kitguide-colors.lua").read_text()
        self.assertIn('["surface_raised"] = {', lua)

    def test_brand_has_no_tagline(self):
        tokens = json.loads((SCRIPTS.parent / "tokens.json").read_text())
        self.assertEqual(tokens["brand"], {"name": "Kitguide", "mark": "K", "tagline": None, "markFont": "serif"})


class SyncDesign(unittest.TestCase):
    def _front(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes; sync-design requires a clean tree")
        return front

    def test_sync_then_check_then_resync_same_options(self):
        front = self._front()
        with tempfile.TemporaryDirectory() as d:
            consumer = Path(d)
            run(["git", "init", "-q", "-b", "main"], consumer)
            sync = [str(SCRIPTS / "sync-design"), "--to", str(consumer), "--lua", "--css-dir", "web\\src"]
            r = run(["python3", *sync], front)
            self.assertEqual(r.returncode, 0, r.stderr)
            lock = json.loads((consumer / "design.lock.json").read_text())
            self.assertIn("web/src/tokens.css", lock["files"])
            r = run(["python3", str(consumer / "design/vendor/check-consumer"), "--no-hex"], consumer)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertEqual(run(["python3", *sync], front).returncode, 0)
            # './web/src' and 'web/src' are the same destination
            r = run(["python3", *sync[:-1], "./web/src"], front)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((consumer / "web/src/tokens.css").exists())

    def test_resync_that_would_drop_a_pinned_file_is_refused_and_writes_nothing(self):
        front = self._front()
        with tempfile.TemporaryDirectory() as d:
            consumer = Path(d)
            run(["git", "init", "-q", "-b", "main"], consumer)
            self.assertEqual(run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer), "--lua"], front).returncode, 0)
            before = (consumer / "design.lock.json").read_text()
            r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer)], front)
            self.assertEqual(r.returncode, 2)
            self.assertIn("kitguide-colors.lua", r.stderr)
            self.assertEqual((consumer / "design.lock.json").read_text(), before)
            self.assertTrue((consumer / "design/vendor/kitguide-colors.lua").exists())


class SyncSafety(unittest.TestCase):
    def test_css_dir_outside_repo_is_refused(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes")
        with tempfile.TemporaryDirectory() as d:
            consumer = Path(d) / "repo"
            consumer.mkdir()
            run(["git", "init", "-q", "-b", "main"], consumer)
            r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer), "--css-dir", "../other"], front)
            self.assertEqual(r.returncode, 2)
            self.assertFalse((Path(d) / "other").exists())

    def test_symlinked_metadata_outside_repo_is_refused(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes")
        with tempfile.TemporaryDirectory() as d:
            consumer = Path(d) / "repo"
            consumer.mkdir()
            run(["git", "init", "-q", "-b", "main"], consumer)
            outside = Path(d) / "outside.json"
            outside.write_text("keep")
            os.symlink(outside, consumer / "design.lock.json")
            r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer)], front)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(outside.read_text(), "keep")
            self.assertFalse((consumer / "design").exists())

    def test_css_dir_that_is_an_existing_file_is_refused_before_any_write(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes")
        with tempfile.TemporaryDirectory() as d:
            consumer = Path(d)
            run(["git", "init", "-q", "-b", "main"], consumer)
            (consumer / "web").write_text("i am a file")
            r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer), "--css-dir", "web"], front)
            self.assertEqual(r.returncode, 2)
            self.assertFalse((consumer / "design").exists())

    def test_bad_css_dirs_are_refused_before_any_write(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes")
        for bad in ["/assets/css", ".git/hooks", "design.lock.json", "design/vendor/tokens.css/x"]:
            with self.subTest(bad), tempfile.TemporaryDirectory() as d:
                consumer = Path(d)
                run(["git", "init", "-q", "-b", "main"], consumer)
                r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer), "--css-dir", bad], front)
                self.assertEqual(r.returncode, 2, bad + r.stdout)
                self.assertFalse((consumer / "design").exists(), bad)

    def test_symlinked_outputs_inside_the_repo_are_refused(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes")
        for kind in ["file", "dir"]:
            with self.subTest(kind), tempfile.TemporaryDirectory() as d:
                consumer = Path(d)
                run(["git", "init", "-q", "-b", "main"], consumer)
                (consumer / "keep.txt").write_text("keep")
                if kind == "file":
                    (consumer / "design/vendor").mkdir(parents=True)
                    os.symlink(consumer / "keep.txt", consumer / "design/vendor/tokens.css")
                else:
                    (consumer / "elsewhere").mkdir()
                    os.symlink(consumer / "elsewhere", consumer / "design")
                r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer)], front)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual((consumer / "keep.txt").read_text(), "keep")
                self.assertEqual(list((consumer / "elsewhere").glob("**/*")) if kind == "dir" else [], [])

    def test_lock_path_outside_repo_is_refused(self):
        front = SCRIPTS.parent.parent
        if run(["git", "status", "--porcelain", "--", "design"], front).stdout.strip():
            self.skipTest("front-door design/ has uncommitted changes")
        with tempfile.TemporaryDirectory() as d:
            consumer = Path(d) / "repo"
            consumer.mkdir()
            run(["git", "init", "-q", "-b", "main"], consumer)
            victim = Path(d) / "victim.txt"
            victim.write_text("keep")
            (consumer / "design.lock.json").write_text(json.dumps({"files": {"../victim.txt": {}}}))
            r = run(["python3", str(SCRIPTS / "sync-design"), "--to", str(consumer)], front)
            self.assertEqual(r.returncode, 2)
            self.assertTrue(victim.exists())


class CheckConsumer(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        init_consumer(self.tmp)

    def tearDown(self):
        self._t.cleanup()

    def check(self, *extra):
        return run(["python3", CHECK, *extra], self.tmp)

    def head(self):
        return run(["git", "rev-parse", "HEAD"], self.tmp).stdout.strip()

    def commit(self, msg="change"):
        run(["git", "add", "-A"], self.tmp)
        run(GIT + ["commit", "-qm", msg], self.tmp)

    def write(self, rel, text):
        p = self.tmp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def assert_new(self, expected_rc, files, msg=""):
        base = self.head()
        for rel, text in files.items():
            self.write(rel, text)
        self.commit()
        r = self.check("--base", base)
        self.assertEqual(r.returncode, expected_rc, f"{msg}\n{r.stdout}{r.stderr}")
        return r

    # --- pin ---
    def test_clean_passes(self):
        self.assertEqual(self.check("--base", "HEAD").returncode, 0)

    def test_edited_vendored_file_fails(self):
        (self.tmp / "design/vendor/tokens.css").write_text(":root{--gold:#ffffff}\n")
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("differs from pinned", r.stdout)

    def test_crlf_vendored_file_passes(self):
        (self.tmp / "design/vendor/tokens.css").write_bytes(b":root{--gold:#d6bd85}\r\n")
        self.assertEqual(self.check().returncode, 0)

    def test_empty_lock_fails(self):
        (self.tmp / "design.lock.json").write_text(json.dumps({"source": "x", "ref": "y", "files": {}}))
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("must pin", r.stdout)

    def test_windows_style_lock_keys_are_normalised(self):
        lock = json.loads((self.tmp / "design.lock.json").read_text())
        lock["files"] = {k.replace("/", "\\"): v for k, v in lock["files"].items()}
        (self.tmp / "design.lock.json").write_text(json.dumps(lock))
        self.assertEqual(self.check().returncode, 0)

    def test_front_door_cross_check(self):
        fd = self.tmp / "fd"
        (fd / "design/dist-tokens").mkdir(parents=True)
        (fd / "design/dist-tokens/tokens.css").write_text(":root{--gold:#000000}\n")
        r = self.check("--front-door", str(fd))
        self.assertEqual(r.returncode, 1)
        self.assertIn("does not match front door", r.stdout)

    def test_traversal_or_unknown_source_in_lock_fails(self):
        for frm in ["../tools/desktop/src/tokens.css", "design/dist-tokens/../../x"]:
            lock = json.loads((self.tmp / "design.lock.json").read_text())
            lock["files"]["design/vendor/tokens.css"]["from"] = frm
            (self.tmp / "design.lock.json").write_text(json.dumps(lock))
            r = self.check()
            self.assertEqual(r.returncode, 1, frm)
            self.assertIn("not allowed", r.stdout)

    def test_missing_lock_is_setup_error(self):
        (self.tmp / "design.lock.json").unlink()
        self.assertEqual(self.check().returncode, 2)

    def test_lock_key_that_looks_like_a_glob_does_not_hide_files(self):
        lock = json.loads((self.tmp / "design.lock.json").read_text())
        lock["files"]["**"] = {"from": "design/dist-tokens/tokens.css", "sha256": "x"}
        (self.tmp / "design.lock.json").write_text(json.dumps(lock))
        self.write("src/new.css", "a{color:#ff00aa}\n")
        self.commit()
        r = self.check("--base", "HEAD~1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("#ff00aa", r.stdout)

    # --- new hex: what counts ---
    def test_new_hex_fails_and_existing_does_not(self):
        self.write("src/app.css", "a{color:var(--gold)}\nb{color:#abc123}\n")
        self.commit("existing")
        base = self.head()
        r = self.check("--base", base)
        self.assertEqual(r.returncode, 0)
        self.assertIn("baseline (working tree): 1 occurrences", r.stdout)
        r = self.assert_new(1, {"src/app.css": "a{color:var(--gold)}\nb{color:#abc123}\nc{color:#ff00aa}\n"})
        self.assertIn("#ff00aa", r.stdout)

    def test_colors_in_each_css_and_svg_context_are_caught(self):
        for name, text in [
            ("a.css", "a{border:1px solid #ff00aa}\n"),
            ("b.css", "a{background:linear-gradient(#111111,#222222)}\n"),
            ("c.css", "a{background:linear-gradient(\n  #111111 0%,\n  #222222 100%)}\n"),
            ("d.svg", '<svg><rect fill="#ff00aa"/></svg>\n'),
            ("f.css", "a{\n  color:\n    #ff00aa;\n}\n"),
            ("h.css", "a{color:#ff00aa}\n"),
            ("i.css", "@supports (color: #ff00aa) {\n  a{x:y}\n}\n"),
            ("j.css", "@container style(--a: #ff00aa) { a{x:y} }\n"),
            ("k.svg", '<svg><rect style="stroke:#000000;\n fill:#ff00aa"/></svg>\n'),
            ("l2.svg", "<svg><style>a{fill:&#35;ff00aa}</style></svg>\n"),
            ("l3.svg", "<svg><style><![CDATA[a{fill:#ff00aa}]]></style></svg>\n"),
            ("l.svg", "<svg><style>a{fill:#ff00aa}</style></svg>\n"),
            ("m.css", "a{background:url(//cdn.example.com/a.svg); color:#ff00aa}\n"),
        ]:
            with self.subTest(name):
                self.assert_new(1, {f"src/{name}": text}, name)

    def test_selectors_text_strings_and_labels_are_not_colors(self):
        self.assert_new(0, {
            "src/a.css": "#abcdef { display:block }\n#abc, #def {margin:0}\n#add:hover{x:y}\na:hover #abcdef {x:y}\na:has(#abc123) {x:y}\n"
                         ".p {\n  &:not(#abc123) { x:y }\n}\n/* #ff00aa in a comment */\n"
                         "@scope (#abc123) { b{x:y} }\n"
                         "a::after{content:\"Issue #123 #abcdef\"}\nb::after{content:'It\\'s issue #123'}\n"
                         ".x{background:url(img.png#frag)}\n@supports selector(#abcdef) { a{x:y} }\n",
            "src/g.svg": '<svg><rect fill="url(#abcdef)" clip-path="url(#abc123)"/></svg>\n',
            "src/t.svg": '<svg><!-- #abcdef --><text>Don\'t see issue #123 and #abcdef</text><rect id="#abc123" aria-label="Issue #123" data-x="#abc123"/></svg>\n',
        })

    def test_code_scss_and_markup_are_out_of_scope(self):
        self.assert_new(0, {
            "src/c.ts": "class C { #add() {} } const c = '#ff00aa';\n",
            "src/l.lua": "local n = #add; local c = '#ff00aa'\n",
            "src/v.vue": "<template #add><i style=\"color:#ff00aa\"/></template>\n<style>a{color:#ff00aa}</style>\n",
            "src/s.scss": "a{color:#ff00aa}\n",
            "src/p.html": '<p style="color:#ff00aa">x</p>\n',
        })

    # --- new hex: comparison semantics ---
    def test_renamed_unchanged_file_is_not_new(self):
        self.write("src/old.css", "a{color:#abc123}\nb{margin:0}\nc{padding:0}\nd{top:0}\n")
        self.commit("existing hex")
        base = self.head()
        run(["git", "mv", "src/old.css", "src/new.css"], self.tmp)
        self.commit("rename")
        self.assertEqual(self.check("--base", base).returncode, 0)

    def test_editing_a_line_beside_an_existing_color_is_not_new(self):
        self.write("src/e.css", "a{padding:1px;color:#abc123}\n")
        self.commit("existing")
        self.assert_new(0, {"src/e.css": "a{padding:2px;color:#ABC123}\n/* moved */\n"})

    def test_uncommenting_a_color_is_new(self):
        self.write("src/u.css", "/*\na{color:#abc123}\n*/\n")
        self.commit("commented")
        self.assert_new(1, {"src/u.css": "a{color:#abc123}\n"})

    def test_second_copy_of_an_existing_color_is_new(self):
        self.write("src/d.css", "a{color:#abc123}\n")
        self.commit("existing")
        self.assert_new(1, {"src/d.css": "a{color:#abc123}\nb{color:#abc123}\n"})

    def test_rename_from_ignored_dir_counts_as_new(self):
        self.write("legacy/old.css", "a{color:#abc123}\n")
        lock = json.loads((self.tmp / "design.lock.json").read_text())
        lock["hexIgnore"] = ["legacy/**"]
        (self.tmp / "design.lock.json").write_text(json.dumps(lock))
        self.commit("legacy")
        base = self.head()
        run(["git", "mv", "legacy/old.css", "src/old.css"], self.tmp)
        self.commit("move")
        self.assertEqual(self.check("--base", base).returncode, 1)

    def test_symlink_replaced_by_stylesheet_is_checked_and_symlinks_are_not_followed(self):
        os.symlink("app.css", self.tmp / "src/link.css")
        self.write("src/app.css", "a{color:#abc123}\n")
        self.commit("symlink + existing")
        base = self.head()
        os.symlink("app.css", self.tmp / "src/link2.css")
        self.commit("new symlink to a stylesheet that already has a color")
        self.assertEqual(self.check("--base", base).returncode, 0)
        base = self.head()
        (self.tmp / "src/link.css").unlink()
        self.write("src/link.css", "a{color:#ff00aa}\n")
        self.commit("type change")
        self.assertEqual(self.check("--base", base).returncode, 1)

    # --- exceptions and ignores ---
    def test_pragma_only_counts_inside_comments(self):
        self.assert_new(0, {"src/ok.css": "a{color:#ff00aa} /* kitguide-allow-hex */\n", "src/ok.svg": '<svg><rect fill="#ff00aa"/><!-- kitguide-allow-hex --></svg>\n'})
        self.assert_new(1, {"src/bad.css": 'a{content:"kitguide-allow-hex";color:#ff00aa}\n'})
        self.assert_new(1, {"src/bad.svg": '<svg><rect fill="#ff00aa" data-note="kitguide-allow-hex"/></svg>\n'})

    def test_malformed_svg_fails_closed_and_pragma_is_exact(self):
        base = self.head()
        self.write("src/bad.svg", '<svg><rect fill="#ff00aa"></svg>\n')
        self.commit()
        r = self.check("--base", base)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("src/bad.svg", r.stderr)
        run(["git", "rm", "-q", "src/bad.svg"], self.tmp)
        self.commit("remove")
        base = self.head()
        self.assert_new(1, {"src/split.css": "a{color:#ff00aa} /*\n kitguide-allow-hex\n*/\n"})
        self.assert_new(1, {"src/split2.svg": '<svg><rect fill="#ff00aa"/>\n<!--\n x\n kitguide-allow-hex -->\n</svg>\n'})
        self.assert_new(1, {"src/st.svg": '<svg><style\n  type="text/css">\na{fill:#ff00aa}\n</style>\n<!-- kitguide-allow-hex -->\n</svg>\n'})
        self.assert_new(0, {"src/st2.svg": '<svg><style\n  type="text/css">\na{fill:#ff00aa} /* kitguide-allow-hex */\n</style></svg>\n'})

    def test_svg_with_invalid_utf8_fails_closed(self):
        base = self.head()
        (self.tmp / "src").mkdir(exist_ok=True)
        (self.tmp / "src/enc.svg").write_bytes(b'<svg><rect fill="#ff00aa" data-x="\xff"/></svg>\n')
        self.commit()
        self.assertEqual(self.check("--base", base).returncode, 2)

    def test_svg_entity_newlines_do_not_shift_exception_lines(self):
        self.assert_new(1, {"src/e.svg": "<svg><style>a{fill:&#10;#ff00aa}</style>\n<!-- kitguide-allow-hex --></svg>\n"})

    def test_hex_ignore_and_test_dirs_are_skipped(self):
        lock = json.loads((self.tmp / "design.lock.json").read_text())
        lock["hexIgnore"] = ["legacy/**"]
        (self.tmp / "design.lock.json").write_text(json.dumps(lock))
        self.assert_new(0, {"legacy/old.css": "a{color:#ff00aa}\n", "src/__tests__/t.css": "a{color:#ff00aa}\n", "src/app.test.css": "a{color:#ff00aa}\n"})

    def test_hex_ignore_change_warns(self):
        base = self.head()
        lock = json.loads((self.tmp / "design.lock.json").read_text())
        lock["hexIgnore"] = ["**"]
        (self.tmp / "design.lock.json").write_text(json.dumps(lock))
        self.commit("ignore all")
        self.assertIn("hexIgnore in the lock changed", self.check("--base", base).stdout)

    # --- base handling ---
    def test_all_zero_base_skips_only_on_push_runs(self):
        for bad in ["0", "0" * 40]:
            self.assertEqual(self.check("--base", bad).returncode, 2, bad)
        self.assertEqual(self.check("--base", "0", "--allow-missing-base").returncode, 2)
        r = self.check("--base", "0" * 40, "--allow-missing-base")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WARNING", r.stdout)

    def test_bad_base_fails_unless_push_sha_is_allowed_missing(self):
        self.assertEqual(self.check("--base", "no-such-branch").returncode, 2)
        self.assertEqual(self.check("--base", "origin/mian", "--allow-missing-base").returncode, 2)
        self.assertEqual(self.check("--base", "1" * 40).returncode, 2)
        r = self.check("--base", "1" * 40, "--allow-missing-base")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("force-push", r.stdout)


if __name__ == "__main__":
    unittest.main()
