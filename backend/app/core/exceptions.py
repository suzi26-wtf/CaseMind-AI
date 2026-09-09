from fastapi import HTTPException, status


class CaseMindException(Exception):
    """Base exception for all CaseMind AI domain errors."""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class NotFoundException(CaseMindException):
    def __init__(self, resource: str, identifier: str):
        super().__init__(f"{resource} with identifier '{identifier}' was not found.", "NOT_FOUND")


class AuthenticationException(CaseMindException):
    def __init__(self, message: str = "Invalid authentication credentials"):
        super().__init__(message, "AUTHENTICATION_FAILED")


class AuthorizationException(CaseMindException):
    def __init__(self, message: str = "Insufficient security clearance or privileges"):
        super().__init__(message, "FORBIDDEN")


class IntegrityCheckException(CaseMindException):
    """Raised when evidence hash does not match original chain of custody record."""
    def __init__(self, evidence_id: str, expected_hash: str, computed_hash: str):
        super().__init__(
            f"Chain of Custody Violation for Evidence {evidence_id}: Expected SHA-256 {expected_hash}, computed {computed_hash}.",
            "CUSTODY_INTEGRITY_BREACH"
        )


class ForensicsProcessingException(CaseMindException):
    def __init__(self, step: str, details: str):
        super().__init__(f"Forensics processing failed at step '{step}': {details}", "FORENSIC_ERROR")
