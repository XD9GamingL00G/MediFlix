"""Auth settings (use env vars in production)."""
import os

SECRET_KEY = os.environ.get("MEDIFLIX_SECRET_KEY", "change-me-in-production-use-env")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days
