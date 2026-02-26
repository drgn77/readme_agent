from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class RepoAnalysis(BaseModel):
    repo_name: str
    primary_language: str
    tech_stack: Optional[List[str]] = Field(default_factory=list)
    dependencies: Optional[List[str]] = Field(default_factory=list)
    project_type: str
    entry_points: str
    env_variables: Optional[List[str]] = Field(default_factory=list)
    has_tests: bool
    has_docker: bool
    file_count: int
    key_directories: Optional[List[str]] = Field(default_factory=list)
    summary: str

    @field_validator("tech_stack", "dependencies", "env_variables", "key_directories", mode="before")
    @classmethod
    def none_to_empty_list(cls, v):
        return v if v is not None else []


class QAIssue(BaseModel):
    severity: str
    section: str
    claim: str
    reason: str


class QAResult(BaseModel):
    passed: bool
    issues: Optional[List[QAIssue]] = Field(default_factory=list)

    @field_validator("issues", mode="before")
    @classmethod
    def none_to_empty_list(cls, v):
        return v if v is not None else []
