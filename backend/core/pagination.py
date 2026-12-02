from __future__ import annotations

from rest_framework.pagination import PageNumberPagination


class StandardPageNumberPagination(PageNumberPagination):
    """Standard dashboard page-number pagination (`25` default, `100` max)."""

    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100
