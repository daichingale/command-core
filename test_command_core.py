from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from command_core import make_report, save_report


class CommandCoreTests(unittest.TestCase):
    def test_report_includes_only_selected_checks(self):
        with patch('command_core.shutil.which', side_effect=lambda name: 'git.exe' if name == 'git' else None):
            report = make_report({'tools'}, '.')
        self.assertIn('git: あり', report)
        self.assertIn('node: 見つかりません', report)
        self.assertNotIn('Python:', report)
        self.assertNotIn('空き:', report)

    def test_disk_check_handles_a_missing_folder_and_continues(self):
        with TemporaryDirectory() as folder:
            report = make_report({'disk', 'tools'}, Path(folder) / 'missing')
        self.assertIn('確認できませんでした', report)
        self.assertIn('git:', report)

    def test_disk_check_reads_capacity_for_an_existing_folder(self):
        with TemporaryDirectory() as folder:
            report = make_report({'disk'}, folder)
        self.assertIn(folder, report)
        self.assertIn('GiB', report)

    def test_save_preserves_existing_report(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'report.txt'
            save_report(path, '診断結果\n')
            with self.assertRaises(FileExistsError):
                save_report(path, '置き換え')
            self.assertEqual(path.read_text(encoding='utf-8'), '診断結果\n')


if __name__ == '__main__':
    unittest.main()
