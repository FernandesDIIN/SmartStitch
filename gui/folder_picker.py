"""Use native Windows Explorer dialogs and share the last browse location."""
import os

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFileDialog


def browse_folder(parent, title, fallback=None, *, siblings=False):
    prefs = QSettings('SmartStitch', 'SmartStitchSafeCuts')
    remembered = prefs.value('folders/last_location', '', type=str)
    start = next((p for p in (remembered, fallback, os.path.expanduser('~'))
                  if p and os.path.isdir(p)), os.path.expanduser('~'))
    # The native dialog provides the Explorer navigation pane, drives,
    # Quick Access, address bar, and keyboard navigation.
    path = QFileDialog.getExistingDirectory(parent, title, start,
                                            QFileDialog.Option.ShowDirsOnly)
    if not path:
        return ''
    path = os.path.normpath(path)
    prefs.setValue('folders/last_location', os.path.dirname(path) if siblings else path)
    return path
