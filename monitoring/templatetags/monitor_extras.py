from django import template

register = template.Library()


@register.filter
def duration(td):
    secs = int(td.total_seconds())
    d, rem = divmod(secs, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    parts = [f'{d}d' if d else '', f'{h}h' if h else '', f'{m}m' if m else '', f'{s}s' if (s or not secs) or not (d or h or m) else '']
    return ' '.join(p for p in parts if p) or '0s'
