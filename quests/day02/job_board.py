"""Day 2 · The job board bouncer

Job postings arrive from scrapers and forms, and they're messy. Your job: let the good ones in
as clean Pydantic models, and turn the bad ones away with a clear reason.

Run `python quest.py 2` after each TODO.
"""
from pydantic import BaseModel, HttpUrl, Field, ValidationError, field_validator, model_validator  # noqa: F401


class JobPosting(BaseModel):
    # TODO 2.1 · fields:
    title : str
    company : str
    url : HttpUrl
    salary_lpa : float | None = Field(default=None, ge=0)
    remote : bool = False
    location : str | None = None
    
    # TODO 2.2 · Clean up the title with a @field_validator("title"):
    @field_validator("title")
    @classmethod
    def clean_title(cls, value):
        value = " ".join(value.split())

        if not value:
            raise ValueError("title can't be empty")

        return value
    
    # TODO 2.3 · Add a @model_validator(mode="after"):
    @model_validator(mode="after")
    def check_location(self):
        if not self.remote and not self.location:
            raise ValueError("location is required for on-site jobs")

        return self

def parse_postings(raw: list[dict]) -> tuple[list[JobPosting], list[str]]:
    """TODO 2.4 · Validate every record.

    Return (valid_postings, errors). For each bad record add ONE error string, using the first error
    Pydantic reports, in this exact format:  "record {index}: {field}: {message}"
    e.g. "record 3: url: Input should be a valid URL, relative URL without a base"
    (index starts at 0; field is the first item of the error's "loc", or "posting" if loc is empty)
    """
    valid_postings = []
    errors = []

    for index, posting_data in enumerate(raw):
        try:
            posting = JobPosting(**posting_data)
            valid_postings.append(posting)

        except ValidationError as error:
            error_details = error.errors()[0]
            field = error_details["loc"][0] if error_details["loc"] else "posting"
            message = error_details["msg"]

            errors.append(f"record {index}: {field}: {message}")

    return valid_postings, errors