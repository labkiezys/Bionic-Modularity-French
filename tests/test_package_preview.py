import unittest

from tools.package import PROJECT, files_to_package


class PackagePreviewTests(unittest.TestCase):
    def test_package_includes_workshop_preview(self) -> None:
        self.assertIn(PROJECT / "About" / "Preview.png", files_to_package())


if __name__ == "__main__":
    unittest.main()
