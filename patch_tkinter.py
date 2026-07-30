import tkinter as tk

# Prevent multiple applications of the patch
if not getattr(tk.Misc, "_after_patched", False):
    orig_after = tk.Misc.after
    orig_after_cancel = tk.Misc.after_cancel
    orig_destroy = tk.Misc.destroy

    def patched_after(self, ms, func=None, *args):
        if func is None or not callable(func):
            return orig_after(self, ms, func, *args)

        after_id_container = []

        def wrapper(*w_args, **w_kwargs):
            # Remove the ID from pending since it's now executing
            if after_id_container:
                aid = after_id_container[0]
                if hasattr(self, '_pending_after_ids'):
                    self._pending_after_ids.discard(aid)
            # Only execute if the widget still exists
            try:
                exists = self.winfo_exists()
            except Exception:
                exists = False
            if exists:
                return func(*w_args, **w_kwargs)

        after_id = orig_after(self, ms, wrapper, *args)
        after_id_container.append(after_id)

        if not hasattr(self, '_pending_after_ids'):
            self._pending_after_ids = set()
        self._pending_after_ids.add(after_id)
        return after_id

    def patched_after_cancel(self, id):
        if id is None:
            return
        if hasattr(self, '_pending_after_ids') and id in self._pending_after_ids:
            self._pending_after_ids.discard(id)
        try:
            orig_after_cancel(self, id)
        except Exception:
            pass

    def patched_destroy(self):
        if hasattr(self, '_pending_after_ids'):
            for after_id in list(self._pending_after_ids):
                try:
                    orig_after_cancel(self, after_id)
                except Exception:
                    pass
            self._pending_after_ids.clear()
        orig_destroy(self)

    tk.Misc.after = patched_after
    tk.Misc.after_cancel = patched_after_cancel
    tk.Misc.destroy = patched_destroy
    tk.Misc._after_patched = True
