import click
import json
import os
from typing import Optional
from .environment import Environment
from .versioning import FileSystemVersionStore, DatabaseVersionStore, diff_templates
from .loaders import FileSystemLoader


@click.group()
@click.option('--store-type', default='file', type=click.Choice(['file', 'database']), help='Version store type')
@click.option('--store-path', default=None, help='Version store path (for file or database)')
@click.pass_context
def cli(ctx, store_type: str, store_path: Optional[str]):
    """Jinja Template Version Management CLI"""
    ctx.ensure_object(dict)
    
    # Initialize version store
    if store_type == 'file':
        store = FileSystemVersionStore(store_path or os.path.join(os.getcwd(), '.jinja_versions'))
    else:  # database
        store = DatabaseVersionStore(store_path or 'jinja_template_versions.db')
    
    ctx.obj['STORE'] = store
    
    # Initialize environment for loading templates
    env = Environment(loader=FileSystemLoader('.'))
    ctx.obj['ENV'] = env


@cli.command()
@click.argument('template_name')
@click.option('--author', help='Author of the version')
@click.option('--message', help='Version description')
@click.option('--previous-version', help='Previous version number')
@click.option('--template-path', help='Path to the template file (default: template_name)')
@click.pass_context
def create(ctx, template_name: str, author: Optional[str], message: Optional[str], 
           previous_version: Optional[str], template_path: Optional[str]):
    """Create a new version of a template"""
    store = ctx.obj['STORE']
    env = ctx.obj['ENV']
    
    # Get template source
    path = template_path or template_name
    try:
        template = env.get_template(path)
    except FileNotFoundError:
        with open(path, 'r') as f:
            source = f.read()
    else:
        # To get the source, we need to access it differently depending on loader
        if hasattr(template, 'source'):
            source = template.source
        else:
            # Fall back to reading from file
            with open(path, 'r') as f:
                source = f.read()
    
    version = store.create_version(
        template_name=template_name,
        source=source,
        author=author,
        message=message,
        previous_version=previous_version
    )
    
    click.echo(f"Created version {version} for template '{template_name}'")


@cli.command()
@click.argument('template_name')
@click.option('--version', help='Specific version to get')
@click.option('--latest', is_flag=True, help='Get the latest version')
@click.pass_context
def get(ctx, template_name: str, version: Optional[str], latest: bool):
    """Get a specific version of a template"""
    store = ctx.obj['STORE']
    
    if latest:
        version_info = store.get_latest_version(template_name)
    elif version:
        version_info = store.get_version(template_name, version)
    else:
        click.echo('Either --version or --latest must be specified')
        return
    
    if not version_info:
        click.echo(f"Version not found for template '{template_name}'")
        return
    
    click.echo(f"Template: {version_info.template_name}")
    click.echo(f"Version: {version_info.version}")
    click.echo(f"Created: {version_info.created_at}")
    if version_info.author:
        click.echo(f"Author: {version_info.author}")
    if version_info.message:
        click.echo(f"Message: {version_info.message}")
    if version_info.previous_version:
        click.echo(f"Previous: {version_info.previous_version}")
    click.echo("\nSource:")
    click.echo(version_info.source)


@cli.command()
@click.argument('template_name')
@click.option('--limit', default=10, help='Number of versions to show')
@click.option('--offset', default=0, help='Offset for pagination')
@click.pass_context
def history(ctx, template_name: str, limit: int, offset: int):
    """Show version history for a template"""
    store = ctx.obj['STORE']
    
    versions = store.get_versions(template_name, limit=limit, offset=offset)
    
    if not versions:
        click.echo(f"No versions found for template '{template_name}'")
        return
    
    click.echo(f"Version history for template '{template_name}':")
    click.echo("-" * 80)
    click.echo(f"{'Version':<10} {'Created':<25} {'Author':<20} {'Message'}")
    click.echo("-" * 80)
    
    for v in versions:
        author = v.author or ""
        message = v.message or ""
        click.echo(f"{v.version:<10} {v.created_at.isoformat():<25} {author:<20} {message}")


@cli.command()
@click.argument('template_name')
@click.argument('version')
@click.pass_context
def delete(ctx, template_name: str, version: str):
    """Delete a specific version of a template"""
    store = ctx.obj['STORE']
    
    success = store.delete_version(template_name, version)
    
    if success:
        click.echo(f"Deleted version {version} for template '{template_name}'")
    else:
        click.echo(f"Version {version} not found for template '{template_name}'")


@cli.command()
@click.argument('template_name')
@click.argument('version')
@click.option('--output-file', help='File to save the rolled back template')
@click.pass_context
def rollback(ctx, template_name: str, version: str, output_file: Optional[str]):
    """Roll back a template to a specific version"""
    store = ctx.obj['STORE']
    
    version_info = store.get_version(template_name, version)
    
    if not version_info:
        click.echo(f"Version {version} not found for template '{template_name}'")
        return
    
    # Save to file
    output_path = output_file or template_name
    with open(output_path, 'w') as f:
        f.write(version_info.source)
    
    click.echo(f"Rolled back template '{template_name}' to version {version}")
    click.echo(f"Saved to: {output_path}")


@cli.command()
@click.argument('template_name')
@click.argument('version1')
@click.argument('version2')
@click.option('--format', default='text', type=click.Choice(['text', 'html', 'json']), help='Output format')
@click.option('--output-file', help='File to save the diff')
@click.pass_context
def diff(ctx, template_name: str, version1: str, version2: str, format: str, output_file: Optional[str]):
    """Compare two versions of a template"""
    store = ctx.obj['STORE']
    
    v1 = store.get_version(template_name, version1)
    v2 = store.get_version(template_name, version2)
    
    if not v1:
        click.echo(f"Version {version1} not found for template '{template_name}'")
        return
    
    if not v2:
        click.echo(f"Version {version2} not found for template '{template_name}'")
        return
    
    # Generate diff
    diff_result = diff_templates(v1.source, v2.source, format=format)
    
    if output_file:
        with open(output_file, 'w') as f:
            f.write(diff_result)
        click.echo(f"Diff saved to: {output_file}")
    else:
        click.echo(diff_result)


if __name__ == '__main__':
    cli()