"""The greatest size of a name that a request gives. The model checks it before anything reads the
name; the limit of each kind of name, which is shorter, then answers with its own code."""

from typing import Annotated

from pydantic import Field

# The settings of config.py that limit a name stop there too.
NAME_MAX_CHARS = 200
Name = Annotated[str, Field(max_length=NAME_MAX_CHARS)]
