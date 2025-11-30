import os
import tempfile
import shutil
import json
from datetime import datetime
import unittest
from jinja2 import Environment, FileSystemLoader
from jinja2.versioning import TemplateVersion, FileSystemVersionStore, DatabaseVersionStore, diff_templates


class TestTemplateVersion(unittest.TestCase):
    """Test TemplateVersion class."""

    def test_template_version_creation(self):
        """Test creating a TemplateVersion instance."""
        version = TemplateVersion(
            template_name="test.html",
            version="1.0.0",
            source="<h1>Hello</h1>",
            created_at=datetime.utcnow(),
            author="testuser",
            message="Initial version",
            previous_version=None,
            meta={"test": "meta"}
        )
        
        self.assertEqual(version.template_name, "test.html")
        self.assertEqual(version.version, "1.0.0")
        self.assertEqual(version.source, "<h1>Hello</h1>")
        self.assertEqual(version.author, "testuser")
        self.assertEqual(version.message, "Initial version")
        self.assertEqual(version.meta, {"test": "meta"})


class TestFileSystemVersionStore(unittest.TestCase):
    """Test FileSystemVersionStore class."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.store = FileSystemVersionStore(self.temp_dir)

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir)

    def test_create_version(self):
        """Test creating a new version."""
        version = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        self.assertEqual(version, "1.0.0")

    def test_get_version(self):
        """Test getting a specific version."""
        # Create a version
        version = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        # Get the version
        version_info = self.store.get_version("test.html", version)
        
        self.assertIsNotNone(version_info)
        self.assertEqual(version_info["template_name"], "test.html")
        self.assertEqual(version_info["version"], "1.0.0")
        self.assertEqual(version_info["template_source"], "<h1>Hello</h1>")
        self.assertEqual(version_info["author"], "testuser")
        self.assertEqual(version_info["message"], "Initial version")

    def test_get_latest_version(self):
        """Test getting the latest version."""
        # Create multiple versions
        self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Version 1"
        )
        
        version2 = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello World</h1>",
            author="testuser",
            message="Version 2"
        )
        
        # Get latest version
        latest = self.store.get_latest_version("test.html")
        
        self.assertIsNotNone(latest)
        self.assertEqual(latest["version"], version2)
        self.assertEqual(latest["template_source"], "<h1>Hello World</h1>")

    def test_get_versions(self):
        """Test getting version history."""
        # Create multiple versions
        for i in range(3):
            self.store.create_version(
                template_name="test.html",
                source=f"<h1>Hello {i}</h1>",
                author="testuser",
                message=f"Version {i+1}"
            )
        
        # Get version history
        versions = self.store.get_version_history("test.html")
        
        self.assertEqual(len(versions), 3)
        self.assertEqual(versions[0]["version"], "1.0.0")
        self.assertEqual(versions[1]["version"], "2.0.0")
        self.assertEqual(versions[2]["version"], "3.0.0")

    def test_delete_version(self):
        """Test deleting a version."""
        # Create a version
        version = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        # Delete the version
        self.store.delete_version("test.html", version)
        
        # Try to get the deleted version - should raise TemplateNotFound
        with self.assertRaises(TemplateNotFound):
            self.store.get_version("test.html", version)

    def test_generate_version_number(self):
        """Test version number generation."""
        # Test first version
        version = self.store._generate_version_number(None)
        self.assertEqual(version, "1.0.0")
        
        # Test incrementing from 1.0.0
        version = self.store._generate_version_number("1.0.0")
        self.assertEqual(version, "2.0.0")
        
        # Test incrementing from 1.1.0
        version = self.store._generate_version_number("1.1.0")
        self.assertEqual(version, "2.0.0")
        
        # Test incrementing from 2.3.4
        version = self.store._generate_version_number("2.3.4")
        self.assertEqual(version, "3.0.0")


class TestDatabaseVersionStore(unittest.TestCase):
    """Test DatabaseVersionStore class."""

    def setUp(self):
        """Set up test environment."""
        self.db_path = tempfile.mktemp(suffix='.db')
        self.store = DatabaseVersionStore(self.db_path)

    def tearDown(self):
        """Clean up test environment."""
        os.remove(self.db_path)

    def test_create_version(self):
        """Test creating a new version."""
        version = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        self.assertEqual(version, "1.0.0")

    def test_get_version(self):
        """Test getting a specific version."""
        # Create a version
        version = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        # Get the version
        version_info = self.store.get_version("test.html", version)
        
        self.assertIsNotNone(version_info)
        self.assertEqual(version_info.template_name, "test.html")
        self.assertEqual(version_info.version, "1.0.0")
        self.assertEqual(version_info.source, "<h1>Hello</h1>")
        self.assertEqual(version_info.author, "testuser")
        self.assertEqual(version_info.message, "Initial version")

    def test_get_latest_version(self):
        """Test getting the latest version."""
        # Create multiple versions
        self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Version 1"
        )
        
        version2 = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello World</h1>",
            author="testuser",
            message="Version 2"
        )
        
        # Get latest version
        latest = self.store.get_latest_version("test.html")
        
        self.assertIsNotNone(latest)
        self.assertEqual(latest.version, version2)
        self.assertEqual(latest.source, "<h1>Hello World</h1>")

    def test_get_versions(self):
        """Test getting version history."""
        # Create multiple versions
        for i in range(3):
            self.store.create_version(
                template_name="test.html",
                source=f"<h1>Hello {i}</h1>",
                author="testuser",
                message=f"Version {i+1}"
            )
        
        # Get version history
        versions = self.store.get_versions("test.html")
        
        self.assertEqual(len(versions), 3)
        self.assertEqual(versions[0].version, "3.0.0")
        self.assertEqual(versions[1].version, "2.0.0")
        self.assertEqual(versions[2].version, "1.0.0")

    def test_delete_version(self):
        """Test deleting a version."""
        # Create a version
        version = self.store.create_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        # Delete the version
        success = self.store.delete_version("test.html", version)
        
        self.assertTrue(success)
        
        # Try to get the deleted version
        version_info = self.store.get_version("test.html", version)
        self.assertIsNone(version_info)


class TestDiffTemplates(unittest.TestCase):
    """Test diff_templates function."""

    def test_diff_text_format(self):
        """Test diff in text format."""
        old_source = """<h1>Hello</h1>
