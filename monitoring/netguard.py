"""Block probes to internal addresses (SSRF protection) when ALLOW_PRIVATE_TARGETS is off."""
import ipaddress
import socket
from urllib.parse import urlsplit

from django.conf import settings


def blocked_reason(url):
    """Return a reason string if the URL must not be probed, else None."""
    if settings.ALLOW_PRIVATE_TARGETS:
        return None
    parts = urlsplit(url)
    if parts.scheme not in ('http', 'https') or not parts.hostname:
        return 'Only http/https URLs are allowed'
    try:
        infos = socket.getaddrinfo(parts.hostname, parts.port or (443 if parts.scheme == 'https' else 80),
                                   proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        return None  # unresolvable: the request itself will fail with a clear error
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split('%')[0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
                or ip.is_multicast or ip.is_unspecified):
            return f'Target resolves to a non-public address ({ip}); not allowed'
    return None
