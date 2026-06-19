# Linux Basics for DevSecOps

> **Why Linux?** Docker, Kubernetes, CI/CD pipelines, cloud servers, and security tooling all run on Linux. If you're going into DevSecOps, this is your foundation.

---

## The Filesystem Tree

Everything in Linux is a file — even hardware. The whole tree starts at `/` (root).

```
/
├── etc/         → Config files (passwd, shadow, ssh, cron) — attacker gold mine
├── var/log/     → Logs — your forensics home base
├── tmp/         → World-writable temp dir — where malware often lands
├── home/        → User directories — check for SSH backdoors
├── root/        → Root user's home — should be locked down tight
├── bin/ & usr/  → System commands and installed software
└── proc/        → Virtual FS — live kernel & process info (not on disk)
```

> 🔴 **Red flag:** If `/etc/shadow` is world-readable, password hashes are exposed. Always verify with `ls -la /etc/shadow` — it should be `-rw-r----- root shadow`.

---

## Navigation Commands

### `pwd` — Where am I?

```bash
pwd
# Output: /home/analyst
```

Essential when scripts use relative paths — you need to know your starting point.

---

### `ls` — List files

```bash
ls                  # basic list
ls -l               # long format — shows permissions, owner, size
ls -la              # include hidden files (dot files)
ls -lah             # human-readable file sizes
```

> 🔒 **DevSecOps use:** Run `ls -la /home/user/` and `ls -la /tmp/` during an incident. Attackers hide malicious files starting with a `.` (dotfiles).

---

### `cd` — Change directory

```bash
cd /var/log         # jump to an absolute path
cd ~                # go to your home directory
cd ..               # go one level up
cd -                # go back to the previous directory
```

---

### `mkdir` / `touch` / `rm` — Create & delete

```bash
mkdir -p /opt/app/logs    # -p creates parent dirs automatically
touch audit.log           # creates an empty file (or updates timestamp)
rm file.txt               # delete a file
rm -rf /tmp/suspect/      # force-delete a folder recursively
```

> ⚠️ `rm -rf` is **permanent and irreversible** — no recycle bin. Always double-check the path.

---

## File Permissions

Misconfigurations in permissions are one of the top causes of breaches. Master this.

### Reading the permission string

```
-rw-r--r--  1  alice  dev  512  Jun 2  secret.txt
^  ^^^  ^^^  ^^^
│   │    │    └── others: read only
│   │    └─────── group (dev): read only
│   └──────────── owner (alice): read + write
└──────────────── type: - = file, d = directory
```

**Permission bits:**

| Symbol | Meaning | Numeric value |
|--------|---------|---------------|
| `r` | read | 4 |
| `w` | write | 2 |
| `x` | execute | 1 |
| `-` | none | 0 |

Add numbers for each group: `chmod 754` = owner `rwx` (7) + group `r-x` (5) + others `r--` (4)

---

### `chmod` — Change permissions

```bash
chmod 600 secret.key      # rw------- owner only (for SSH keys!)
chmod 755 deploy.sh       # rwxr-xr-x everyone can execute
chmod 644 config.yml      # rw-r--r-- standard config file

# Security audit: find world-writable files (attacker entry points)
find / -perm -002 -type f 2>/dev/null
```

> 🔴 **SSH keys must be 600.** If your key is 777, SSH rejects it — and anyone on the server can steal it.

---

### `chown` — Change ownership

```bash
chown alice:dev report.txt       # set user:group
chown -R www-data /var/www/      # recursive — for web server directories
```

---

## Process Management

Attackers run malicious processes on your servers. Knowing how to spot and kill them is critical.

### `ps` — Inspect processes

```bash
ps aux                          # snapshot of all running processes
ps aux | grep nginx             # find a specific process
ps aux --sort=-%cpu | head      # top CPU consumers
ps aux --sort=-%mem | head      # top memory consumers
```

**Output columns:**

| Column | Meaning |
|--------|---------|
| USER | Who owns the process |
| PID | Process ID |
| %CPU | CPU usage |
| %MEM | Memory usage |
| COMMAND | Full command line |

> 🔴 **Red flags to hunt:** A process running as `root` you don't recognize. An unknown process with no parent (PPID=1). Processes named to look like system daemons (`kworker`, `sshd`) that aren't.

---

### `kill` — Terminate processes

```bash
kill 1234           # SIGTERM — ask process to clean up and exit
kill -9 1234        # SIGKILL — force kill immediately, no cleanup
killall nginx       # kill all processes named nginx
pkill -f "miner"    # match by full command string
```

> Signal 15 (SIGTERM) asks nicely. Signal 9 (SIGKILL) forces. Use -9 when a process ignores SIGTERM.

---

## Log Analysis

Logs tell the story of what happened. Learning to read them fast is the difference between catching an attacker in minutes vs hours.

