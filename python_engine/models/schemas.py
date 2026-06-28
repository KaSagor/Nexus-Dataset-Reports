from pydantic import BaseModel, Field

class AnalyzeRequest(BaseModel):
    upload_id: str
    file_path: str
    report_type: str = Field(..., description="feedback | sales | renewal | custom")
    user_prompt: str = ""
    language: str = "en"

class SettingsUpdateRequest(BaseModel):
    locale: str | None = None
    theme: str | None = None
    export_path: str | None = None

class ApiKeyRequest(BaseModel):
    api_key: str

class PinRequest(BaseModel):
    pin: str
