"""Offline checks for prompt transport, model identity and tool permissions."""

import importlib.util
import json
import os
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


def load_skill(folder, script):
    file = Path(__file__).resolve().parents[1] / "skills" / folder / "scripts" / script
    spec = importlib.util.spec_from_file_location(file.stem, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


agy = load_skill("antigravity", "agy.py")
dsh = load_skill("deepseek-harness", "ask.py")


class BridgeTests(unittest.TestCase):
    def test_overrides_must_be_absolute(self):
        with patch.dict(os.environ, {"CODEX_DSH_CLI": "dsh.cmd", "CODEX_AGY_CLI": "agy.exe"}):
            for module in (dsh, agy):
                with self.assertRaises(RuntimeError):
                    module.find_cli()

    def test_text_uses_stdin_and_suppresses_diagnostics(self):
        task = "苹果 & 梨 50%\n$HOME"
        with patch.object(dsh, "find_cli", return_value=Path("dsh.cmd")), \
                patch.object(subprocess, "CREATE_NO_WINDOW", 0, create=True), \
                patch.object(subprocess, "Popen") as start:
            process = start.return_value.__enter__.return_value
            process.returncode = 0
            process.communicate.return_value = "苹果".encode(), b"diagnostic only"
            self.assertEqual(dsh.ask(task, 20), "苹果")
            argv = start.call_args.args[0]
            self.assertNotIn(task, " ".join(argv))
            self.assertIn("read-only", argv)
            self.assertTrue(process.communicate.call_args.args[0].decode().endswith(task))

    def test_permission_modes(self):
        args = SimpleNamespace(workspace=None, edit=False, check=[])
        self.assertIn("read_file(*)", agy.session(args)[0]["permissions"]["deny"])
        args.workspace = Path.cwd()
        policy = agy.session(args)[0]["permissions"]
        self.assertIn("write_file(*)", policy["deny"])
        self.assertIn("command(*)", policy["deny"])
        args.edit = True
        args.check = ["unittest"]
        settings, _ = agy.session(args)
        self.assertEqual(settings["permissions"]["allow"], ["command(python -B -m unittest discover -s tests)"])
        self.assertIn("read_url(*)", settings["permissions"]["deny"])
        self.assertFalse(settings["allowNonWorkspaceAccess"])

    def test_complete_ids_do_not_require_a_fixed_model_list(self):
        with patch.object(agy, "metadata") as query:
            for model in ("example-family-new-tier", "example-model-without-tier"):
                self.assertEqual(agy.resolve_model(model, None, 10), model)
            query.assert_not_called()

    def test_cli_validates_effort_before_dispatch(self):
        report = {"status": "SUCCESS", "command": {
            "name": "model", "data": {"effort": "newtier", "id": "sample-newtier"}
        }}
        stub = SimpleNamespace(returncode=0, stdout=json.dumps(report).encode())
        with patch.object(agy, "metadata", return_value=stub):
            self.assertEqual(agy.resolve_model("sample", "newtier", 10), "sample-newtier")
            with self.assertRaises(RuntimeError):
                agy.resolve_model("sample", "other", 10)

    def test_only_one_matching_result_is_accepted(self):
        start = {"event": "init", "init": {"model": "sample"}}
        finish = {"event": "result", "result": {"status": "SUCCESS", "response": "ok"}}
        stream = "\n".join(map(json.dumps, [start, finish])).encode()
        self.assertEqual(agy.decode_reply(stream, b"", 0, "sample"), "ok")
        with self.assertRaises(RuntimeError):
            agy.decode_reply(stream, b"", 0, "other")
        with self.assertRaises(RuntimeError):
            agy.decode_reply(stream + b"\n" + json.dumps(finish).encode(), b"", 0, "sample")


if __name__ == "__main__":
    unittest.main()
