"""TAFFISH-owned GUI lifetime utilities; group identity checks adapted from taf-cytoscape (Apache-2.0)."""
import os
from pathlib import Path
import secrets
import signal
import stat
import subprocess
import sys
import time

def directory_identity(info):
    return info.st_dev, info.st_ino


def directory_fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_uid, info.st_gid,
            stat.S_IMODE(info.st_mode), info.st_ctime_ns)


def open_directory(path):
    """Open an absolute directory chain without following any symlink."""
    path = Path(path)
    if not path.is_absolute():
        raise RuntimeError('directory must be absolute')
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        for part in path.parts[1:]:
            next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                              dir_fd=fd)
            previous_fd = fd
            fd = next_fd
            os.close(previous_fd)
        return fd
    except BaseException:
        os.close(fd)
        raise


class DiscardOutput:
    """Avoid failed stream finalization overriding the intended exit status."""
    def write(self, text):
        return len(text)

    def flush(self):
        pass


def emit(message):
    output = sys.stderr if isinstance(sys.stdout, DiscardOutput) else sys.stdout
    try:
        print(message, file=output, flush=True)
    except (OSError, ValueError):
        # Unavailable output (closed pipe, full disk or I/O failure) must never
        # interrupt child cleanup or replace the session's signal exit status.
        sys.stdout = DiscardOutput()
        if output is sys.stderr:
            sys.stderr = DiscardOutput()
            return
        try:
            print(message, file=sys.stderr, flush=True)
        except (OSError, ValueError):
            sys.stderr = DiscardOutput()



