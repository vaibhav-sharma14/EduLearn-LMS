"""Input validation and helper utilities."""

import re
import os
from werkzeug.utils import secure_filename


def validate_email(email):
    """Basic email format validation."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_password(password):
    """Password must be at least 8 characters with a letter and digit."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password):
        return False, "Password must contain at least one letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    return True, ""


def validate_username(username):
    """Username: 3-30 alphanumeric characters and underscores."""
    if not re.match(r"^[a-zA-Z0-9_]{3,30}$", username):
        return False, "Username must be 3-30 characters (letters, numbers, underscores)."
    return True, ""


def slugify(text):
    """Convert text to URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")


def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def save_upload(file, upload_folder, subfolder, allowed_extensions):
    """Validate and save uploaded file. Returns relative path or None."""
    if not file or file.filename == "":
        return None
    if not allowed_file(file.filename, allowed_extensions):
        return None

    filename = secure_filename(file.filename)
    # Prefix with timestamp to avoid collisions
    import time
    name, ext = os.path.splitext(filename)
    unique_name = f"{name}_{int(time.time())}{ext}"
    dest_dir = os.path.join(upload_folder, subfolder)
    os.makedirs(dest_dir, exist_ok=True)
    filepath = os.path.join(dest_dir, unique_name)
    file.save(filepath)
    return os.path.join(subfolder, unique_name)
