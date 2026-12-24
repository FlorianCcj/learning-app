"""The greatest size of a name that a request gives. The model checks it before anything reads the
name; the limit of each kind of name, which is shorter, then answers with its own code."""

from typing import Annotated

from pydantic import Field

from learning_app_api.config import NAME_MAX_CHARS

Name = Annotated[str, Field(max_length=NAME_MAX_CHARS)]
