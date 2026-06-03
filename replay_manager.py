"""Records (array, color_array) snapshots during sorting for later replay."""


class ReplayManager:
    """Lightweight frame recorder."""

    def __init__(self):
        self.frames: list[tuple[list, list]] = []
        self.recording = False

    def start(self):
        self.frames = []
        self.recording = True

    def record(self, array, color_array):
        if self.recording:
            self.frames.append((list(array), list(color_array)))

    def stop(self):
        self.recording = False

    @property
    def has_frames(self):
        return bool(self.frames)

    def __len__(self):
        return len(self.frames)
