import logmuse
import typer

from pephubclient import __app_name__, __version__
from pephubclient.helpers import call_client_func
from pephubclient.pephubclient import PEPHubClient
from pephubclient.schemas.schema_cli import schemas_app

_client = PEPHubClient()

app = typer.Typer()


@app.command()
def login(
    token: str = typer.Option(
        None, help="JWT token from PEPhub. If provided, skips the browser login."
    ),
    url: str = typer.Option(
        None, help="Base URL for PEPhub, if not using the default host."
    ),
) -> None:
    """
    Login to PEPhub.
    """
    call_client_func(_client.login, token=token, url=url)


@app.command()
def logout() -> None:
    """
    Logout.
    """
    _client.logout()


@app.command()
def pull(
    project_registry_path: str,
    force: bool = typer.Option(False, help="Overwrite project if it exists."),
    zip: bool = typer.Option(False, help="Save project as zip file."),
    output: str = typer.Option(None, help="Output directory."),
) -> None:
    """
    Download and save project locally.
    """
    call_client_func(
        _client.pull,
        project_registry_path=project_registry_path,
        force=force,
        output=output,
        zip=zip,
    )


@app.command()
def push(
    cfg: str = typer.Argument(
        ...,
        help="Project config file (YAML) or sample table (CSV/TSV)"
        "with one row per sample to constitute project",
    ),
    namespace: str = typer.Option(..., help="Project namespace"),
    name: str = typer.Option(..., help="Project name"),
    tag: str = typer.Option(None, help="Project tag"),
    force: bool = typer.Option(
        False, help="Force push to the database. Use it to update, or upload project."
    ),
    is_private: bool = typer.Option(False, help="Upload project as private."),
) -> None:
    """
    Upload/update project in PEPhub.
    """

    call_client_func(
        _client.push,
        cfg=cfg,
        namespace=namespace,
        name=name,
        tag=tag,
        is_private=is_private,
        force=force,
    )


def version_callback(value: bool) -> None:
    if value:
        typer.echo(f"{__app_name__} version: {__version__}")
        raise typer.Exit()


@app.callback()
def common(
    ctx: typer.Context,
    version: bool = typer.Option(
        None, "--version", "-v", callback=version_callback, help="App version"
    ),
    verbosity: int | None = typer.Option(
        None,
        "--verbosity",
        min=1,
        max=5,
        help="Set logging level: 1 (CRITICAL) to 5 (DEBUG)",
    ),
    logdev: bool = typer.Option(False, "--logdev", help="Use developer logging format"),
    silent: bool = typer.Option(False, "--silent", help="Silence logging"),
) -> None:
    # This callback runs before any command, so it is where logging gets
    # configured. Don't move this into `__init__.py`.
    logmuse.init_logger(
        __app_name__, verbosity=verbosity, devmode=logdev, silent=silent
    )


app.add_typer(schemas_app, name="schema")
