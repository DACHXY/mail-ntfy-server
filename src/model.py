from pydantic import BaseModel, Field


class Context(BaseModel):
    stage: str


class EnvelopeFrom(BaseModel):
    address: str


class EnvelopeTo(BaseModel):
    address: str


class Envelope(BaseModel):
    from_: EnvelopeFrom = Field(alias="from")
    to: list[EnvelopeTo]


class Message(BaseModel):
    headers: list[list[str]]
    serverHeaders: list[list[str]] = Field(default_factory=list)
    contents: str
    size: int


class MTARequest(BaseModel):
    context: Context
    envelope: Envelope
    message: Message
