import unittest
import os
import tempfile
import shutil
from unittest.mock import patch
from src.ProfileBackup import list_backups


class TestProfileBackup(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_list_backups_empty(self):
        with patch("src.ProfileBackup.get_backup_dir", return_value=self.test_dir):
            backups = list_backups()
            self.assertEqual(backups, [])

    def test_list_backups_sorted_by_mtime(self):
        with patch("src.ProfileBackup.get_backup_dir", return_value=self.test_dir):
            b1 = os.path.join(self.test_dir, "backup_1")
            b2 = os.path.join(self.test_dir, "backup_2")
            os.makedirs(b1)
            os.makedirs(b2)
            with open(os.path.join(b1, "database.db"), "w") as f:
                f.write("test")
            with open(os.path.join(b2, "database.db"), "w") as f:
                f.write("test")

            # Set mtime so b2 is newer
            os.utime(b1, (1000, 1000))
            os.utime(b2, (2000, 2000))

            backups = list_backups()
            self.assertEqual(len(backups), 2)
            self.assertEqual(backups[0][0], "backup_2")
            self.assertEqual(backups[1][0], "backup_1")


if __name__ == "__main__":
    unittest.main()

