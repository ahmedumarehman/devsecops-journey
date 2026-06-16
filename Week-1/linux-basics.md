# Linux Basics for DevSecOps

## File System

Linux starts from the root directory:

`/`

Important directories:

* `/home` → user files
* `/root` → root user files
* `/etc` → configuration files
* `/var` → logs and changing data
* `/tmp` → temporary files
* `/bin` → system commands
* `/usr` → installed applications

---

## Navigation Commands

### Present working directory

```bash
pwd
```

Shows current location.

---

### List files

```bash
ls
ls -l
```

Shows files and permissions.

---

### Change directory

```bash
cd /home
cd ~
cd ..
```

Used to move between directories.

---

### Create directory

```bash
mkdir devsecops
```

Creates a folder.

---

### Create file

```bash
touch file.txt
```

Creates an empty file.

---

### Remove file

```bash
rm file.txt
rm -r foldername
```

Deletes files/folders.

---

## Permissions

Permission structure:

```text
-rwxr-xr-x
```

Breakdown:

* `-` = file
* `d` = directory
* `r` = read
* `w` = write
* `x` = execute

Structure:

```text
[type][owner][group][others]
```

Example:

```text
-rw-r--r--
```

Owner:

* read
* write

Group:

* read

Others:

* read

---

## Process Management

View all processes:

```bash
ps aux
```

Find process:

```bash
ps aux | grep [n]ode
```

Sort by CPU:

```bash
ps aux --sort=-%cpu | head
```

Sort by memory:

```bash
ps aux --sort=-%mem | head
```

Kill process:

```bash
kill PID
kill -9 PID
```

---

## Logs

View logs:

```bash
journalctl
```

Service logs:

```bash
journalctl -u nginx
journalctl -u docker
```

---

## Networking Commands

Ping:

```bash
ping google.com
ping 8.8.8.8
```

Curl:

```bash
curl google.com
curl -I google.com
```

Open ports:

```bash
ss -tulnp
```

Interfaces:

```bash
ip a
```

---

## Monitoring

Live monitoring:

```bash
top
```

Useful for:

* CPU usage
* Memory usage
* Process tracking
* Troubleshooting

---

## Why it matters in DevSecOps

Linux is the foundation of:

* Docker
* Kubernetes
* CI/CD
* Cloud servers
* Security monitoring
* Log analysis
## Extra Commands

Disk usage:

```bash
df -h
```

Memory usage:

```bash
free -m
```

Current user:

```bash
whoami
```

System info:

```bash
uname -a
```
