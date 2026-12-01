"""Unit tests for the local server-launch configuration validator."""

from pathlib import Path
import json
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class LaunchConfigValidatorTests(unittest.TestCase):
    """Covers normal, boundary, invalid-input, and failure paths."""

    def test_disclaimer_states_no_process_launch(self) -> None:
        """Disclaimer explicitly states no process launch or cloud connection."""
        disclaimer_lower = example.MODEL_DISCLAIMER.lower()
        self.assertIn("not launch", disclaimer_lower)
        self.assertIn("connect to cloud services", disclaimer_lower)

    def test_valid_config_accepted(self) -> None:
        """Valid configuration produces redacted summary."""
        result = example.validate_config(example.DEFAULT_FIXTURES[0])  # valid_config
        self.assertEqual(result.status, example.ValidationStatus.VALID)
        self.assertIsNotNone(result.redacted_summary)
        self.assertIn("REDACTED", result.redacted_summary)
        self.assertIn("process NOT launched", result.redacted_summary)

    def test_valid_config_redacts_secrets(self) -> None:
        """Valid config redacts connection string secrets."""
        result = example.validate_config(example.DEFAULT_FIXTURES[0])
        summary = json.loads(result.redacted_summary)
        # Check that secrets are redacted
        self.assertIn("***REDACTED***", summary["env"]["IOT_HUB_CONNECTION_STRING"])
        self.assertIn("***REDACTED***", summary["env"]["REGISTRY_MANAGER_CONNECTION_STRING"])
        # Check that non-secret is preserved
        self.assertEqual(summary["env"]["AzureWebJobsStorage"], "UseDevelopmentStorage=true")

    def test_missing_command_fails(self) -> None:
        """Missing command fails validation."""
        result = example.validate_config(example.DEFAULT_FIXTURES[1])  # missing_command
        self.assertEqual(result.status, example.ValidationStatus.MISSING_COMMAND)
        self.assertIsNone(result.redacted_summary)
        self.assertIn("command", result.error_detail.lower())

    def test_empty_command_fails(self) -> None:
        """Empty command string fails validation."""
        result = example.validate_config(example.DEFAULT_FIXTURES[5])  # empty_command
        self.assertEqual(result.status, example.ValidationStatus.MISSING_COMMAND)

    def test_args_as_single_string_fails(self) -> None:
        """Single string where argument array is required fails."""
        result = example.validate_config(example.DEFAULT_FIXTURES[2])  # args_as_string
        self.assertEqual(result.status, example.ValidationStatus.INVALID_ARGS_TYPE)
        self.assertIsNone(result.redacted_summary)
        self.assertIn("list", result.error_detail.lower())

    def test_args_must_be_list_of_strings(self) -> None:
        """Args must be a list of strings."""
        config = example.LaunchConfig(
            label="bad_args",
            command="func",
            args=["start", 123],  # non-string in list
            env={
                "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
                "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=...",
                "AzureWebJobsStorage": "UseDevelopmentStorage=true",
            },
        )
        result = example.validate_config(config)
        self.assertEqual(result.status, example.ValidationStatus.INVALID_ARGS_TYPE)

    def test_missing_required_env_key_fails(self) -> None:
        """Missing required env key fails validation."""
        result = example.validate_config(example.DEFAULT_FIXTURES[3])  # missing_env_key
        self.assertEqual(result.status, example.ValidationStatus.MISSING_ENV_KEYS)
        self.assertIsNone(result.redacted_summary)
        self.assertIn("REGISTRY_MANAGER", result.error_detail)

    def test_env_as_wrong_type_fails(self) -> None:
        """Env as wrong type (string) fails validation."""
        result = example.validate_config(example.DEFAULT_FIXTURES[4])  # env_as_string
        self.assertEqual(result.status, example.ValidationStatus.INVALID_ENV_TYPE)

    def test_empty_args_list_accepted(self) -> None:
        """Empty args list is accepted (valid but unusual)."""
        result = example.validate_config(example.DEFAULT_FIXTURES[6])  # empty_args
        self.assertEqual(result.status, example.ValidationStatus.VALID)
        summary = json.loads(result.redacted_summary)
        self.assertEqual(summary["args"], [])

    def test_extra_env_keys_allowed(self) -> None:
        """Extra env keys beyond required ones are allowed."""
        result = example.validate_config(example.DEFAULT_FIXTURES[7])  # extra_env_keys
        self.assertEqual(result.status, example.ValidationStatus.VALID)
        summary = json.loads(result.redacted_summary)
        self.assertIn("EXTRA_SETTING", summary["env"])

    def test_core_requirements_verified(self) -> None:
        """Core: missing command fails; string args fails; valid produces redacted summary."""
        # Missing command fails
        missing_cmd = example.validate_config(example.DEFAULT_FIXTURES[1])
        self.assertEqual(missing_cmd.status, example.ValidationStatus.MISSING_COMMAND)

        # String args fails
        bad_args = example.validate_config(example.DEFAULT_FIXTURES[2])
        self.assertEqual(bad_args.status, example.ValidationStatus.INVALID_ARGS_TYPE)

        # Valid produces redacted summary
        valid = example.validate_config(example.DEFAULT_FIXTURES[0])
        self.assertEqual(valid.status, example.ValidationStatus.VALID)
        self.assertIsNotNone(valid.redacted_summary)
        self.assertIn("REDACTED", valid.redacted_summary)
        self.assertIn("process NOT launched", valid.redacted_summary)

    def test_deliberate_wrong_result_fails(self) -> None:
        """A deliberately wrong expectation makes verification fail."""
        result = example.validate_config(example.DEFAULT_FIXTURES[1])  # missing_command
        # Wrong expectation: should be MISSING_COMMAND, not VALID
        self.assertNotEqual(result.status, example.ValidationStatus.VALID)


