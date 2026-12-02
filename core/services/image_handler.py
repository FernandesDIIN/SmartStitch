import os
import tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image as pil, ImageOps, features
from psd_tools import PSDImage

from ..models import WorkDirectory
from .global_logger import logFunc
from ..utils.constants import PHOTOSHOP_FILE_TYPES

WEBP_METHOD = 2
WEBP_MAX_WORKERS = 6
WEBP_SCRATCH_BUDGET = 384 * 1024 * 1024


def webp_workers(images):
    if not images:
        return 1
    # Bound simultaneous encoder buffers on very tall comic pages.
    largest = max(image.width * image.height for image in images)
    return max(1, min(WEBP_MAX_WORKERS, os.cpu_count() or 1, len(images),
                      WEBP_SCRATCH_BUDGET // max(1, largest * 12)))


class ImageHandler:
    @logFunc(inclass=True)
    def load(self, workdirectory: WorkDirectory) -> list[pil.Image]:
        """Decode and detach the first frame of each image; release source handles."""
        img_objs = []
        try:
            for name in workdirectory.input_files:
                path = os.path.join(workdirectory.input_path, name)
                ext = os.path.splitext(path)[1].lower()
                try:
                    if ext in PHOTOSHOP_FILE_TYPES:
                        image = PSDImage.open(path).topil()
                        if image is None:
                            raise ValueError("PSD has no composite image")
                    else:
                        if ext in ('.avif', '.avifs') and not features.check('avif'):
                            raise RuntimeError("AVIF decoder unavailable. Rebuild with Pillow 11.3+.")
                        with pil.open(path) as source:
                            source.seek(0)
                            image = ImageOps.exif_transpose(source)
                            image.load()
                    img_objs.append(image)
                except Exception as error:
                    raise RuntimeError(f"{path}: {error}") from error
            return img_objs
        except BaseException:
            for image in img_objs:
                image.close()
            raise

    @staticmethod
    def _write_image(output_path, image, index, img_format, quality):
        name = f'{index:02}' + img_format
        destination = os.path.join(output_path, name)
        temporary = None
        try:
            # No incomplete final file if an encoder fails.
            with tempfile.NamedTemporaryFile(prefix='.smartstitch-', suffix=img_format,
                                             dir=output_path, delete=False) as handle:
                temporary = handle.name
            if img_format in PHOTOSHOP_FILE_TYPES:
                PSDImage.frompil(image).save(temporary)
            else:
                options = {'quality': quality}
                if img_format == '.webp':
                    options['method'] = WEBP_METHOD
                image.save(temporary, **options)
            os.replace(temporary, destination)
            return name
        finally:
            image.close()
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    @logFunc(inclass=True)
    def save(self, workdirectory: WorkDirectory, img_obj: pil.Image,
             img_iteration: int, img_format: str = '.png', quality=100) -> str:
        os.makedirs(workdirectory.output_path, exist_ok=True)
        name = self._write_image(workdirectory.output_path, img_obj, img_iteration,
                                 img_format.lower(), quality)
        workdirectory.output_files.append(name)
        return name

    def save_batch(self, workdirectory, img_objs, img_format='.png', quality=100):
        """Parallel WebP encoding; report in page order from the calling thread."""
        img_format = img_format.lower()
        try:
            os.makedirs(workdirectory.output_path, exist_ok=True)
            def write(item):
                index, image = item
                return self._write_image(workdirectory.output_path, image, index,
                                         img_format, quality)
            workers = webp_workers(img_objs) if img_format == '.webp' else 1
            jobs = enumerate(img_objs, 1)
            if workers == 1:
                for job in jobs:
                    name = write(job)
                    workdirectory.output_files.append(name)
                    yield name
            else:
                with ThreadPoolExecutor(max_workers=workers, thread_name_prefix='webp') as pool:
                    for name in pool.map(write, jobs):
                        workdirectory.output_files.append(name)
                        yield name
        finally:
            # Also release images that were not reached after an error.
            for image in img_objs:
                image.close()

    def save_all(self, workdirectory, img_objs, img_format='.png', quality=100):
        for _ in self.save_batch(workdirectory, img_objs, img_format, quality):
            pass
        return workdirectory
