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
