FROM python:3.13-slim 
#➡️ Start with a Linux computer that already has Python.

WORKDIR /app
#➡️ Work inside the /app folder.

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

CMD ["python", "app.py"]
#➡️ Start my Flask application when the container starts.