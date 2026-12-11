"""Onboarding readiness for configured providers."""


def inference_available() -> bool:
    """Whether an existing model route can carry the first chat."""
    from elnox_cli.auth import resolve_provider
    from elnox_cli.auth_constants import AuthError

    try:
        resolve_provider("auto")
    except AuthError:  # no_provider_configured
        return False
    return True
