__all__ = [
    "GitSearchTree"
      , "GitSearchFrame"
          , "GitSearchToplevel"
]


from .auto_var_treeview import (
    AutoVarTreeview,
)
from .gui_toplevel import (
    GUIToplevel,
)
from .tk_after import (
    tk_delayed,
)
from .wrappers import (
    view_frame,
)

from common import (
    attrof,
    bidict,
    dismiss,
    E_GIT_DISCARD_FOUND,
    E_GIT_FOUND,
    GitSearchRequest,
    GitSearchResult,
    kw_extract,
    listen,
    mlget as _,
    ready,
)

from six.moves.tkinter import (
    BOTH,
    END,
)


_EMPTY = ()

class GitSearchTree(AutoVarTreeview):

    def __init__(self, master,
        repo = None,
        sha_width = 8,
        git_search_runtime = None,
        **kw
    ):
        super(GitSearchTree, self).__init__(master,
            **kw
        )

        self._no_pretty_name = _("[no pretty name]")

        self.bind("<<TreeviewSelect>>", self._on_tv_select,  "+")

        if repo is not None:
            self.repo = repo
        self.sha_width = sha_width
        if git_search_runtime is not None:
            self.git_search_runtime = git_search_runtime

    def _on_tv_select(self, __):
        try:
            iid = self.selection()[0]
        except IndexError:
            return
        o = self._iid2obj[iid]
        if isinstance(o, GitSearchRequest):
            self.event_generate("<<GitSearchRequestTreeSelect>>")
        elif isinstance(o, GitSearchResult):
            self.event_generate("<<GitSearchResultTreeSelect>>")

    @property
    def selected_result(self):
        try:
            iid = self.selection()[0]
        except IndexError:
            return
        o = self._iid2obj[iid]
        if isinstance(o, GitSearchResult):
            return o

    @property
    def selected_sha(self):
        r = self.selected_result
        if r is not None:
            return r.commit.hexsha

    @property
    def selected_request(self):
        try:
            iid = self.selection()[0]
        except IndexError:
            return
        o = self._iid2obj[iid]
        if isinstance(o, GitSearchRequest):
            return o

    @ready
    def _tree_content(self, ready):
        if not ready:
            dismiss(self._on_git_found)
            dismiss(self._on_git_discard_found)
            c = self.get_children("")
            if c:
                self.delete(*c)
            del self._iid2obj
            del self._obj2iid
            return

        self._iid2obj = iid2obj = bidict()
        self._obj2iid = iid2obj.mirror

        rt = self._git_search_runtime
        req2co = rt.req2co
        req2ress = rt.req2ress

        npn = self._no_pretty_name
        sha_width = self._sha_width

        insert = self.insert
        for req in req2co:
            iid = insert("", END,
                text = getattr(req, "pretty", npn) or npn,
                open = True,
            )
            iid2obj[iid] = req
            for res in req2ress.get(req, _EMPTY):
                riid = insert(iid, END,
                    text = res.commit.hexsha[:sha_width]
                )
                iid2obj[riid] = res

        listen(rt, E_GIT_FOUND, self._on_git_found)
        listen(rt, E_GIT_DISCARD_FOUND, self._on_git_discard_found)

        self._do_adjust_widths = 100

    git_search_runtime = _tree_content.bit()
    repo = _tree_content.bit()
    sha_width = _tree_content.bit()

    @tk_delayed
    def _do_adjust_widths(self):
        self.adjust_widths(hidden = True)

    def _on_git_found(self, result):
        req = result.req
        try:
            iid = self._obj2iid[req]
        except KeyError:
            npn = self._no_pretty_name
            iid = self.insert("", END,
                text = getattr(req, "pretty", npn) or npn,
                open = True,
            )
            self._iid2obj[iid] = req
        riid = self.insert(iid, END,
            text = result.commit.hexsha[:self.sha_width]
        )
        self._iid2obj[riid] = result

    def _on_git_discard_found(self, result):
        riid = self._obj2iid.pop(result)
        self.delete(riid)
        req = result.req
        if req not in self._git_search_runtime.req2co:
            iid = self._obj2iid.get(req)
            if not self.get_children(iid):
                del self._obj2iid[req]
                self.delete(iid)

_ATTRS = [
    "repo",
    "git_search_runtime",
    "sha_width",
    "selected_sha",
    "selected_result",
    "selected_request",
]

GitSearchFrame = view_frame(GitSearchTree, "GitSearchFrame",
    attrs = _ATTRS,
)

class GitSearchToplevel(GUIToplevel):

    def __init__(self, *a, **kw):
        grfkw = kw_extract(kw, GitSearchTree, "sizegrip")
        kw.setdefault("title", _("Git Search Results"))
        super(type(self), self).__init__(*a, **kw)
        self._f = f = GitSearchFrame(self, **grfkw)
        f.pack(fill = BOTH, expand = True)

    repo = attrof("_f")
    git_search_runtime = attrof("_f")
    sha_width = attrof("_f")
    selected_sha = attrof("_f")
    selected_result = attrof("_f")
    selected_request = attrof("_f")

