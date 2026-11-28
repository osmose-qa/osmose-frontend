from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response


class XMLResponse(Response):
    media_type = "text/xml; charset=utf-8"


class GeoJSONResponse(JSONResponse):
    media_type = "application/vnd.geo+json"


def merge_vary_header(response: Response, value: str) -> None:
    current_vary = response.headers.get("Vary", "")
    vary_values = list(filter(None, map(str.strip, current_vary.split(","))))
    vary_values_lc = set(map(str.lower, vary_values))
    if value.lower() not in vary_values_lc:
        vary_values.append(value)
    if vary_values:
        response.headers["Vary"] = ", ".join(vary_values)


def install_vary_accept_language_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def vary_accept_language_middleware(request: Request, call_next):
        response = await call_next(request)
        if getattr(request.state, "vary_accept_language", False):
            merge_vary_header(response, "Accept-Language")
        return response
