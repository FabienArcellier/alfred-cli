from click.testing import CliRunner

import alfred
from alfred import alfred_command


def test_format_cli_arguments_should_convert_command_to_shell_command():
    """
    the alfred.to_shell function converts an alfred command to a shell command
    """
    # Assign
    @alfred.command("hello")
    def cmd():
        pass

    # Acts
    cmdline = alfred_command.format_cli_arguments(cmd)

    # Assert
    assert cmdline == ["hello"]


def test_format_cli_arguments_should_convert_command_to_shell_command_with_options():
    """
    the alfred.to_shell function converts an alfred command to a shell command
    """
    # Assign
    @alfred.command("hello")
    @alfred.option("--name")
    def cmd():
        pass

    # Acts
    cmdline = alfred_command.format_cli_arguments(cmd, {"name": "fabien"})

    # Assert
    assert cmdline == ["hello", "--name", "fabien"]


def test_format_cli_arguments_convert_command_to_shell_command_with_options_and_ignore_unknown_arguments():
    """
    the alfred.to_shell function converts an alfred command to a shell command
    """
    # Assign
    @alfred.command("hello")
    @alfred.option("--name")
    def cmd():
        pass

    # Acts
    cmdline = alfred_command.format_cli_arguments(cmd, {"name": "fabien", "yolo": "nothing"})

    # Assert
    assert cmdline == ["hello", "--name", "fabien"]


def test_option_forwards_documented_click_attributes(tmp_path):
    @alfred.command("example")
    @alfred.option("--jobs", "-j", type=int, default=2, show_default=True, envvar="ALFRED_TEST_JOBS", help="Job count")
    @alfred.option("--tag", multiple=True, required=True)
    @alfred.option("--verbose", "-v", is_flag=True, default=False)
    def cmd(jobs, tag, verbose):
        print(jobs, tag, verbose)

    cmd.project_dir = str(tmp_path)
    runner = CliRunner()
    result = runner.invoke(cmd.command, ["--tag", "a"], env={"ALFRED_TEST_JOBS": None})
    assert result.exit_code == 0
    assert result.output == "2 ('a',) False\n"

    result = runner.invoke(cmd.command, ["-j", "5", "--tag", "a", "--tag", "b", "-v"], env={"ALFRED_TEST_JOBS": "3"})
    assert result.exit_code == 0
    assert result.output == "5 ('a', 'b') True\n"

    result = runner.invoke(cmd.command, ["--tag", "a"], env={"ALFRED_TEST_JOBS": "3"})
    assert result.exit_code == 0
    assert result.output == "3 ('a',) False\n"

    result = runner.invoke(cmd.command, ["--tag", "a", "--jobs", "invalid"])
    assert result.exit_code == 2
    assert "Invalid value" in result.output

    result = runner.invoke(cmd.command, [])
    assert result.exit_code == 2
    assert "Missing option '--tag'" in result.output

    result = runner.invoke(cmd.command, ["--help"])
    assert result.exit_code == 0
    assert "Job count" in result.output
    assert "default: 2" in result.output
