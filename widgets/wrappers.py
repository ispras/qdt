__all__ = [
    "dropword"
      , "dropwords"
  , "view_frame"
]


from common import (
    attrof,
    kw_extract,
)

from .gui_frame import (
    GUIFrame,
)
from .scrollframe import (
    add_scrollbars_native,
)


def dropword(s, w):
    i = s.index(w)
    return s[:i] + s[i+len(w):]


def dropwords(s, *ws):
    for w in sorted(ws, reversed = True):
        s = dropword(s, w)
    return s


def view_frame(vclass, typename = None, attrs = None):
    if typename is None:
        typename = vclass.__name__ + "Frame"

    def __init__(self, *a, **kw):
        sizegrip = kw.pop("sizegrip", False)
        grtkw = kw_extract(kw, vclass)
        super(type(self), self).__init__(*a, **kw)
        self._tv = tv = vclass(self, **grtkw)
        add_scrollbars_native(self, tv, 0, 0,
            sizegrip = sizegrip,
            insert_weight = 1,
        )

    ns = dict(
        __init__ = __init__,
    )
    for a in attrs:
        ns[a] = attrof("_tv")

    return type(typename, (GUIFrame, object), ns)
