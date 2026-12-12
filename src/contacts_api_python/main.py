import logging
import time

from fastapi import FastAPI
from fastapi import Request
from fastapi import status
from fastapi.responses import JSONResponse

from contacts_api_python.config import configure_logging
from contacts_api_python.config import get_settings
from contacts_api_python.constants import DESCRIPTION
from contacts_api_python.exceptions import ContactNotFoundError
from contacts_api_python.routers import contacts

configure_logging(debug=get_settings().debug)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=DESCRIPTION,
    description="An API for managing contacts that are typically stored in a mobile phone’s address book.",
)

app.include_router(contacts.router)


@app.middleware("http")
async def log_request(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = (time.perf_counter() - start_time) * 1000
    logger.info(
        "%s %s completed in %.2fms with status code %s",
        request.method,
        request.url.path,
        process_time,
        response.status_code,
    )
    return response


@app.exception_handler(ContactNotFoundError)
def handle_contact_not_found_error(request: Request, exc: ContactNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Contact not found"},
    )


@app.exception_handler(FileNotFoundError)
def handle_file_not_found_error(request: Request, exc: FileNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "No contacts file"},
    )


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "app": DESCRIPTION,
        "docs": "/docs",
    }
