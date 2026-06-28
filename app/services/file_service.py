"""File upload service."""

from flask import current_app

from app.utils.validators import save_upload


class FileService:
    """Handles validated file uploads."""

    @staticmethod
    def save_video(file):
        return save_upload(
            file,
            current_app.config["UPLOAD_FOLDER"],
            "videos",
            current_app.config["ALLOWED_VIDEO_EXTENSIONS"],
        )

    @staticmethod
    def save_document(file):
        return save_upload(
            file,
            current_app.config["UPLOAD_FOLDER"],
            "documents",
            current_app.config["ALLOWED_DOCUMENT_EXTENSIONS"],
        )

    @staticmethod
    def save_assignment(file):
        return save_upload(
            file,
            current_app.config["UPLOAD_FOLDER"],
            "assignments",
            current_app.config["ALLOWED_DOCUMENT_EXTENSIONS"],
        )

    @staticmethod
    def save_image(file):
        return save_upload(
            file,
            current_app.config["UPLOAD_FOLDER"],
            "images",
            current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
        )

    @staticmethod
    def get_upload_path(relative_path):
        """Return full filesystem path for a relative upload path."""
        if not relative_path:
            return None
        return f"{current_app.config['UPLOAD_FOLDER']}/{relative_path}".replace("\\", "/")
