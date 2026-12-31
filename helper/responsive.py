from helper.page_state import PageState


def responsive_width(desired: float, margin: int = 32) -> float:
    page = PageState.page
    viewport_width = getattr(page, "width", None)
    if viewport_width is None:
        return desired
    try:
        viewport_width = float(viewport_width)
    except (TypeError, ValueError):
        return desired
    if viewport_width <= 0:
        return desired
    return max(280.0, min(float(desired), viewport_width - margin))


def responsive_height(desired: float, margin: int = 96) -> float:
    page = PageState.page
    viewport_height = getattr(page, "height", None)
    if viewport_height is None:
        return desired
    try:
        viewport_height = float(viewport_height)
    except (TypeError, ValueError):
        return desired
    if viewport_height <= 0:
        return desired
    return max(240.0, min(float(desired), viewport_height - margin))


def is_mobile_width() -> bool:
    page = PageState.page
    viewport_width = getattr(page, "width", None)
    if viewport_width is None:
        return False
    try:
        return float(viewport_width) < 700
    except (TypeError, ValueError):
        return False
