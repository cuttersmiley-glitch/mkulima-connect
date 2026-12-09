import os
import cloudinary
import cloudinary.uploader
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class CloudinaryMediaStorage(Storage):
    """Stores uploaded images on Cloudinary so they survive server restarts."""

    def _save(self, name, content):
        folder = os.path.dirname(name)
        res = cloudinary.uploader.upload(content, folder=folder or None, resource_type="image")
        return f"{res['public_id']}.{res['format']}"

    def _open(self, name, mode="rb"):
        raise NotImplementedError("Images are served directly from Cloudinary.")

    def exists(self, name):
        return False

    def delete(self, name):
        pass

    def url(self, name):
        cloud = cloudinary.config().cloud_name
        return f"https://res.cloudinary.com/{cloud}/image/upload/{name}"