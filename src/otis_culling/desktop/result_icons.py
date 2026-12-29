"""Approved Studio result vectors, available in source and frozen builds."""

RESULT_ICON_SIZE = 20

RESULT_SVG = {
    "KEEP": (
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
        b'<circle cx="8" cy="8" r="6" fill="none" stroke="#82c7a2" stroke-width="1.7"/>'
        b'<path d="m5 8 2 2 4-4" fill="none" stroke="#82c7a2" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        b'</svg>'
    ),
    "REVIEW": (
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
        b'<circle cx="8" cy="8" r="6" fill="none" stroke="#d4b36f" stroke-width="1.7"/>'
        b'<path d="M8 4.6v3.7" stroke="#d4b36f" stroke-width="1.7" stroke-linecap="round"/>'
        b'<circle cx="8" cy="11.3" r=".8" fill="#d4b36f"/>'
        b'</svg>'
    ),
    "REJECT": (
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
        b'<circle cx="8" cy="8" r="6" fill="none" stroke="#d98282" stroke-width="1.7"/>'
        b'<path d="m5.8 5.8 4.4 4.4m0-4.4-4.4 4.4" stroke="#d98282" stroke-width="1.7" stroke-linecap="round"/>'
        b'</svg>'
    ),
    "RESERVE": (
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
        b'<circle cx="8" cy="8" r="6" fill="none" stroke="#86aeda" stroke-width="1.7"/>'
        b'<path d="M6 4.8h4v6.4l-2-1.3-2 1.3Z" fill="none" stroke="#86aeda" stroke-width="1.7" stroke-linejoin="round"/>'
        b'</svg>'
    ),
}
