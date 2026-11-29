from jadaun.autowire import autowire

from .base import *

if DEBUG:
    from .dev import *
else:
    from .prod import *

autowire(globals())
# jadaun is used for app discovery only; routing is defined in config/urls.py.
JADAUN_BUILDER = None
