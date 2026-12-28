from typing import Any, Optional

import click


from alfred.domain.command import AlfredCommand, alfred_wrapper


def command(name: str, help: str = '', **attrs: Any):  # pylint: disable=redefined-builtin
    """
    Declare a command.

    The command must be created in a module that Alfred references (see Project > Section [alfred.project] > command).
    When executing, Alfred will reference this command by name and execute it if called.

    >>> @alfred.command("hello_world")
    >>> def hello_world():
    >>>     print("hello world")

    ``help`` attribute allow you to configure the inline documentation.

    >>> @alfred.command("hello_world", help="This is a hello world command")
    >>> def hello_world():
    >>>     print("hello world")

    :param name: command name
    :param help: inline documentation
    :param attrs: allow to use any click supported attributes (see https://click.palletsprojects.com/en/latest/api/), support is not garanteed in long term
    """

    def alfred_decorated(func):
        alfred_command = AlfredCommand()
        func = alfred_wrapper(alfred_command, func)

        click_decorator = click.command(name, help=help, **attrs)
        click_command = click_decorator(func)
        alfred_command.register_click(click_command)

        return alfred_command

    return alfred_decorated


def option(option: str, option_alias: Optional[str] = None, help: str = '', default: Optional[str] = None, **attrs):  # pylint: disable=redefined-builtin,redefined-outer-name
    """
    Declare optional parameter on a command

    This command can be called either with ``alfred hello_world``, or with ``alfred hello_world --name=alfred``,
    or with ``alfred hello_world -n alfred``.

    >>> import alfred
    >>>
    >>> @alfred.command("hello_world")
    >>> @alfred.option("--name", "-n", help="Name of the person to greet", default="world")
    >>> def hello_world(name: str):
    >>>     print(f"hello {name}")

    Alfred forwards additional keyword arguments to Click's ``option`` decorator.
    Useful `Click Option parameters <https://click.palletsprojects.com/en/8.1.x/api/#click.Option>`_ include:

    * ``type``: convert and validate a value (for example, ``int`` or ``click.Choice``).
    * ``required=True``: require the caller to supply a value if no other source provides one.
    * ``multiple=True``: accept the same option more than once and receive a tuple of values.
    * ``nargs``: collect a fixed number of values for one occurrence of an option.
    * ``is_flag=True``: make a switch that takes no argument; use ``default=False`` for a boolean switch.
    * ``count=True``: count occurrences of an option, such as ``-vv``.
    * ``envvar``: read a value from an environment variable when the option is omitted.
    * ``show_default=True``: include the default value in the command's help.
    * ``prompt=True`` or a prompt string: ask for a missing value interactively.
    * ``callback``: validate or transform a value before it reaches the command.

    See also `Click's options guide <https://click.palletsprojects.com/en/8.1.x/options/>`_.
    Support for forwarded attributes depends on the installed Click version.

    :param option: option declaration (for example, ``--name``); Click derives the function parameter name from it.
    :param option_alias: optional second declaration, usually a short alias (for example, ``-n``).
    :param help: description displayed by the command's ``--help``.
    :param default: default value if no other source supplies a value (None by default).
    :param attrs: additional keyword arguments passed unchanged to Click's option decorator.

    """
    def option_decorated(func):
        if option_alias is None:
            decorator = click.option(option, help=help, default=default, **attrs)
        else:
            decorator = click.option(option, option_alias, help=help, default=default, **attrs)
        decorated = decorator(func)
        return decorated

    return option_decorated
