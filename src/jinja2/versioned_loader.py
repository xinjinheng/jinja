import typing as t
from .loaders import BaseLoader, TemplateNotFound
from .environment import Environment
from .versioning import BaseVersionStore


class VersionedLoader(BaseLoader):
    """A template loader that supports loading specific versions of templates.

    This loader wraps an existing loader and adds version filtering capability.
    It uses the version store to retrieve template sources for specific versions.
    """

    def __init__(self, environment: Environment, version_store: BaseVersionStore):
        """Initialize the versioned loader.

        Args:
            environment: The Jinja environment to use.
            version_store: The version store adapter to use.
        """
        self.environment = environment
        self.version_store = version_store
        self._original_loader = environment.loader

    def get_source(self, environment: Environment, template_name: str, version: str | None = None) -> tuple[str, str, t.Callable[[], bool]]:
        """Get the source of a template.

        Args:
            environment: The Jinja environment.
            template_name: The name of the template.
            version: The version of the template to load (optional).

        Returns:
            A tuple containing the template source, filename, and a reload function.
        """
        if version is not None:
            # Load from version store
            version_info = self.version_store.get_version(template_name, version)
            if version_info:
                return version_info.source, f"{template_name}@{version}", lambda: False
            raise TemplateNotFound(template_name, name=version)

        # Load from original loader
        return self._original_loader.get_source(environment, template_name)

    def list_templates(self) -> list[str]:
        """List all templates available in the original loader."""
        return self._original_loader.list_templates()


# Extend the Environment class to support versioned loading
def get_template(self, template_name: str, version: str | None = None, **kwargs: t.Any) -> "Template":
    """Load a template by name with optional version.

    Args:
        template_name: The name of the template.
        version: The version of the template to load (optional).
        **kwargs: Additional keyword arguments.

    Returns:
        The loaded template.
    """
    if version is not None and hasattr(self, "version_store"):
        # Use versioned loader to get template source
        version_info = self.version_store.get_version(template_name, version)
        if not version_info:
            raise TemplateNotFound(template_name, name=version)
        return self.from_string(version_info.source, template_name=template_name)
    return self._original_get_template(template_name, **kwargs)


# Monkey-patch the Environment class to add version support
_original_get_template = Environment.get_template
Environment.get_template = get_template