class Files:
    """Pin the private session and every mutable top-level entry. Never traverse a replacement parent."""
    def __init__(self, parent):
        self.parent = Path(parent).absolute() if parent else Path('/tmp')
        if '..' in self.parent.parts:
            raise ValueError('use a log parent without .. or symlinks')
        # Create missing parents relative to verified directory descriptors.
        self.pfd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
        self.fd = None
        self.dirs = {}
        self.files = {}
        self.removed = False
        try:
            for n in self.parent.parts[1:]:
                try: fd=os.open(n,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=self.pfd)
                except FileNotFoundError:
                    os.mkdir(n,0o700,dir_fd=self.pfd)
                    fd=os.open(n,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=self.pfd)
                os.close(self.pfd); self.pfd=fd
            self.parent_id=directory_identity(os.fstat(self.pfd))
            self.name='bandage-ng-gui-'+secrets.token_hex(12)
            self.path=self.parent/self.name
            os.mkdir(self.name,0o700,dir_fd=self.pfd)
            self.fd=os.open(self.name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=self.pfd)
            self.identity=directory_identity(os.fstat(self.fd))
            self.guard()
        except BaseException:
            self.close()
            raise

    def guard(self):
        probe=open_directory(self.parent)
        try:
            if directory_identity(os.fstat(probe)) != self.parent_id: raise RuntimeError('session parent changed; retained')
        finally: os.close(probe)
        current=os.stat(self.name,dir_fd=self.pfd,follow_symlinks=False)
        if not stat.S_ISDIR(current.st_mode) or directory_identity(current)!=self.identity:
            raise RuntimeError('session directory changed; retained')

    def mkdir(self,n):
        self.guard()
        os.mkdir(n,0o700,dir_fd=self.fd)
        fd=os.open(n,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=self.fd)
        self.dirs[n]=(fd,directory_identity(os.fstat(fd)))
        return self.path/n

    def new(self,n):
        self.guard()
        fd=os.open(n,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=self.fd)
        self.files[n]=directory_identity(os.fstat(fd))
        return fd

    def file(self,n,flags):
        self.guard()
        fd=os.open(n,flags|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=self.fd)
        s=os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or directory_identity(s)!=self.files.get(n):
            os.close(fd);raise RuntimeError('session file changed; retained: '+n)
        return fd

    def write(self,n,text):
        fd=self.file(n,os.O_WRONLY) if n in self.files else self.new(n)
        with os.fdopen(fd,'w') as f:
            f.truncate(0);f.write(text)

    def tail(self,n):
        with os.fdopen(self.file(n,os.O_RDONLY),'rb') as f:
            f.seek(max(0,os.fstat(f.fileno()).st_size-16384))
            return '\n'.join(f.read(16384).decode(errors='replace').splitlines()[-10:])

    def unlink(self,n):
        if n not in self.files:return
        self.guard()
        s=os.stat(n,dir_fd=self.fd,follow_symlinks=False)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or directory_identity(s)!=self.files[n]:
            raise RuntimeError('session file changed; retained: '+n)
        os.unlink(n,dir_fd=self.fd);del self.files[n]

    @staticmethod
    def empty(fd):
        # A new open description avoids stale enumeration offsets on tmpfs.
        scan=os.open('.',os.O_RDONLY|os.O_DIRECTORY,dir_fd=fd)
        try:names=os.listdir(scan)
        finally:os.close(scan)
        for n in names:
            s=os.stat(n,dir_fd=fd,follow_symlinks=False)
            if stat.S_ISDIR(s.st_mode):
                child=os.open(n,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
                try:
                    if directory_identity(os.fstat(child))!=directory_identity(s) or s.st_dev!=os.fstat(fd).st_dev:
                        raise RuntimeError('unknown nested directory; retained')
                    Files.empty(child)
                finally:os.close(child)
            current=os.stat(n,dir_fd=fd,follow_symlinks=False)
            if (current.st_mode,current.st_dev,current.st_ino)!=(s.st_mode,s.st_dev,s.st_ino):
                raise RuntimeError('nested entry changed; retained: '+n)
            (os.rmdir if stat.S_ISDIR(s.st_mode) else os.unlink)(n,dir_fd=fd)

    def finish(self,persistent):
        if self.removed:return
        self.guard()
        def verify_dir(n):
            fd,identity=self.dirs[n]
            s=os.stat(n,dir_fd=self.fd,follow_symlinks=False)
            if not stat.S_ISDIR(s.st_mode) or directory_identity(s)!=identity or directory_identity(os.fstat(fd))!=identity:
                raise RuntimeError('session child changed; retained: '+n)
        # Validate the complete top-level inventory before starting any removal.
        scan=os.open('.',os.O_RDONLY|os.O_DIRECTORY,dir_fd=self.fd)
        try: names=set(os.listdir(scan))
        finally: os.close(scan)
        if names!=set(self.dirs)|set(self.files): raise RuntimeError('unknown or missing session entry; retained')
        for n in self.dirs:verify_dir(n)
        for n in self.files:os.close(self.file(n,os.O_RDONLY))
        for n in list(self.dirs):
            self.guard();verify_dir(n);fd,_=self.dirs[n];self.empty(fd)
            self.guard();verify_dir(n);os.rmdir(n,dir_fd=self.fd);del self.dirs[n];os.close(fd)
        if not persistent:
            for n in list(self.files):self.unlink(n)
            self.guard();os.rmdir(self.name,dir_fd=self.pfd)
        self.removed=True

    def close(self):
        errors=[]
        for fd in [*(x[0] for x in self.dirs.values()),self.fd,self.pfd]:
            if fd is not None:
                try:os.close(fd)
                except OSError as e:errors.append(str(e))
        self.dirs={};self.fd=self.pfd=None
        if errors:raise RuntimeError('directory handle cleanup failed: '+'; '.join(errors))


def stop_groups(self, failed):
    """Verify generations and group membership, then TERM/KILL and reap every owned child."""
    def owned_group(child):
        generation = self.generations.get(child.pid)
        if child.pid <= 1:
            return False
        # A known process generation or an inherited private HOME proves
        # ownership even when the original group leader has already exited.
        owned = False
        unreadable = False
        try:
            processes = list(Path('/proc').iterdir())
        except OSError as error:
            failed(f'cannot inspect process groups: {error}')
            return False
        for proc in processes:
            if not proc.name.isdigit():
                continue
            member = False
            try:
                fields = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
                if fields[0] == 'Z' or int(fields[2]) != child.pid or int(fields[3]) != child.pid:
                    continue
                member = True
                if generation is None:
                    failed(f'process group {child.pid} has no recorded generation; not signalled')
                    return False
                if int(proc.name) == child.pid and fields[19] == generation:
                    owned = True
                    continue
                try:
                    inherited = ('HOME=' + self.env['HOME']).encode() in (proc / 'environ').read_bytes().split(b'\0')
                except (FileNotFoundError, ProcessLookupError):
                    continue
                except PermissionError:
                    # Linux can deny environ while a process is exiting.
                    # Only absence or a same-generation zombie proves that
                    # this observed member no longer needs a signal.
                    exited = False
                    for attempt in range(3):
                        try:
                            latest = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
                        except (FileNotFoundError, ProcessLookupError):
                            exited = True
                            break
                        if (latest[19], latest[2], latest[3]) != (fields[19], fields[2], fields[3]):
                            break
                        if latest[0] == 'Z':
                            exited = True
                            break
                        if attempt < 2:
                            time.sleep(0.02)
                    if exited:
                        continue
                    raise
                if int(fields[19]) >= int(generation) and inherited:
                    owned = True
                else:
                    failed(f'process group {child.pid} contains an unverified member {proc.name}; not signalled')
                    return False
            except (FileNotFoundError, ProcessLookupError):
                continue
            except (OSError, ValueError, IndexError) as error:
                # An unrelated process may be unreadable. A live direct
                # child is checked below; never infer ownership from that.
                if member or int(proc.name) == child.pid:
                    failed(f'cannot verify child {child.pid} identity at {proc}: {type(error).__name__}: {error}')
                    return False
                unreadable = True
        if unreadable and not owned:
            # A hidden member must not be mistaken for an absent group.
            # Signal 0 only probes existence; it never terminates a process.
            try:
                os.killpg(child.pid, 0)
            except ProcessLookupError:
                pass
            except OSError as error:
                failed(f'cannot verify process group {child.pid} is absent: {error}')
            else:
                failed(f'cannot verify process group {child.pid} is absent; unreadable process identity')
        return owned

    def stop_group(child, sig):
        try:
            if owned_group(child):
                os.killpg(child.pid, sig)
            # An exiting process can have no live /proc member before
            # waitpid reports its status. Do not signal unverified groups;
            # the bounded wait and final group check below still fail if
            # a child or descendant remains alive.
        except ProcessLookupError:
            pass  # The verified group exited between inspection and signal.
        except OSError as error:
            failed(f'signal {sig} to group {child.pid}: {error}')

    for child in reversed(list(self.children.values())):
        stop_group(child, signal.SIGTERM)
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline and any(c.poll() is None for c in self.children.values()):
        time.sleep(0.05)
    for child in self.children.values():
        stop_group(child, signal.SIGKILL)
        try:
            child.wait(timeout=2)
        except subprocess.TimeoutExpired:
            failed(f'child {child.pid} did not stop within timeout')
        except OSError as error:
            failed(f'wait for child {child.pid}: {error}')
        # wait() reaps only the direct child, not its surviving descendants.
        deadline = time.monotonic() + 2
        while owned_group(child):
            if time.monotonic() >= deadline:
                failed(f'process group {child.pid} did not stop within timeout')
                break
            time.sleep(0.05)