# Connection to lesson concepts
class LessonConceptMappingTests(unittest.TestCase):
    """Tests that explicitly connect public inputs/outputs to lesson concepts."""

    def test_command_maps_to_func_cli(self) -> None:
        """The 'command' field maps to the Azure Functions CLI (func)."""
        result = example.validate_config(example.DEFAULT_FIXTURES[0])
        summary = json.loads(result.redacted_summary)
        self.assertEqual(summary["command"], "func")
        # Lesson: 'func start' runs the Functions runtime locally

    def test_args_maps_to_func_arguments(self) -> None:
        """The 'args' array maps to func command arguments like 'start', '--verbose'."""
        result = example.validate_config(example.DEFAULT_FIXTURES[0])
        summary = json.loads(result.redacted_summary)
        self.assertIn("start", summary["args"])
        self.assertIn("--verbose", summary["args"])
        # Lesson: 'func start' launches the local Functions host

    def test_env_keys_map_to_local_settings_json(self) -> None:
        """Required env keys map to local.settings.json values from the lesson."""
        required = example.REQUIRED_ENV_KEYS
        self.assertIn("IOT_HUB_CONNECTION_STRING", required)
        self.assertIn("REGISTRY_MANAGER_CONNECTION_STRING", required)
        self.assertIn("AzureWebJobsStorage", required)
        # Lesson: These are the connection strings stored in local.settings.json

    def test_redaction_mirrors_secret_handling(self) -> None:
        """Redaction mirrors the lesson's secret handling (not in source control)."""
        result = example.validate_config(example.DEFAULT_FIXTURES[0])
        summary = json.loads(result.redacted_summary)
        # Connection strings are redacted like they wouldn't be in source control
        iot_hub = summary["env"]["IOT_HUB_CONNECTION_STRING"]
        registry = summary["env"]["REGISTRY_MANAGER_CONNECTION_STRING"]
        self.assertIn("***REDACTED***", iot_hub)
        self.assertIn("***REDACTED***", registry)
        # Lesson: local.settings.json is for local dev only, not checked in

    def test_no_process_launch_mirrors_local_dev(self) -> None:
        """No process launch mirrors 'func start' being run manually by developer."""
        result = example.validate_config(example.DEFAULT_FIXTURES[0])
        summary = json.loads(result.redacted_summary)
        self.assertIn("process NOT launched", summary["note"])
        # Lesson: Developer runs 'func start' manually; validator only checks config


class CLITests(unittest.TestCase):
    """CLI execution tests."""

    def test_cli_runs_cleanly_in_fresh_process(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("Simulation notice", proc.stdout)
        self.assertIn("VALIDATION RESULTS", proc.stdout)
        self.assertIn("valid_config", proc.stdout)
        self.assertIn("missing_command", proc.stdout)
        self.assertIn("args_as_string", proc.stdout)
        self.assertIn("REDACTED", proc.stdout)
        self.assertIn("process NOT launched", proc.stdout)

    def test_cli_json_output(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        import json
        data = json.loads(proc.stdout)
        self.assertIn("disclaimer", data)
        self.assertIn("required_env_keys", data)
        self.assertIn("results", data)
        self.assertEqual(len(data["results"]), len(example.DEFAULT_FIXTURES))


if __name__ == "__main__":
    unittest.main()