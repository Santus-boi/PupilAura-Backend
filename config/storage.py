
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

from cloudinary_storage.storage import (
    MediaCloudinaryStorage,
    RawMediaCloudinaryStorage,
)


@deconstructible
class CloudinaryMediaRouter(Storage):
    """
    Routes existing PupilAura image upload directories
    to Cloudinary image storage.

    All other upload directories use Cloudinary raw storage.
    """

    IMAGE_UPLOAD_PREFIXES = (
        "profile_pictures/",
        "course_thumbnails/",
        "lesson_images/",
        "tech_course_thumbnails/",
        "tech_lesson_images/",
        "play_learn/games/",
        "play_learn/stories/",
        "play_learn/cartoon_stories/covers/",
        "play_learn/cartoon_stories/scenes/",
        "exam_questions/",
    )

    def __init__(self):
        self.image_storage = MediaCloudinaryStorage()
        self.raw_storage = RawMediaCloudinaryStorage()

    def _get_storage(self, name):
        normalized_name = name.lstrip("/")

        if normalized_name.startswith(
            self.IMAGE_UPLOAD_PREFIXES
        ):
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
        image_dirs, image_files = (
            self.image_storage.listdir(path)
        )

        raw_dirs, raw_files = (
            self.raw_storage.listdir(path)
        )

        return (
            sorted(set(image_dirs) | set(raw_dirs)),
            sorted(set(image_files) | set(raw_files)),
        )

    def size(self, name):
        return self._get_storage(name).size(name)

    def url(self, name):
        return self._get_storage(name).url(name)

    def get_accessed_time(self, name):
        return self._get_storage(
            name
        ).get_accessed_time(name)

    def get_created_time(self, name):
        return self._get_storage(
            name
        ).get_created_time(name)

    def get_modified_time(self, name):
        return self._get_storage(
            name
        ).get_modified_time(name)
