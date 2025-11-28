# QnA Agent API

This is a QnA agent API that answers questions using OpenAI and a local knowledge base.

## Features

- Create, list, and delete chat sessions
- Retrieve message history for a chat
- Post messages and receive AI-generated responses
- Real-time chat updates via WebSockets
- Knowledge base search using tool/function calling

## Tech Stack

- **Framework:** FastAPI
- **Storage:** SQLite
- **LLM Client:** OpenAI Python SDK
- **Dependency Management:** uv
- **Testing:** pytest with async support
- **Containerization:** Docker

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── crud.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   └── agent.py
├── knowledge/
│   └── example.txt
├── tests/
│   └── test_api.py
├── .env
├── alembic/
├── alembic.ini
├── Dockerfile
├── main.py
├── pyproject.toml
├── README.md
└── uv.lock
```

...

## Testing

To run the tests, use the following command:

```bash
python -m pytest
```

The tests use a separate in-memory SQLite database and mock the OpenAI API calls, so they can be run without a valid OpenAI API key.


## Setup and Run

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd qna-agent-api
    ```

2.  **Create a virtual environment and install dependencies:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    uv pip install -r requirements.txt
    ```

3.  **Set up the environment variables:**
    Create a `.env` file in the root directory and add your OpenAI API key:
    ```
    OPENAI_API_KEY="YOUR_API_KEY"
    OPENAI_API_BASE="https://openrouter.ai/api/v1"
    OPENAI_MODEL="google/gemini-flash-1.5"
    ```

4.  **Run database migrations:**
    ```bash
    alembic upgrade head
    ```

5.  **Run the application:**
    ```bash
    uvicorn main:app --reload
    ```
    The application will be available at `http://localhost:8000`.

## API Usage

### Create a new chat session

```bash
curl -X POST http://localhost:8000/chats/ -H "Content-Type: application/json" -d '{}'
```

### Get all chat sessions

```bash
curl http://localhost:8000/chats/
```

### Post a message to a chat

```bash
curl -X POST http://localhost:8000/chats/1/messages/ -H "Content-Type: application/json" -d '{"role": "user", "content": "What is the capital of France?"}'
```

### Connect to WebSocket for real-time updates

You can use a WebSocket client to connect to `ws://localhost:8000/ws/1` to receive real-time updates for chat session 1.

## Docker

To build and run the application with Docker:

1.  **Build the Docker image:**
    ```bash
    docker build -t qna-agent .
    ```

2.  **Run the Docker container:**
    ```bash
    docker run -d -p 8000:8000 -v ./sql_app.db:/app/sql_app.db --name qna-agent-container qna-agent
    ```

## Kubernetes (Optional)

You can use the provided Kubernetes manifests to deploy the application to a Kubernetes cluster.

`deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: qna-agent-deployment
spec:
  replicas: 1
  selector:
    matchLabels:
      app: qna-agent
  template:
    metadata:
      labels:
        app: qna-agent
    spec:
      containers:
      - name: qna-agent
        image: qna-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: openai-secret
              key: api_key
```

`service.yaml`:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: qna-agent-service
spec:
  selector:
    app: qna-agent
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: LoadBalancer
```

## Design Decisions

- **WebSockets for Real-Time Updates:** WebSockets were chosen for real-time updates as they provide a persistent, bidirectional communication channel between the client and the server, which is ideal for chat applications.
- **Async API:** The API is fully asynchronous to handle concurrent requests efficiently.
- **Tool/Function Calling:** The agent uses OpenAI's function calling feature to interact with the knowledge base, allowing it to decide when and how to retrieve information.
- **Multi-Stage Docker Build:** A multi-stage Docker build is used to create a smaller, more secure final image.
- **Non-Root User:** The Docker container runs with a non-root user for improved security.
