import hashlib
import os
import tempfile
from pathlib import Path
from .config import settings


class ContentAddressedStorage:
    """Local content-addressed store (SHA-256). Swap for S3-compatible backend later."""

    def __init__(self, root=None):
        self.root = Path(root or settings.STORAGE_DIR)

    def put(self, data: bytes) -> tuple[str, str]:
        sha = hashlib.sha256(data).hexdigest()
        dest = self.root / sha[:2] / sha[2:4] / sha
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            # Atomic rename avoids partial assets and concurrent duplicate-upload races.
            fd, temporary = tempfile.mkstemp(prefix=".asset-", dir=dest.parent)
            try:
                with os.fdopen(fd, "wb") as handle:
                    handle.write(data)
                os.replace(temporary, dest)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
        return sha, str(dest)

    def get_path(self, sha: str) -> Path:
        return self.root / sha[:2] / sha[2:4] / sha

    def exists(self, sha: str) -> bool:
        return self.get_path(sha).exists()


storage = ContentAddressedStorage()
