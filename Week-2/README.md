# Week 2 Project

A Python Flask application for AWS cloud projects.

## Setup

### Prerequisites
- Python 3.9+
- pip

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd "WEEK 2"
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
```

## Running the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check endpoint

## Docker

To run the application in Docker:

```bash
docker build -t week2-app .
docker run -p 5000:5000 week2-app
```

## License

MIT
