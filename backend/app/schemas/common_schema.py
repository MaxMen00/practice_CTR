from pydantic import BaseModel


class UploadResultSchema(BaseModel):
    entity: str
    created: int
    updated: int
    skipped: int
    errors: list[str]


class SampleGenerateRequestSchema(BaseModel):
    departments_count: int = 8
    employees_count: int = 60
    cases_count: int = 500
    operations_count: int = 3000


class SampleGenerateResultSchema(BaseModel):
    departments_created: int
    employees_created: int
    cases_created: int
    operations_created: int
    message: str
