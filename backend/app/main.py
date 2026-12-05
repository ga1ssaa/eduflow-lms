from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp

from app.api.v1.router import router
from app.auth.limits import AuthAttemptLimiter
from app.core.config import Settings, get_settings
from app.core.security_headers import SecurityHeaders


class EduFlowAPI(FastAPI):
    def __init__(self, settings: Settings) -> None:
        super().__init__(title="EduFlow LMS API", version="0.4.0")
        self.settings = settings

    def build_middleware_stack(self) -> ASGIApp:
        # Wrap Starlette's error handler so generated 500s and CORS preflights
        # receive the same security headers as ordinary endpoint responses.
        app = super().build_middleware_stack()
        origins = list(
            dict.fromkeys(self.settings.cors_origins + self.settings.auth_allowed_origins)
        )
        if origins:
            app = CORSMiddleware(
                app,
                allow_origins=origins,
                allow_credentials=True,
                allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
                allow_headers=["Accept", "Content-Type", "Authorization", "X-CSRF-Token"],
            )
        return SecurityHeaders(app, production=self.settings.environment == "production")


def create_app() -> FastAPI:
    application = EduFlowAPI(get_settings())
    application.state.auth_attempts = AuthAttemptLimiter()

    @application.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, error: RequestValidationError
    ) -> JSONResponse:
        # Pydantic's default JSON error includes submitted credentials as `input`.
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {key: item[key] for key in ("type", "loc", "msg")} for item in error.errors()
                ]
            },
        )

    application.include_router(router)
    return application
