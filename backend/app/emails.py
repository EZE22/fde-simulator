"""The one form of email address that the app accepts."""

from typing import Annotated

from pydantic import StringConstraints

# Lower case, so Sam@example.com and sam@example.com are the same person. The
# pattern only catches typos. Firebase is what proves who owns an address.
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    ),
]
