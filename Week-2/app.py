"""
SecureBank - Version 1
------------------------------------------------------------------
A small, professionally structured Flask application used as the
starting point for a project-based DevSecOps learning journey.

This version ONLY contains the core Flask application:
    - Home page (dashboard style)
    - About page
    - /health endpoint (for future Docker health checks)
    - /info endpoint (for future container demonstrations)

No Docker, no authentication, no databases yet.
Those will be introduced in later versions of the project.
------------------------------------------------------------------
"""

import os
import sys
import socket
import platform
from datetime import datetime

import flask
from flask import Flask, jsonify

# ---------------------------------------------------------------------------
# Application setup
# ---------------------------------------------------------------------------

app = Flask(__name__)

# Basic metadata about the application.
# Centralizing this makes it easy to reuse across routes (home, /info, etc.)
APP_NAME = "SecureBank"
APP_VERSION = "1.0.0"

# The ENVIRONMENT variable will later be set inside Docker/Compose
# (e.g., "development", "staging", "production"). For now it defaults
# to "development" when running locally with `python app.py`.
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")


# ---------------------------------------------------------------------------
# Shared layout (inline CSS, no external frameworks like Bootstrap)
# ---------------------------------------------------------------------------
# Using a single BASE_TEMPLATE string keeps the styling consistent across
# pages without needing a templates/ folder yet. Each page simply injects
# its own content into {content} using Python's str.format() (plain string
# substitution, not Jinja2 — this keeps things simple for a beginner-friendly
# v1 and avoids the CSS curly braces below being mistaken for Jinja syntax).

BASE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - SecureBank</title>
    <style>
        /* ---------- Global reset & typography ---------- */
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background-color: #f4f7fb;
            color: #1b2a41;
            line-height: 1.6;
        }}

        /* ---------- Navigation bar ---------- */
        .navbar {{
            background-color: #0b3d91;
            padding: 16px 32px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
        }}

        .navbar .brand {{
            color: #ffffff;
            font-size: 1.4rem;
            font-weight: 700;
            letter-spacing: 0.5px;
        }}

        .navbar nav a {{
            color: #dce6f7;
            text-decoration: none;
            margin-left: 24px;
            font-weight: 500;
            transition: color 0.2s ease-in-out;
        }}

        .navbar nav a:hover {{
            color: #ffffff;
        }}

        /* ---------- Page container ---------- */
        .container {{
            max-width: 1000px;
            margin: 40px auto;
            padding: 0 20px;
        }}

        h1 {{
            color: #0b3d91;
            margin-bottom: 8px;
        }}

        .subtitle {{
            color: #4a5b7a;
            margin-bottom: 32px;
        }}

        /* ---------- Dashboard cards ---------- */
        .card-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
        }}

        .card {{
            background-color: #ffffff;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 8px rgba(11, 61, 145, 0.08);
            border-left: 4px solid #0b3d91;
            transition: transform 0.15s ease-in-out;
        }}

        .card:hover {{
            transform: translateY(-3px);
        }}

        .card h3 {{
            font-size: 0.95rem;
            color: #4a5b7a;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 10px;
        }}

        .card p {{
            font-size: 1.2rem;
            font-weight: 600;
            color: #0b3d91;
        }}

        /* ---------- Generic content section ---------- */
        .content-box {{
            background-color: #ffffff;
            border-radius: 10px;
            padding: 28px;
            box-shadow: 0 2px 8px rgba(11, 61, 145, 0.08);
        }}

        .content-box ul {{
            margin-left: 20px;
            margin-top: 12px;
        }}

        footer {{
            text-align: center;
            padding: 24px;
            color: #7a869e;
            font-size: 0.85rem;
        }}

        /* ---------- Responsive tweaks ---------- */
        @media (max-width: 600px) {{
            .navbar {{
                flex-direction: column;
                align-items: flex-start;
            }}

            .navbar nav a {{
                margin-left: 0;
                margin-right: 16px;
            }}
        }}
    </style>
