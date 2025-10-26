from pydantic import BaseModel, Field

class Reflection(BaseModel):
    is_valid: bool = Field(..., description="Is the generated code syntactically correct and renderable? The raw, corrected code block. If the code doesn't contain any markdown fences (like ``` or unnecessary strings then it is valid")
    critique: str = Field(..., description="What makes the diagram valid or invalid.")
    