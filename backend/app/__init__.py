import os

import truststore

truststore.inject_into_ssl()  # Windows 시스템 인증서 저장소로 SSL 컨텍스트를 대체 (httpx/google-genai SSL 오류 방지)

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

load_dotenv()

_REQUIRED_ENV_VARS = ["GEMINI_API_KEY", "FOOD_SAFETY_API_KEY", "FRONTEND_ORIGIN"]


def _ensure_required_env_vars():
    for key in _REQUIRED_ENV_VARS:
        if not os.environ.get(key):
            raise RuntimeError(f"필수 환경변수 {key}가 설정되지 않았습니다. .env를 확인하세요.")


def create_app() -> Flask:
    _ensure_required_env_vars()

    app = Flask(__name__)
    app.json.ensure_ascii = False

    frontend_origin = os.environ["FRONTEND_ORIGIN"]
    CORS(app, resources={r"/api/*": {"origins": frontend_origin}})

    upload_dir = os.environ.get("UPLOAD_TMP_DIR", "backend/uploads")
    os.makedirs(upload_dir, exist_ok=True)

    from .routes import api_bp

    app.register_blueprint(api_bp)

    return app
