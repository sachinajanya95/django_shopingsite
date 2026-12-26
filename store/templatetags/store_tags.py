from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


def _format_indian_int(num_str):
    if len(num_str) <= 3:
        return num_str
    last_three = num_str[-3:]
    rest = num_str[:-3]
    groups = []
    while len(rest) > 2:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.insert(0, rest)
    return ','.join(groups + [last_three])


@register.filter
def inr(value):
    """Format a numeric amount as INR with Indian comma grouping (e.g., 1,29,999)."""
    if value is None or value == '':
        return '₹ 0'
    try:
        dec = Decimal(str(value)).quantize(Decimal('0.01'))
    except (InvalidOperation, ValueError, TypeError):
        return f'₹ {value}'

    sign = '-' if dec < 0 else ''
    dec = abs(dec)
    int_part, frac_part = f'{dec:.2f}'.split('.')
    formatted_int = _format_indian_int(int_part)
    if frac_part == '00':
        return f'{sign}₹ {formatted_int}'
    return f'{sign}₹ {formatted_int}.{frac_part}'


@register.filter
def category_icon(name):
    """Map a category name to a Bootstrap Icon class."""
    text = (name or '').lower()
    mapping = [
        (('phone', 'mobile', 'smartphone', 'iphone'), 'bi-phone'),
        (('laptop', 'computer', 'pc', 'macbook'), 'bi-laptop'),
        (('audio', 'headphone', 'earbud', 'speaker', 'sound'), 'bi-headphones'),
        (('watch', 'wearable', 'fitness'), 'bi-smartwatch'),
        (('camera', 'photo', 'video'), 'bi-camera'),
        (('gaming', 'console', 'game'), 'bi-controller'),
        (('home', 'living', 'lamp', 'light', 'kitchen', 'furniture'), 'bi-lamp'),
        (('fashion', 'cloth', 'apparel', 'shoe', 'wear'), 'bi-bag'),
        (('book', 'read'), 'bi-book'),
        (('accessor', 'charger', 'cable', 'case'), 'bi-usb-plug'),
        (('electronic', 'gadget', 'tech'), 'bi-cpu'),
    ]
    for keywords, icon in mapping:
        if any(word in text for word in keywords):
            return icon
    return 'bi-box-seam'


@register.filter
def status_badge(status):
    """Map an order status to a Bootstrap badge color suffix."""
    return {
        'pending': 'warning',
        'confirmed': 'dark',
        'shipped': 'secondary',
        'delivered': 'success',
        'cancelled': 'danger',
    }.get((status or '').lower(), 'secondary')
