"""Template version management system for Jinja2."""

import os
import json
import typing as t
import hashlib
from datetime import datetime
from abc import ABC, abstractmethod
from pathlib import Path
from .database_version_store import DatabaseVersionStore

from .exceptions import TemplateNotFound
from .utils import internalcode

if t.TYPE_CHECKING:
    from .environment import Environment


class TemplateVersion:
    """Represents a specific version of a template."""
    def __init__(
        self,
        template_name: str,
        version: str,
        source: str,
        created_at: datetime,
        author: str | None = None,
        message: str | None = None,
        previous_version: str | None = None,
        meta: dict | None = None,
    ):
        self.template_name = template_name
        self.version = version
        self.source = source
        self.created_at = created_at
        self.author = author
        self.message = message
        self.previous_version = previous_version
        self.meta = meta or {}


class VersionMetadata(t.TypedDict):
    """Metadata for a template version."""
    version: str
    created_at: datetime
    author: str | None
    message: str | None
    template_name: str
    template_source: str
    template_hash: str
    previous_version: str | None


class BaseVersionStore(ABC):
    """Base interface for version storage adapters."""

    @abstractmethod
    def create_version(
        self,
        template_name: str,
        source: str,
        author: str | None = None,
        message: str | None = None,
        previous_version: str | None = None,
    ) -> str:
        """Create a new version of a template.

        Args:
            template_name: Name of the template.
            source: Source code of the template.
            author: Author of the version (optional).
            message: Version description (optional).
            previous_version: Previous version number (optional).

        Returns:
            The new version number.
        """
        ...

    @abstractmethod
    def get_version(self, template_name: str, version: str) -> VersionMetadata:
        """Get metadata for a specific version of a template.

        Args:
            template_name: Name of the template.
            version: Version number.

        Returns:
            Version metadata.

        Raises:
            TemplateNotFound: If the version does not exist.
        """
        ...

    @abstractmethod
    def get_version_history(self, template_name: str) -> list[VersionMetadata]:
        """Get the version history for a template.

        Args:
            template_name: Name of the template.

        Returns:
            List of version metadata, ordered from oldest to newest.

        Raises:
            TemplateNotFound: If the template has no versions.
        """
        ...

    @abstractmethod
    def get_latest_version(self, template_name: str) -> VersionMetadata:
        """Get the latest version of a template.

        Args:
            template_name: Name of the template.

        Returns:
            Latest version metadata.

        Raises:
            TemplateNotFound: If the template has no versions.
        """
        ...

    @abstractmethod
    def delete_version(self, template_name: str, version: str) -> None:
        """Delete a specific version of a template.

        Args:
            template_name: Name of the template.
            version: Version number.

        Raises:
            TemplateNotFound: If the version does not exist.
        """
        ...


