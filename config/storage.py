
import os

from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

from cloudinary_storage.storage import (
    MediaCloudinaryStorage,
    RawMediaCloudinaryStorage,
)


@deconstructible
class CloudinaryMediaRouter(Storage):
    """
    Routes image uploads to Cloudinary image storage
    and all other uploads to Cloudinary raw storage.

    This allows existing ImageField and FileField
    definitions to remain unchanged.
    """

    IMAGE_EXTENSIONS = {
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".webp",
        ".bmp",
        ".tif",
        ".tiff",
        ".ico",
        ".avif",
    }

    def __init__(self):
        self.image_storage = MediaCloudinaryStorage()
        self.raw_storage = RawMediaCloudinaryStorage()

    def _get_storage(self, name):
        extension = os.path.splitext(name)[1].lower()

        if extension in self.IMAGE_EXTENSIONS:
            return self.image_storage

        return self.raw_storage

    def _open(self, name, mode="rb"):
        return self._get_storage(name).open(name, mode)

    def _save(self, name, content):
        return self._get_storage(name).save(name, content)

    def delete(self, name):
        return self._get_storage(name).delete(name)

    def exists(self, name):
        return self._get_storage(name).exists(name)

    def listdir(self, path):
        image_dirs, image_files = self.image_storage.listdir(path)
        raw_dirs, raw_files = self.raw_storage.listdir(path)

        directories = sorted(set(image_dirs) | set(raw_dirs))
        files = sorted(set(image_files) | set(raw_files))

        return directories, files

    def size(self, name):
        return self._get_storage(name).size(name)

    def url(self, name):
        return self._get_storage(name).url(name)

    def get_accessed_time(self, name):
        return self._get_storage(name).get_accessed_time(name)

    def get_created_time(self, name):
        return self._get_storage(name).get_created_time(name)

    def get_modified_time(self, name):
        return self._get_storage(name).get_modified_time(name)
