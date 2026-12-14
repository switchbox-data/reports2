"""Files only the browser can fetch reach this machine through a synced Drive folder.

Some sites block the server (Cloudflare on the Maryland PSC DMS, PURA) but open in the user's Chrome, where Claude in
Chrome can download them. Chrome runs on the user's laptop, so its downloads go to the shared-drive folder
``Switchbox Public Sources/sources_inbox`` (each person sets Chrome's download location to their local Google Drive
copy of it, once). Drive for Desktop syncs the file; :func:`pull` waits for it, downloads it into a local inbox folder,
checks the md5, and moves it out of ``sources_inbox`` (to the Drive trash), so the folder stays empty between runs.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from pathlib import Path

from lib.data import gdrive
from lib.sources import env

# Switchbox Public Sources/sources_inbox on the shared drive; override with SOURCES_BROWSER_INBOX_FOLDER_ID.
DEFAULT_FOLDER_ID = "1Nl5c1E3KCI2PypUG7iUovGmi_BF9JMoZ"

SETUP_HELP = """\
The file never reached Drive's sources_inbox folder. Either Claude in Chrome did not download it, or Chrome is not
set up to save downloads there. One-time setup on the laptop that runs Chrome:
  1. Install Google Drive for Desktop, signed in with your switch.box account, and make sure it is syncing.
  2. In Chrome, open chrome://settings/downloads. Under Location click Change... and choose
     Google Drive > Shared drives > Switchbox Public Sources > sources_inbox.
  3. Turn off "Ask where to save each file before downloading".
Then download the file again from Chrome."""


class NotArrived(RuntimeError):
    """The file did not appear in ``sources_inbox`` before the timeout."""


def folder_id() -> str:
    return env.get("SOURCES_BROWSER_INBOX_FOLDER_ID") or DEFAULT_FOLDER_ID


def match(files: list[gdrive.DriveFile], name: str) -> gdrive.DriveFile | None:
    """The newest file called ``name``, or the renamed copy Chrome makes when one already exists (``a (1).pdf``)."""
    stem, suffix = Path(name).stem, Path(name).suffix
    renamed = re.compile(rf"{re.escape(stem)} \(\d+\){re.escape(suffix)}")
    hits = [f for f in files if f.name == name or renamed.fullmatch(f.name)]
    return hits[-1] if hits else None


def pull(
    name: str,
    dest_dir: str | Path,
    *,
    timeout: float = 180,
    poll: float = 5,
    keep: bool = False,
    sleep: Callable[[float], None] = time.sleep,
) -> Path:
    """Wait for ``name`` in ``sources_inbox``, save it as ``dest_dir/name`` and remove it from Drive.

    Raises :class:`NotArrived` (with the setup steps) when it does not show up within ``timeout`` seconds.
    """
    folder = folder_id()
    waited = 0.0
    while True:
        found = match(gdrive.list_folder(folder), name)
        if found is not None and found.md5:
            break
        if waited >= timeout:
            raise NotArrived(f"{name} is not in sources_inbox after {timeout:.0f} s.\n\n{SETUP_HELP}")
        sleep(poll)
        waited += poll
    out = Path(dest_dir).expanduser() / name
    gdrive.download(found.id, out)
    if gdrive.file_md5(out) != found.md5:
        out.unlink()
        raise RuntimeError(f"{name}: the download does not match Drive's md5; nothing was moved. Run it again.")
    if not keep:
        gdrive.trash_file(found.id)
    return out