class FileSystemVersionStore(BaseVersionStore):
    """File system implementation of version store."""

    def __init__(self, root_dir: str | None = None):
        self.root_dir = Path(root_dir or os.path.join(os.getcwd(), ".jinja_versions"))
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _get_template_dir(self, template_name: str) -> Path:
        """Get the directory for a template's versions."""
        template_dir = self.root_dir / template_name.replace("/", "_")
        template_dir.mkdir(parents=True, exist_ok=True)
        return template_dir

    def _get_version_file(self, template_name: str, version: str) -> Path:
        """Get the file path for a specific version."""
        template_dir = self._get_template_dir(template_name)
        return template_dir / f"version_{version}.json"

    def _get_latest_version_file(self, template_name: str) -> Path:
        """Get the file path for the latest version metadata."""
        template_dir = self._get_template_dir(template_name)
        return template_dir / "latest.json"

    def _generate_version_number(self, previous_version: str | None) -> str:
        """Generate a semantic version number based on previous version."""
        if not previous_version:
            return "1.0.0"

        major, minor, patch = map(int, previous_version.split("."))
        return f"{major}.{minor}.{patch + 1}"

    def _calculate_source_hash(self, source: str) -> str:
        """Calculate a SHA-256 hash of the template source."""
        return hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]

    def create_version(
        self,
        template_name: str,
        source: str,
        author: str | None = None,
        message: str | None = None,
        previous_version: str | None = None,
    ) -> str:
        if previous_version is not None:
            # Validate previous version exists
            self.get_version(template_name, previous_version)

        # Generate new version number
        new_version = self._generate_version_number(previous_version)

        # Create version metadata
        metadata: VersionMetadata = {
            "version": new_version,
            "created_at": datetime.utcnow(),
            "author": author,
            "message": message,
            "template_name": template_name,
            "template_source": source,
            "template_hash": self._calculate_source_hash(source),
            "previous_version": previous_version,
        }

        # Save version metadata
        version_file = self._get_version_file(template_name, new_version)
        with open(version_file, "w", encoding="utf-8") as f:
            json.dump({
                **metadata,
                "created_at": metadata["created_at"].isoformat(),
            }, f, indent=2, ensure_ascii=False)

        # Update latest version file
        latest_file = self._get_latest_version_file(template_name)
        with open(latest_file, "w", encoding="utf-8") as f:
            json.dump({
                **metadata,
                "created_at": metadata["created_at"].isoformat(),
            }, f, indent=2, ensure_ascii=False)

        return new_version

    def get_version(self, template_name: str, version: str) -> VersionMetadata:
        version_file = self._get_version_file(template_name, version)
        if not version_file.exists():
            raise TemplateNotFound(f"Version {version} not found for template {template_name}")

        with open(version_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        return VersionMetadata({
            **data,
            "created_at": datetime.fromisoformat(data["created_at"]),
        })

    def get_version_history(self, template_name: str) -> list[VersionMetadata]:
        template_dir = self._get_template_dir(template_name)
        version_files = sorted(
            template_dir.glob("version_*.json"),
            key=lambda f: f.stat().st_mtime
        )

        if not version_files:
            raise TemplateNotFound(f"No versions found for template {template_name}")

        versions = []
        for version_file in version_files:
            with open(version_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            versions.append(VersionMetadata({
                **data,
                "created_at": datetime.fromisoformat(data["created_at"]),
            }))

        return versions

    def get_latest_version(self, template_name: str) -> VersionMetadata:
        latest_file = self._get_latest_version_file(template_name)
        if not latest_file.exists():
            # Fall back to finding the latest version file
            history = self.get_version_history(template_name)
            return history[-1]

        with open(latest_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        return VersionMetadata({
            **data,
            "created_at": datetime.fromisoformat(data["created_at"]),
        })

    def delete_version(self, template_name: str, version: str) -> None:
        version_file = self._get_version_file(template_name, version)
        if not version_file.exists():
            raise TemplateNotFound(f"Version {version} not found for template {template_name}")

        # Check if this is the latest version
        try:
            latest_version = self.get_latest_version(template_name)
            if latest_version["version"] == version:
                # Update latest to previous version
                version_meta = self.get_version(template_name, version)
                if version_meta["previous_version"]:
                    new_latest = self.get_version(template_name, version_meta["previous_version"])
                    latest_file = self._get_latest_version_file(template_name)
                    with open(latest_file, "w", encoding="utf-8") as f:
                        json.dump({
                            **new_latest,
                            "created_at": new_latest["created_at"].isoformat(),
                        }, f, indent=2, ensure_ascii=False)
                else:
                    # No previous versions, delete latest file
                    latest_file = self._get_latest_version_file(template_name)
                    if latest_file.exists():
                        latest_file.unlink()
        except TemplateNotFound:
            pass

        # Delete the version file
        version_file.unlink()


def diff_templates(old_source: str, new_source: str, format: str = "text") -> str:
    """Compare two template sources and return the diff.

    Args:
        old_source: Older template source code.
        new_source: Newer template source code.
        format: Output format ("text", "html", "json").

    Returns:
        The diff in the specified format.
    """
    import difflib
    old_lines = old_source.splitlines(keepends=True)
    new_lines = new_source.splitlines(keepends=True)
    diff = difflib.unified_diff(old_lines, new_lines)
    diff_text = "".join(diff)

    if format == "json":
        import json
        return json.dumps({"diff": diff_text})
    elif format == "html":
        return "<pre>" + diff_text.replace("<", "&lt;").replace(">", "&gt;") + "</pre>"
    else:  # text
        return diff_text


# Register the version store as an extension
from .ext import Extension


class VersioningExtension(Extension):
    """Extension to add version management support to Jinja2."""
    identifier = "jinja2.ext.versioning"

    def __init__(self, environment: "Environment"):
        super().__init__(environment)
        # Initialize version store if not already present
        if not hasattr(environment, "version_store"):
            environment.version_store = FileSystemVersionStore()


__all__ = [
    "TemplateVersion",
    "VersionMetadata",
    "BaseVersionStore",
    "FileSystemVersionStore",
    "DatabaseVersionStore",
    "VersioningExtension",
    "diff_templates",
]

# Make the extension available
extensions = {"VersioningExtension": VersioningExtension}