<p>Old content</p>"""
        new_source = """<h1>Hello World</h1>
<p>New content</p>"""
        
        diff_result = diff_templates(old_source, new_source, format='text')
        
        self.assertIn('Hello', diff_result)
        self.assertIn('Hello World', diff_result)
        self.assertIn('Old content', diff_result)
        self.assertIn('New content', diff_result)
        self.assertIn('-', diff_result)  # Deleted lines
        self.assertIn('+', diff_result)  # Added lines

    def test_diff_html_format(self):
        """Test diff in HTML format."""
        old_source = """<h1>Hello</h1>
<p>Old content</p>"""
        new_source = """<h1>Hello World</h1>
<p>New content</p>"""
        
        diff_result = diff_templates(old_source, new_source, format='html')
        
        self.assertIn('<h1>Hello', diff_result)
        self.assertIn('Hello World</h1>', diff_result)
        self.assertIn('<del>Old content</del>', diff_result)
        self.assertIn('<ins>New content</ins>', diff_result)
        self.assertIn('<div class="diff">', diff_result)

    def test_diff_json_format(self):
        """Test diff in JSON format."""
        old_source = """<h1>Hello</h1>
<p>Old content</p>"""
        new_source = """<h1>Hello World</h1>
<p>New content</p>"""
        
        diff_result = diff_templates(old_source, new_source, format='json')
        diff_data = json.loads(diff_result)
        
        self.assertIsInstance(diff_data, list)
        self.assertGreater(len(diff_data), 0)
        self.assertIn('type', diff_data[0])
        self.assertIn('line', diff_data[0])


class TestEnvironmentIntegration(unittest.TestCase):
    """Test integration with Jinja Environment."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create a test template
        self.template_path = os.path.join(self.temp_dir, "test.html")
        with open(self.template_path, 'w') as f:
            f.write("<h1>Hello</h1>")

        # Create environment with version store
        self.env = Environment(
            loader=FileSystemLoader(self.temp_dir),
            version_store=FileSystemVersionStore(os.path.join(self.temp_dir, '.versions'))
        )

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir)

    def test_create_template_version(self):
        """Test creating a template version from environment."""
        # Load template
        template = self.env.get_template("test.html")
        
        # Create version
        version = self.env.create_template_version(
            template_name="test.html",
            source=template.source,
            author="testuser",
            message="Initial version"
        )
        
        self.assertEqual(version, "1.0.0")

    def test_get_template_version(self):
        """Test getting a template version from environment."""
        # Create a version
        version = self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Initial version"
        )
        
        # Get the version
        version_info = self.env.get_template_version("test.html", version)
        
        self.assertIsNotNone(version_info)
        self.assertEqual(version_info.version, "1.0.0")

    def test_get_template_version_history(self):
        """Test getting template version history from environment."""
        # Create multiple versions
        for i in range(3):
            self.env.create_template_version(
                template_name="test.html",
                source=f"<h1>Hello {i}</h1>",
                author="testuser",
                message=f"Version {i+1}"
            )
        
        # Get version history
        versions = self.env.get_template_version_history("test.html")
        
        self.assertEqual(len(versions), 3)
        self.assertEqual(versions[0].version, "3.0.0")

    def test_compare_template_versions(self):
        """Test comparing template versions from environment."""
        # Create two versions
        self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Version 1"
        )
        
        self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello World</h1>",
            author="testuser",
            message="Version 2"
        )
        
        # Compare versions
        diff_result = self.env.compare_template_versions(
            template_name="test.html",
            version1="1.0.0",
            version2="2.0.0"
        )
        
        self.assertIn('Hello', diff_result)
        self.assertIn('Hello World', diff_result)

    def test_rollback_template_version(self):
        """Test rolling back template version from environment."""
        # Create two versions
        self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Version 1"
        )
        
        version2 = self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello World</h1>",
            author="testuser",
            message="Version 2"
        )
        
        # Roll back to version 1
        result = self.env.rollback_template_version(
            template_name="test.html",
            version="1.0.0",
            output_path=os.path.join(self.temp_dir, "rolled_back.html")
        )
        
        self.assertTrue(result)
        
        # Check the rolled back file
        with open(os.path.join(self.temp_dir, "rolled_back.html"), 'r') as f:
            content = f.read()
        
        self.assertEqual(content, "<h1>Hello</h1>")

    def test_get_template_by_version(self):
        """Test getting a specific version of a template."""
        # Create two versions
        self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello</h1>",
            author="testuser",
            message="Version 1"
        )
        
        self.env.create_template_version(
            template_name="test.html",
            source="<h1>Hello World</h1>",
            author="testuser",
            message="Version 2"
        )
        
        # Get version 1
        template_v1 = self.env.get_template_by_version("test.html", "1.0.0")
        rendered_v1 = template_v1.render()
        self.assertEqual(rendered_v1, "<h1>Hello</h1>")
        
        # Get version 2
        template_v2 = self.env.get_template_by_version("test.html", "2.0.0")
        rendered_v2 = template_v2.render()
        self.assertEqual(rendered_v2, "<h1>Hello World</h1>")


if __name__ == '__main__':
    unittest.main()