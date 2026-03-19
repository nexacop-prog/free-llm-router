import click, sys
from .router import LLMRouter


@click.command()
@click.argument("prompt", required=False)
@click.option("--system", "-s", default=None, help="System prompt")
@click.option("--model", "-m", default=None, help="Force specific provider")
@click.option("--health", is_flag=True, help="Check provider status")
def cli(prompt: str, system: str, model: str, health: bool):
    router = LLMRouter()
    if health:
        for name, info in router.health_check().items():
            status = "OK" if info["configured"] else "MISSING_KEY"
            click.echo(f"{name}: {status} (limit: {info['rpm_limit']}/min)")
        return
    if not prompt:
        click.echo("Error: prompt required (or use --health)", err=True)
        sys.exit(1)
    try:
        result = router.chat(prompt, system)
        click.echo(f"[{result['provider']}/{result['model']}]")
        click.echo(result["content"])
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
