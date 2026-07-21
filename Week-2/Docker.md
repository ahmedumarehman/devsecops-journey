# Week 2 – Docker Fundamentals (DevSecOps Journey)

**Project:** SecureBank (Flask Application)

**Duration:** Week 2 (Part 1)

---

# Objective

The goal of this week was **not** to memorize Docker commands.

The goal was to understand:

- Why Docker exists
- How Docker works internally
- How to containerize an application
- How Docker Images differ from Containers
- How Docker builds images
- How Docker caching works
- Industry best practices for writing Dockerfiles

Instead of watching tutorials, everything was learned by building and understanding a real project.

---

# Project Used

SecureBank Flask Application

The application consisted of:

- Flask Dashboard
- Home Page
- About Page
- `/health` endpoint
- `/info` endpoint

The application was successfully containerized using Docker.

---

# Topics Learned

---

# 1. Why Docker Exists

## Problem Before Docker

Developers often faced the problem:

> "It works on my machine."

An application might work perfectly on the developer's laptop but fail on another developer's computer or on the production server because:

- Different Python versions
- Missing dependencies
- Different Operating Systems
- Different library versions

Docker solves this problem by packaging everything together.

---

## Interview Question

### Why was Docker created?

Answer:

Docker was created to solve environment consistency problems by packaging applications together with their dependencies into portable containers that run the same across different environments.

---

# 2. Docker Architecture

Learned the relationship between:

```
Dockerfile
        ↓
Docker Image
        ↓
Docker Container
```

---

## Dockerfile

Blueprint.

Contains instructions.

Example:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

CMD ["python","app.py"]
```

---

## Docker Image

Read-only template.

Built from the Dockerfile.

Example:

```
securebank:v1
```

---

## Docker Container

Running instance of an Image.

A Container is simply a running Image.

---

## Interview Question

Difference between Image and Container?

Answer:

Docker Image is a read-only blueprint of an application.

Docker Container is a running instance created from that Image.

---

# 3. Dockerfile Instructions

Every instruction was learned individually.

---

## FROM

Purpose:

Defines the base image.

Example:

```dockerfile
FROM python:3.13-slim
```

Meaning:

Start with an official Python image.

---

## WORKDIR

Purpose:

Sets the working directory.

Example:

```dockerfile
WORKDIR /app
```

Meaning:

Every command after this runs inside `/app`.

---

## COPY

Purpose:

Copies files from local computer into Docker Image.

Example:

```dockerfile
COPY . .
```

Meaning:

Copy everything into the current working directory.

---

## RUN

Purpose:

Executes commands while building the Image.

Example:

```dockerfile
RUN pip install -r requirements.txt
```

Meaning:

Install Flask dependencies during image creation.

---

## CMD

Purpose:

Defines the default command when the Container starts.

Example:

```dockerfile
CMD ["python","app.py"]
```

Meaning:

Run the Flask application.

---

## Interview Question

Difference between RUN and CMD?

Answer:

RUN executes commands while building the Docker Image.

CMD executes when the Docker Container starts.

---

# 4. Building Docker Images

Command learned:

```bash
docker build -t securebank:v1 .
```

Explanation:

Docker:

- Reads Dockerfile
- Executes instructions
- Creates layers
- Produces an Image

---

## Interview Question

What does docker build do?

Answer:

It reads the Dockerfile and builds a Docker Image according to the instructions.

---

# 5. Running Containers

Command learned:

```bash
docker run -p 5000:5000 --name securebank-container securebank:v1
```

Learned:

- Port Mapping
- Naming Containers
- Running Images

---

## Options

### -p

Maps host port to container port.

Example:

```
5000:5000
```

---

### --name

Assigns a custom name.

---

## Interview Question

Why use -p?

Answer:

To expose an application running inside a container to the host machine.

---

# 6. Docker Layers

One of the most important concepts.

Every Docker instruction creates a new layer.

Example:

```
FROM
WORKDIR
COPY
RUN
COPY
CMD
```

Each line becomes a cached layer.

---

## Why Layers?

Layers make Docker builds faster.

Only changed layers are rebuilt.

---

## Interview Question

What are Docker Layers?

Answer:

Docker Layers are cached filesystem changes created after every Dockerfile instruction. They allow Docker to reuse unchanged work and speed up image builds.

---

# 7. Docker Build Cache

Initially:

```dockerfile
COPY . .

