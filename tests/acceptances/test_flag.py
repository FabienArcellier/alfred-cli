import subprocess
import sys

import pytest


@pytest.fixture
def flag_project(tmp_path):
    (tmp_path / '.alfred.toml').write_text('[alfred]\n', encoding='utf-8')
    commands = tmp_path / 'alfred'
    commands.mkdir()
    (commands / 'ci.py').write_text(
        'import alfred\n'
        '\n'
        '@alfred.command("ci")\n'
        '@alfred.flag("--frontend", "-f", help="Run frontend tasks")\n'
        '@alfred.flag("--ignore-windows-tasks", default=True)\n'
        '@alfred.option("--name", default="world")\n'
        'def ci(frontend: bool, ignore_windows_tasks: bool, name: str):\n'
        '    print(repr((frontend, ignore_windows_tasks, name)))\n',
        encoding='utf-8',
    )
    return tmp_path


@pytest.mark.parametrize('args,expected', [
    ([], (False, True, 'world')),
    (['--frontend'], (True, True, 'world')),
    (['-f'], (True, True, 'world')),
    (['--ignore-windows-tasks'], (False, False, 'world')),
    (['-f', '--ignore-windows-tasks', '--name', 'alfred'], (True, False, 'alfred')),
])
def test_flag_should_pass_boolean_value_to_command(flag_project, args, expected):
    result = subprocess.run([sys.executable, '-m', 'alfred.cli', 'ci', *args], cwd=flag_project,
                            capture_output=True, text=True, check=False)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == repr(expected)


def test_flag_should_show_description_and_alias_in_help(flag_project):
    result = subprocess.run([sys.executable, '-m', 'alfred.cli', 'ci', '--help'], cwd=flag_project,
                            capture_output=True, text=True, check=False)

    assert result.returncode == 0, result.stderr
    assert '--frontend' in result.stdout
    assert '-f' in result.stdout
    assert 'Run frontend tasks' in result.stdout


def test_flag_should_not_accept_an_argument(flag_project):
    result = subprocess.run([sys.executable, '-m', 'alfred.cli', 'ci', '--frontend', 'false'], cwd=flag_project,
                            capture_output=True, text=True, check=False)

    assert result.returncode == 2
    assert 'unexpected extra argument (false)' in result.stderr
