"""Legacy welcome-route recovery copy."""

from elnox_constants import profile_cli_selector

FREE_TIER_RATE_LIMIT_CARD = (
    "You've used up the free allowance for chatting without an account. "
    "Connect a different provider.")


def free_tier_provider_door() -> str:
    """`/model` only switches between providers already connected; `elnox model` connects a new
    one, pinned to the failing profile so setup in another terminal unblocks THIS chat."""
    return f"To use a different provider: run `elnox {profile_cli_selector()}model`."


def free_tier_rate_limit_chat() -> str:
    return f"{FREE_TIER_RATE_LIMIT_CARD} {free_tier_provider_door()}"