### `journalctl` — Systemd logs

```bash
journalctl -u nginx                          # logs for nginx service
journalctl -u ssh --since "1 hour ago"       # filter by time
journalctl -f                                # follow live (like tail -f)
journalctl -p err                            # only error-level entries

# Check for SSH brute force attacks
journalctl -u ssh | grep "Failed password"
```

---

### `grep` / `tail` / `awk` — Log hunting

```bash
tail -f /var/log/auth.log                    # live auth events
grep "FAILED" /var/log/auth.log | wc -l      # count failed logins
grep -i "error\|fail\|crit" app.log          # multi-pattern match

# Find IPs with the most failed SSH logins (incident response)
grep "Failed" /var/log/auth.log \
  | awk '{print $11}' \
  | sort | uniq -c | sort -rn | head
```

> 🔒 **Real scenario:** A brute-force attack floods `auth.log` with "Failed password" entries. The `awk` pipeline above extracts attacker IPs so you can block them with `fail2ban` or `iptables`.

---

## Networking Commands

Network visibility is half of security. These commands tell you what's listening and what's connecting.

### `ss` — Open ports & sockets

```bash
ss -tulnp
# -t tcp   -u udp   -l listening   -n no DNS resolve   -p show process

# Example output:
# Proto  Local Address    PID/Process
# tcp    0.0.0.0:22       sshd
# tcp    0.0.0.0:80       nginx
# tcp    0.0.0.0:4444     ???  ← investigate immediately
```

> 🔴 **Unknown process on port 4444?** Classic reverse shell port. This is a potential active breach — investigate with `ps aux | grep <pid>`.

---

### `ip` / `ping` / `curl`

```bash
ip a                              # all interfaces and IP addresses
ip route                          # routing table

ping 8.8.8.8 -c 4                # test connectivity (4 packets only)

curl -I https://example.com       # headers only — reveals server version
curl -v http://internal-api/      # verbose — see full request/response
```

> 🔒 **DevSecOps tip:** `curl -I` on a web server returns the `Server:` header with its version. Attackers fingerprint this. Suppress it in your nginx/apache config (`server_tokens off`).

---

## System Monitoring

Crypto miners, DDoS tools, and runaway containers all leave a trace in resource usage.

### `top` — Live monitoring

```bash
top             # live process view — press M to sort by memory, P for CPU
htop            # friendlier version (install with: apt install htop)
```

> 🔴 **CPU pinned at 100% on an idle server?** Check for crypto miners. They often disguise themselves with names like `kworker` or run under an existing process name.

---

### `df` / `free` — Disk & memory

```bash
df -h           # disk usage, human readable
# Output:
# Filesystem  Size  Used Avail Use%  Mounted on
# /dev/sda1    50G   42G   8G  84%   /

free -m         # memory in megabytes
# Output:
#         total  used  free  available
# Mem:    7982   5120  512   2048
```

> 🔒 **Full disk kills logging.** When `/var/log` fills up, services crash silently and stop generating logs — attackers know this. Set up alerts at 80% disk usage.

---

### `whoami` / `uname`

```bash
whoami          # current user — always know who you're running as
uname -a        # full system info: kernel, hostname, architecture
```

---

## Quick Reference Cheatsheet

| Task | Command |
|------|---------|
| Where am I? | `pwd` |
| List files + permissions | `ls -la` |
| Show open ports | `ss -tulnp` |
| Live CPU/memory | `top` |
| Disk usage | `df -h` |
| All processes | `ps aux` |
| Kill a process | `kill -9 <PID>` |
| Follow live logs | `journalctl -f` |
| Find world-writable files | `find / -perm -002 -type f` |
| Count SSH failures | `grep "Failed" /var/log/auth.log \| wc -l` |
| Who's logged in now | `who` or `w` |
| Last logins | `last` |
| Check file integrity | `md5sum file` or `sha256sum file` |

---

## DevSecOps Security Audit Checklist

Run these on any new server:

```bash
# 1. Check shadow file permissions (should be root:shadow 640)
ls -la /etc/shadow

# 2. Find SUID binaries (can be privilege escalation paths)
find / -perm -4000 -type f 2>/dev/null

# 3. Find world-writable files (attacker drop zones)
find / -perm -002 -type f 2>/dev/null

# 4. Check open ports
ss -tulnp

# 5. Check running processes for anything unusual
ps aux --sort=-%cpu | head -20

# 6. Check recent logins
last | head -20

# 7. Check disk usage (full disk silences logs)
df -h

# 8. Check cron jobs (persistence mechanism)
crontab -l
cat /etc/cron.d/*
```

---

## Why This Matters in DevSecOps

