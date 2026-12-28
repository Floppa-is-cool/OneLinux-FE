"""Preserve ownership of the guest account in the rebuilt EROFS image."""
import sys
import tarfile

with tarfile.open(fileobj=sys.stdin.buffer, mode='r|') as src, tarfile.open(
    fileobj=sys.stdout.buffer, mode='w|', format=tarfile.GNU_FORMAT
) as dest:
    for member in src:
        path = member.name.removeprefix('./')
        if path == 'home/pantheon' or path.startswith('home/pantheon/'):
            member.uid = member.gid = 12000
        dest.addfile(member, src.extractfile(member) if member.isfile() else None)
