from helper.page_state import PageState


def responsive_width(desired: float, margin: int = 32) -> float:
    page = PageState.page
    viewport_width = getattr(page, "width", None)
    if not isinstance(viewport_width, (int, float)):
        return desired
    viewport_width = float(viewport_width)
    if viewport_width <= 0:
        return desired
    available_width = max(0.0, viewport_width - margin)
    return min(float(desired), available_width)


def responsive_height(desired: float, margin: int = 96) -> float:
    page = PageState.page
    viewport_height = getattr(page, "height", None)
    if not isinstance(viewport_height, (int, float)):
        return desired
    viewport_height = float(viewport_height)
    if viewport_height <= 0:
        return desired
    available_height = max(0.0, viewport_height - margin)
    return min(float(desired), available_height)


def is_mobile_width() -> bool:
    page = PageState.page
    viewport_width = getattr(page, "width", None)
    if viewport_width is None:
        return False
    if not isinstance(viewport_width, (int, float)):
        return False
    return float(viewport_width) < 700