| Linux Skill | Where You Use It |
|-------------|-----------------|
| Permissions | Hardening containers, SSH keys, secrets |
| Process management | Incident response, stopping malicious processes |
| Log analysis | SIEM feeds, forensics, detecting attacks |
| Networking | Firewall rules, port audits, traffic inspection |
| Filesystem | Docker volumes, config management, IaC |
| Monitoring | Alerting, SLOs, capacity planning |

---

## Interview Questions — Conceptual

These test whether you actually understand *why*, not just the command syntax.

**Q1. What's the difference between `kill` and `kill -9`?**
> `kill` (SIGTERM, signal 15) asks the process to shut down gracefully — it can catch the signal, save state, close file handles, and exit cleanly. `kill -9` (SIGKILL) is sent directly to the kernel and cannot be caught, blocked, or ignored — the process dies instantly with no cleanup. Use SIGTERM first; only escalate to -9 if the process is unresponsive, since killed processes can leave corrupted files or orphaned resources.

**Q2. Explain `chmod 644` vs `chmod 755`. When would you use each?**
> `644` = `rw-r--r--` — owner can read/write, everyone else read-only. Used for regular files like configs, documents. `755` = `rwxr-xr-x` — owner has full control, everyone else can read and execute but not modify. Used for scripts and binaries that need to be run by others but not edited.

**Q3. What's the difference between a hard link and a symbolic link?**
> A hard link is a second directory entry pointing to the same inode (same data on disk) — deleting the original doesn't break it, and it can't cross filesystems. A symlink (`ln -s`) is a separate file containing a *path* to the target — if the target is deleted or moved, the symlink breaks ("dangling link"). Symlinks can cross filesystems and link to directories; hard links can't.

**Q4. What happens when you run `rm` on a file that a running process still has open?**
> The file's directory entry is removed immediately, but the actual data isn't deleted from disk until every process holding it closes their file descriptor — Linux tracks files by inode reference count, not by name. This is why deleting a giant log file doesn't free disk space until you restart the service writing to it (you'd `truncate` it instead, or restart the process).

**Q5. What's the difference between `/etc/passwd` and `/etc/shadow`?**
> `/etc/passwd` is world-readable and stores username, UID, GID, home directory, and shell — but no password hash (it used to, decades ago, which is why "shadow" passwords were introduced). `/etc/shadow` stores the actual password hashes and is readable only by root, preventing offline brute-force attacks against hashes by unprivileged users.

**Q6. What is a zombie process and how do you deal with it?**
> A zombie (`Z` state in `ps`) is a process that has finished executing but still has an entry in the process table because its parent hasn't called `wait()` to read its exit status. Zombies don't consume CPU/memory, but they consume PIDs. You can't `kill` a zombie directly (it's already dead) — you fix it by killing or fixing the parent process, which causes `init`/`systemd` to adopt and reap the zombie.

**Q7. What's the difference between SIGTERM, SIGKILL, and SIGHUP?**
> SIGTERM (15): graceful shutdown request, catchable. SIGKILL (9): immediate forced termination, uncatchable. SIGHUP (1): originally meant "terminal hung up" — many daemons (nginx, sshd) interpret it as "reload your config without restarting."

