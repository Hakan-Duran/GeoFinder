"""Shared exception hierarchy for GeoFinder."""


class GeoFinderError(Exception):
    """Base exception for all GeoFinder errors."""


class ConfigurationError(GeoFinderError):
    """Raised when application configuration is invalid."""


class LabError(GeoFinderError):
    """Raised when a containerlab operation fails."""


class TopologyNotFoundError(LabError):
    """Raised when a requested topology cannot be resolved."""


class PcapCaptureError(LabError):
    """Raised when PCAP capture fails."""


class ZeekProcessingError(GeoFinderError):
    """Raised when Zeek PCAP processing fails."""
