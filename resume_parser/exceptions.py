class ResumeParserError(Exception):
    """Base exception for this package."""


class UnsupportedFileTypeError(ResumeParserError):
    """Raised when no parser is available for a file suffix."""


class ParseError(ResumeParserError):
    """Raised when a file cannot be parsed into text."""


class ExtractionError(ResumeParserError):
    """Raised when a field extractor fails."""


class ConfigurationError(ResumeParserError):
    """Raised when framework configuration is invalid."""

