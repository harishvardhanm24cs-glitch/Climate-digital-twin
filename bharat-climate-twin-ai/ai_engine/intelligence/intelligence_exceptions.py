class IntelligenceError(Exception):
    """Base exception class for Climate Intelligence Engine errors."""
    pass

class StateValidationError(IntelligenceError):
    """Raised when Digital Twin state fails schema validation checks."""
    pass

class RepositoryAccessError(IntelligenceError):
    """Raised when communication with Digital Twin repository layer encounters issues."""
    pass

class QualityMetricError(IntelligenceError):
    """Raised when state quality or readiness metrics calculation fails."""
    pass

class ConfigurationError(IntelligenceError):
    """Raised when invalid engine or module configuration is provided."""
    pass
