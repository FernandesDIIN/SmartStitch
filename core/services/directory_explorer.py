import os

from natsort import natsorted

from ..models import WorkDirectory
from ..utils.constants import OUTPUT_SUFFIX, POSTPROCESS_SUFFIX, SUPPORTED_IMG_TYPES
from ..utils.errors import DirectoryException
from .global_logger import logFunc


def generated_folder(name):
    return name.casefold().endswith((OUTPUT_SUFFIX.casefold(), POSTPROCESS_SUFFIX.casefold()))


def canonical(path):
    return os.path.normcase(os.path.realpath(path))


class DirectoryExplorer:
    def run(self, input, **kwargs):
        return self.explore_directories(self.get_main_directory(input, **kwargs))

    @logFunc(inclass=True)
    def get_main_directory(self, input: str, **kwargs: str) -> WorkDirectory:
        if not input or not os.path.isdir(input):
            raise DirectoryException("Missing or inaccessible Input Directory")
        input_path = os.path.abspath(input)
        output_path = os.path.abspath(kwargs.get('output') or input_path + OUTPUT_SUFFIX)
        postprocess_path = os.path.abspath(kwargs.get('postprocess') or input_path + POSTPROCESS_SUFFIX)
        if canonical(input_path) in (canonical(output_path), canonical(postprocess_path)):
            raise DirectoryException("Input and output directories must be different")
        return WorkDirectory(input_path, output_path, postprocess_path)

    @logFunc(inclass=True)
    def explore_directories(self, main_directory: WorkDirectory) -> list[WorkDirectory]:
        work_directories = []
        excluded = {canonical(main_directory.output_path), canonical(main_directory.postprocess_path)}
        def fail(error):
            raise DirectoryException(str(error))
        for dir_root, folders, files in os.walk(main_directory.input_path, topdown=True, onerror=fail):
            # Do not recursively stitch previously generated pages.
            folders[:] = natsorted(name for name in folders
                                   if not generated_folder(name)
                                   and canonical(os.path.join(dir_root, name)) not in excluded
                                   and not os.path.islink(os.path.join(dir_root, name)))
            img_files = natsorted(file for file in files if file.lower().endswith(SUPPORTED_IMG_TYPES))
            if img_files:
                rel_root = os.path.relpath(dir_root, main_directory.input_path)
                directory = WorkDirectory(dir_root,
                    os.path.join(main_directory.output_path, rel_root),
                    os.path.join(main_directory.postprocess_path, rel_root))
                directory.input_files = img_files
                work_directories.append(directory)
        if not work_directories:
            raise DirectoryException('No valid work directories were found!')
        return work_directories
