"""One Elementary. Request exit from the current user session, never run host commands."""
import fcntl
import os
from pathlib import Path
import stat
import sys

RUNTIME = Path('/run/user/12000')
ICON = '/run/one-elementary/one-ui-home.png'
TITLE = 'Switch to One UI'


def check_session(runtime):
    directory = runtime.lstat()
    if (os.getuid() == 0 or os.geteuid() != os.getuid() or
            not stat.S_ISDIR(directory.st_mode) or directory.st_uid != os.getuid() or
            stat.S_IMODE(directory.st_mode) != 0o700):
        raise PermissionError('A private Pantheon session is required.')
    for key in ('oneos_return', 'stop', 'returned'):
        if os.path.lexists(runtime / key):
            raise RuntimeError('The session is already ending.')
    marker = (runtime / 'desktop-online').lstat()
    if not stat.S_ISREG(marker.st_mode) or marker.st_uid != os.getuid():
        raise RuntimeError('The desktop is not ready.')


def request(runtime, confirm):
    check_session(runtime)
    fd = os.open(runtime, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        # A concurrent click must not open another dialog.
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        if not confirm():
            return False
        check_session(runtime)
        token = os.open('oneos_return', os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                        os.O_NOFOLLOW, 0o600, dir_fd=fd)
        with os.fdopen(token, 'wb') as out:
            out.write(b'app\n')
        return True
    finally:
        os.close(fd)


def main():
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk, GLib
    GLib.set_application_name(TITLE)
    Gtk.Window.set_default_icon_from_file(ICON)

    def confirm():
        d = Gtk.MessageDialog(title=TITLE, message_type=Gtk.MessageType.QUESTION,
                              buttons=Gtk.ButtonsType.NONE, text='Switch to One UI?')
        d.format_secondary_text('Save your work first. This will close the Linux desktop and its apps. Unsaved changes will be lost. Android recovery is experimental.')
        d.add_button('Cancel', Gtk.ResponseType.CANCEL)
        go = d.add_button(TITLE, Gtk.ResponseType.OK)
        go.get_style_context().add_class('suggested-action')
        d.set_default_response(Gtk.ResponseType.CANCEL)
        d.set_position(Gtk.WindowPosition.CENTER)
        d.present()
        accepted = d.run() == Gtk.ResponseType.OK
        d.destroy()
        return accepted

    try:
        request(RUNTIME, confirm)
    except (OSError, RuntimeError) as err:
        d = Gtk.MessageDialog(title=TITLE, message_type=Gtk.MessageType.ERROR,
                              buttons=Gtk.ButtonsType.CLOSE, text='Could not request a return')
        d.format_secondary_text(str(err))
        d.run()
        d.destroy()
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
