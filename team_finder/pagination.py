from django.core.paginator import Paginator

from .constants import PAGINATION_PAGE_SIZE


def paginate_queryset(request, queryset):
    paginator = Paginator(queryset, PAGINATION_PAGE_SIZE)
    return paginator.get_page(request.GET.get("page"))
