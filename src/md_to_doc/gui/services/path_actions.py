import os


class PathActions:
    def open_directory(self, path: str) -> None:
        os.startfile(path)