</head>
<body>

    <div class="navbar">
        <div class="brand">SecureBank</div>
        <nav>
            <a href="/">Home</a>
            <a href="/about">About</a>
        </nav>
    </div>

    <div class="container">
        {content}
    </div>

    <footer>
        SecureBank &mdash; a fictional app for learning Docker &amp; DevSecOps
    </footer>

</body>
</html>
"""


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    """
    Home page: a simple dashboard showing key facts about the
    running application (status, environment, python version, etc.).
    These same values will later change visibly when the app is
    moved into a Docker container, which makes for a great demo.
    """
    content = f"""
        <h1>SecureBank Dashboard</h1>
        <p class="subtitle">A modern, professional dashboard for a fictional bank.</p>

        <div class="card-grid">
            <div class="card">
                <h3>Application Status</h3>
                <p>Online</p>
            </div>
            <div class="card">
                <h3>Environment</h3>
                <p>{ENVIRONMENT}</p>
            </div>
            <div class="card">
                <h3>Python Version</h3>
                <p>{platform.python_version()}</p>
            </div>
            <div class="card">
                <h3>Current Time</h3>
                <p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            <div class="card">
                <h3>Application Version</h3>
                <p>{APP_VERSION}</p>
            </div>
        </div>

        <div class="content-box" style="margin-top: 28px;">
            <h2 style="color: #0b3d91; margin-bottom: 12px;">Project Overview</h2>
            <p>
                SecureBank is a learning project built to demonstrate a clean
                Flask application structure, secure defaults, and future-ready
                DevSecOps concepts.
            </p>
            <ul>
                <li>Home dashboard for quick application status</li>
                <li>About page describing the project goals</li>
                <li>Health endpoint for uptime checks</li>
                <li>Info endpoint for runtime metadata</li>
            </ul>
        </div>
    """
    return BASE_TEMPLATE.format(title="Home", content=content)


@app.route("/about")
def about():
    """
    About page: explains the purpose of the SecureBank project.
    """
    content = """
        <h1>About SecureBank</h1>
        <p class="subtitle">Why this project exists.</p>

        <div class="content-box">
            <p>
                SecureBank is a <strong>fictional banking application</strong>
                created purely for educational purposes. It does not process
                real money, accounts, or transactions.
            </p>
            <p style="margin-top: 12px;">
                The goal of this project is to serve as a hands-on learning
                platform for modern backend and DevSecOps practices, including:
            </p>
            <ul>
                <li>Docker &amp; containerization fundamentals</li>
                <li>Container security best practices</li>
                <li>DevSecOps pipelines and automation</li>
                <li>Infrastructure hardening and secure defaults</li>
            </ul>
            <p style="margin-top: 12px;">
                This version (v1) is intentionally minimal &mdash; just a clean
                Flask application. Future versions will progressively add
                Docker, Docker Compose, PostgreSQL, Nginx, and a full
                security tooling pipeline (Trivy, Semgrep, Gitleaks, and
                GitHub Actions CI/CD).
            </p>
        </div>
    """
    return BASE_TEMPLATE.format(title="About", content=content)


@app.route("/health")
def health():
    """
    Health endpoint.

    Returns a simple JSON payload indicating the application is running.
    This will later be wired up to Docker's HEALTHCHECK instruction and
    to orchestration tools (e.g., Docker Compose, Kubernetes) to verify
    the container is alive and ready to serve traffic.
    """
    return jsonify({"status": "healthy"})


@app.route("/info")
def info():
    """
    Info endpoint.

    Returns JSON metadata about the running application and its
    environment. This is especially useful later on to prove that
    the app is actually running inside a Docker container (the
    hostname will change to the container ID, for example).
    """
    return jsonify(
        {
            "application_name": APP_NAME,
            "version": APP_VERSION,
            "python_version": platform.python_version(),
            "flask_version": flask.__version__,
            "hostname": socket.gethostname(),
            "current_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "environment": ENVIRONMENT,
        }
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # debug=True is fine for local learning/development.
    # This will be revisited when we harden the app for production/Docker.
    app.run(host="0.0.0.0", port=5000, debug=True)