"""Delay history entries until typing pauses."""

HISTORY_IDLE_DELAY_MS = 500


class DebouncedHistory:
    """Hold one pending history entry for a converter frame."""

    def __init__(self, frame, state):
        self.frame = frame
        self.state = state
        self._after_id = None
        self._pending = None
        if state is None:
            return
        root = frame.winfo_toplevel()
        # The window flushes these on close and cancels them on Clear History.
        for name, callback in (("_pending_history_flushers", self.flush),
                               ("_pending_history_cancelers", self.cancel)):
            if not hasattr(root, name):
                setattr(root, name, [])
            getattr(root, name).append(callback)
        frame.bind("<Destroy>", lambda event: self._destroyed(root, event), add="+")

    def schedule(self, entry, source, now=False):
        if self.state is None:
            return
        self.cancel()
        self._pending = (entry, source)
        if now:
            self.flush()
        else:
            self._after_id = self.frame.after(HISTORY_IDLE_DELAY_MS, self.flush)

    def cancel(self):
        if self._after_id is not None:
            self.frame.after_cancel(self._after_id)
            self._after_id = None
        self._pending = None

    def flush(self):
        pending = self._pending
        self.cancel()
        if pending is None:
            return
        self.state.add_history(*pending)
        if hasattr(self.state, "update_history_display"):
            self.state.update_history_display()

    def _destroyed(self, root, event):
        if event.widget is not self.frame:
            return
        self.cancel()
        for name, callback in (("_pending_history_flushers", self.flush),
                               ("_pending_history_cancelers", self.cancel)):
            if callback in getattr(root, name, []):
                getattr(root, name).remove(callback)