RUN pip install -r requirements.txt
```

Improved:

```dockerfile
COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .
```

Reason:

requirements.txt changes less often than application code.

Docker can reuse cached dependencies.

---

## Interview Question

Why copy requirements.txt before application code?

Answer:

To maximize Docker layer caching so dependencies are not reinstalled every time application code changes.

---

# 8. Base Images

Learned:

```dockerfile
python:3.13
```

vs

```dockerfile
python:3.13-slim
```

Why slim?

- Smaller Image
- Faster downloads
- Smaller attack surface

---

## Interview Question

Why choose python:3.13-slim?

Answer:

It reduces image size, improves build speed, and decreases the attack surface by including only essential packages.

---

# 9. Containerizing SecureBank

Successfully containerized a real Flask project.

Project included:

- Flask
- Dockerfile
- Requirements
- README
- Git

Successfully built:

```
securebank:v1
```

Successfully ran:

```
securebank-container
```

Verified application worked inside Docker.

---

# 10. Git Workflow

Learned Git workflow:

Clone repository

```
git clone
```

Check status

```
git status
```

Track files

```
git add .
```

Commit

```
git commit -m "message"
```

Push

```
git push origin main
```

---

# GitHub Repository Structure

Repository:

```
devsecops-journey
```

Current structure:

```
Week-1/
Week-2/
```

Future structure:

```
Week-1/
Week-2/
Week-3/
Week-4/
Week-5/
...
```

Each week documents a new DevSecOps topic.

---

# Practical Skills Gained

I can now:

✔ Write a Dockerfile from memory.

✔ Explain Docker Images.

✔ Explain Docker Containers.

✔ Build Docker Images.

✔ Run Docker Containers.

✔ Explain Docker Layers.

✔ Explain Docker Cache.

✔ Optimize Dockerfiles.

✔ Containerize a Flask application.

✔ Push projects to GitHub using Git.

---

# Interview Questions Practiced

## Why Docker?

Docker packages applications with dependencies into portable containers that run consistently across environments.

---

## Docker Image vs Docker Container?

Image:

Blueprint.

Container:

Running instance.

---

## What does FROM do?

Defines the base image.

---

## What does WORKDIR do?

Sets the working directory.

---

## What does COPY do?

Copies files into the Image.

---

## What does RUN do?

Executes commands during Image build.

---

## What does CMD do?

Defines the command executed when the Container starts.

---

## Why use Docker Layers?

To improve build performance through caching.

---

## Why copy requirements.txt before application code?

To maximize cache reuse and avoid reinstalling dependencies unnecessarily.

---

## Difference between RUN and CMD?

RUN executes during image build.

CMD executes when the container starts.

---

## What is Port Mapping?

Maps ports between the host and the container using `-p host:container`.

---

# Project Milestone

Successfully created the first Dockerized version of SecureBank.

```
SecureBank
      ↓
Dockerfile
      ↓
Docker Image
      ↓
Docker Container
      ↓
Running Flask Application
```

---

# Next Week Preview

Week 2 (Part 2)

Container Security

Topics:

- Root vs Non-root User
- Least Privilege Principle
- `.dockerignore`
- Secret Management
- Docker Security Best Practices
- Introduction to Image Vulnerability Scanning
- Trivy

This marks the transition from learning Docker to practicing DevSecOps.

---

# Progress Summary

Status:

- Linux Fundamentals ✅
- Git & GitHub ✅
- Docker Fundamentals ✅

Next Focus:

**Container Security (DevSecOps)**