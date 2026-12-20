"""Custom exceptions so the menu can react to each kind of problem."""


class IPLError(Exception):
    """Base class for all errors raised by this project."""


class DataFileError(IPLError):
    """The CSV is missing, unreadable, empty or lacks required columns."""


class TeamNotFoundError(IPLError):
    """The team typed by the user is not in the dataset."""


class VenueNotFoundError(IPLError):
    """The venue typed by the user is not in the dataset."""


class AmbiguousVenueError(IPLError):
    """More than one venue matches the text typed by the user."""

    def __init__(self, options):
        super().__init__("Several venues match: " + "; ".join(options))
        self.options = options
