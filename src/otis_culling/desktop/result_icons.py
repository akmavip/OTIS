"""Approved Studio result vectors, available in source and frozen builds."""

RESULT_ICON_SIZE = 20
CORNER_RESULT_ICON_SIZE = 36

RESULT_SVG = {
    "KEEP": (
        b'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">'
        b'<circle cx="18" cy="18" r="17" fill="#8CD9B2" stroke="#11151B" stroke-width="2"/>'
        b'<path d="M10.5 18.5 15.5 23.5 25.5 12.5" fill="none" stroke="#13231C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        b'</svg>'
    ),
    "REVIEW": (
        b'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">'
        b'<circle cx="18" cy="18" r="17" fill="#EAC589" stroke="#11151B" stroke-width="2"/>'
        b'<path d="M18 10v10" fill="none" stroke="#2C2414" stroke-width="3" stroke-linecap="round"/>'
        b'<circle cx="18" cy="25.5" r="1.7" fill="#2C2414"/>'
        b'</svg>'
    ),
    "REJECT": (
        b'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">'
        b'<circle cx="18" cy="18" r="17" fill="#F09D9D" stroke="#11151B" stroke-width="2"/>'
        b'<path d="M11.5 11.5 24.5 24.5M24.5 11.5 11.5 24.5" fill="none" stroke="#35191D" stroke-width="3" stroke-linecap="round"/>'
        b'</svg>'
    ),
    "RESERVE": (
        b'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">'
        b'<circle cx="18" cy="18" r="17" fill="#A8C7FF" stroke="#11151B" stroke-width="2"/>'
        b'<path d="m18 8.5 9.5 9.5-9.5 9.5-9.5-9.5 9.5-9.5Z" fill="none" stroke="#152236" stroke-width="2.5" stroke-linejoin="round"/>'
        b'<path d="M18 14v8M14 18h8" fill="none" stroke="#152236" stroke-width="2.5" stroke-linecap="round"/>'
        b'</svg>'
    ),
}


def corner_result_state(*, reserve: bool, review: bool, outcome: bool | None) -> str | None:
    """Return the visible result badge without consulting presentation toggles."""
    if reserve:
        return "RESERVE"
    if review:
        return "REVIEW"
    if outcome is True:
        return "KEEP"
    if outcome is False:
        return "REJECT"
    return None
