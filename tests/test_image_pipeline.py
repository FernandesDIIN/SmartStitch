import os
import tempfile
import unittest
from pathlib import Path

from PIL import Image, features
from core.models import WorkDirectory
from core.services.directory_explorer import DirectoryExplorer
from core.services.image_handler import ImageHandler, webp_workers


class ImagePipelineTests(unittest.TestCase):
    def test_avif_and_other_formats(self):
        self.assertTrue(features.check('avif'), 'AVIF must be available in the build environment')
        with tempfile.TemporaryDirectory() as root:
            for name in ('01.AVIF', '02.tif', '03.gif', '04.png', '05.qoi'):
                with Image.new('RGB', (40, 60), 'red') as image:
                    image.save(Path(root) / name)
            work = DirectoryExplorer().run(root)[0]
            self.assertEqual(len(work.input_files), 5)
            images = ImageHandler().load(work)
            try:
                self.assertEqual([image.size for image in images], [(40, 60)] * 5)
            finally:
                for image in images:
                    image.close()

    def test_natural_directory_order_and_exclusion(self):
        with tempfile.TemporaryDirectory() as root:
            for folder in ('10', '2', 'old [stitched]', 'old [processed]', 'custom'):
                path = Path(root) / folder
                path.mkdir()
                with Image.new('RGB', (8, 8)) as image:
                    image.save(path / '01.png')
            jobs = DirectoryExplorer().run(root, output=str(Path(root) / 'custom'))
            self.assertEqual([os.path.basename(job.input_path) for job in jobs], ['2', '10'])

    def test_webp_batch_order_and_dimensions(self):
        with tempfile.TemporaryDirectory() as root:
            work = WorkDirectory(root, str(Path(root) / 'output'), root + ' [processed]')
            images = [Image.new('RGB', (80, 120), (i * 20, 0, 0)) for i in range(1, 9)]
            names = list(ImageHandler().save_batch(work, images, '.webp', 95))
            self.assertEqual(names, [f'{i:02}.webp' for i in range(1, 9)])
            self.assertEqual(work.output_files, names)
            for name in names:
                with Image.open(Path(work.output_path) / name) as image:
                    self.assertEqual(image.format, 'WEBP')
                    self.assertEqual(image.size, (80, 120))
            self.assertEqual(sorted(os.listdir(work.output_path)), names)

    def test_worker_memory_bound(self):
        class LargePage:
            width, height = 16000, 16000
        self.assertEqual(webp_workers([LargePage()] * 8), 1)

    def test_failed_encoding_does_not_leave_partial_file(self):
        with tempfile.TemporaryDirectory() as root:
            work = WorkDirectory(root, str(Path(root) / 'output'), root + ' [processed]')
            with self.assertRaises(Exception):
                list(ImageHandler().save_batch(work, [Image.new('RGB', (8, 8))], '.unknown'))
            self.assertEqual(os.listdir(work.output_path), [])


if __name__ == '__main__':
    unittest.main()