**Q8. Why would `df -h` and `du -sh` report different numbers for the same directory?**
> `df` reports filesystem-level usage (block allocation, including reserved space and deleted-but-open files). `du` walks the directory tree and sums actual file sizes. They diverge when a process is still writing to a deleted file (df counts it, du doesn't see it) or when sparse files / hard links are involved.

**Q9. What's the boot process, briefly?**
> BIOS/UEFI → bootloader (GRUB) → kernel loads into memory → kernel mounts root filesystem → kernel starts `init`/`systemd` (PID 1) → systemd starts targets/services in dependency order → login prompt or display manager.

**Q10. What's the difference between a process and a thread in Linux?**
> A process has its own isolated memory space, file descriptors, and PID. Threads exist *within* a process and share its memory space and file descriptors but have their own stack and registers — making them lighter-weight but riskier (a bug in one thread can corrupt shared memory for the whole process).

---

## Scenario-Based Questions

These mirror real incident-response and SRE-style interview questions.

**Scenario 1: Unknown open port**
> *"You run `ss -tulnp` and see an unrecognized process listening on port 4444. Walk me through what you'd do."*

Suggested approach:
1. Identify the process: `ps aux | grep <PID>` to see the full command line and the user it's running as.
2. Check parent process: `ps -ef --forest` to see what spawned it.
3. Check the binary: `ls -la /proc/<PID>/exe` to see what executable is actually running (could be disguised).
4. Check network connections from that PID: `ss -tnp | grep <PID>` to see if it's actively connected somewhere (potential C2 channel).
5. Don't kill it yet if this might be a live incident — isolate the host from the network first (preserve evidence), then escalate per your IR playbook.
6. If confirmed malicious: kill the process, find its persistence mechanism (cron, systemd service, `.bashrc`), and remove it.

**Scenario 2: Server disk is full**
> *"Your production server's disk hit 100% and the app is throwing errors. What's your process?"*

1. `df -h` to confirm which filesystem/mount is full.
2. `du -sh /var/log/* 2>/dev/null | sort -rh | head` to find what's eating space (usually logs).
3. Check for a single runaway log: `find /var/log -size +500M`.
4. If a log file is the culprit but still being written to, **don't `rm` it outright** — use `truncate -s 0 /path/to/file.log` (this keeps the file handle valid for the process still writing).
5. Set up log rotation (`logrotate`) and disk usage alerting at 80% to prevent recurrence.

**Scenario 3: SSH brute force in progress**
> *"You suspect someone is brute-forcing SSH against your server. How do you confirm and respond?"*

1. Confirm: `grep "Failed password" /var/log/auth.log | tail -50` or `journalctl -u ssh | grep "Failed password"`.
2. Identify top offending IPs: `grep "Failed password" /var/log/auth.log | awk '{print $11}' | sort | uniq -c | sort -rn | head`.
3. Short-term: block the IP with `iptables` or `ufw deny from <ip>`.
4. Long-term: install `fail2ban` to auto-ban after N failed attempts, disable password auth in favor of SSH keys (`PasswordAuthentication no` in `sshd_config`), and consider moving SSH off port 22.

**Scenario 4: A process is consuming 99% CPU**
> *"Production CPU is pegged at 99% and you suspect a crypto miner. What do you do?"*

1. `top` or `htop` — sort by CPU (press `P`), identify the PID.
2. `ps aux | grep <PID>` — get the full command and the user running it. A miner often runs as `www-data` or `nobody` after exploiting a web app.
3. Check the binary path: `ls -la /proc/<PID>/exe` and `cat /proc/<PID>/cmdline` — miners often masquerade under names like `kworker` but have a different actual binary path.
4. Check what spawned it (`ps -ef --forest`) to trace back to the initial compromise (e.g., a vulnerable web app, exposed Docker API, or weak SSH password).
5. Isolate, kill, remove persistence (check `crontab -l`, `systemctl list-units`, `~/.bashrc`), and patch the entry point.

**Scenario 5: You need to revoke a leaked SSH key**
> *"A developer's laptop with an SSH private key was stolen. Walk me through your response."*

1. Immediately remove the corresponding public key from `~/.ssh/authorized_keys` on every server it had access to.
2. Check `last` and `/var/log/auth.log` for any logins using that key since the laptop went missing.
3. Rotate any credentials/secrets that session might have had access to.
4. Issue the developer a new key pair; never reuse the old one.
5. If you have centralized auth (LDAP, Vault, IAM), revoke there too — don't rely solely on manual `authorized_keys` edits across servers.

**Scenario 6: Permissions audit before a compliance review**
> *"You're prepping for a SOC 2 audit. What Linux-level checks would you run to show good security hygiene?"*

1. `find / -perm -4000 -type f 2>/dev/null` — list SUID binaries (potential privilege escalation if unnecessary ones exist).
2. `find / -perm -002 -type f 2>/dev/null` — world-writable files.
3. `ls -la /etc/shadow /etc/passwd` — confirm correct ownership/permissions.
4. `grep -E "^[a-zA-Z0-9]+:[^:]*:0:" /etc/passwd` — check for unauthorized UID 0 (root-equivalent) accounts.
5. `cat /etc/sudoers` and `/etc/sudoers.d/*` — review who has sudo and whether it's scoped (not blanket `ALL=(ALL) ALL` for everyone).
6. Confirm SSH config disables root login (`PermitRootLogin no`) and password auth where keys are used.

---

## Rapid-Fire Round (Quick Recall)

Good for warming up before an interview — answer each in one line.

| Question | Answer |
|----------|--------|
| Command to see all listening ports? | `ss -tulnp` |
| Command to follow a log file live? | `tail -f` or `journalctl -f` |
| What does `chmod 750` mean? | owner: rwx, group: r-x, others: none |
| Default SSH port? | 22 |
| File holding password hashes? | `/etc/shadow` |
| Command to find SUID binaries? | `find / -perm -4000` |
| Signal number for SIGKILL? | 9 |
| Signal number for SIGTERM? | 15 |
| Command to check disk space? | `df -h` |
| Command to check memory? | `free -m` |
| PID of the first process started at boot? | 1 (`init`/`systemd`) |
| File that lists user accounts (no passwords)? | `/etc/passwd` |
| Command to see who's currently logged in? | `who` or `w` |
| Command to test DNS/connectivity? | `ping` |
| Tool to auto-ban brute-force IPs? | `fail2ban` |
