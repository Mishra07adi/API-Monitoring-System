from django.conf import settings


def flags(request):
    return {'DEBUG_ASSETS': settings.DEBUG, 'ALLOW_REGISTRATION': settings.ALLOW_REGISTRATION}
