# gRPC Terminal Chat

A lightweight, real-time terminal-to-terminal chat application built with **Python 3.13.7** and **gRPC bi-directional streaming**. Multiple terminal clients connect to a local gRPC server and exchange messages simultaneously with no database or web frontend required.

## Features
- **Bi-directional gRPC Streaming:** Uses a single long-lived `ChatStream(stream ChatMessage) returns (stream ChatMessage)` RPC for full-duplex communication.
- **Thread-Safe Broadcasting:** The server manages each client with its own `queue.Queue` and protects the active client registry with a `threading.Lock`.
- **Non-Blocking Terminal Client:** Separates user input (`input()`) from incoming message listening using a background thread and a generator queue.
- **Clean Disconnect Handling:** Uses gRPC context callbacks and sentinel values to prevent hanging threads when a client exits with `/quit` or `Ctrl+C`.

## Tech Stack
- Python 3.13.7
- gRPC (`grpcio`, `grpcio-tools`)
- Protocol Buffers (`proto3`)
- Python standard library (`threading`, `queue`, `concurrent.futures`)

## Project Structure
```text
grpc-chat/
├── .gitignore
├── requirements.txt
├── chat.proto        # gRPC service and message definitions
├── server.py         # Multi-client, thread-safe gRPC chat server
└── client.py         # Non-blocking terminal chat client
```

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/grpc-terminal-chat.git
   cd grpc-terminal-chat
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv

   # Windows (Command Prompt)
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate the gRPC Python files from `chat.proto`**
   ```bash
   python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. chat.proto
   ```
   This generates `chat_pb2.py` and `chat_pb2_grpc.py`.

## Running the App

Open **three terminal windows** in the project folder with the virtual environment activated.

**Terminal 1 — Start the server:**
```bash
python server.py
```

**Terminal 2 — Start Client A:**
```bash
python client.py
```

**Terminal 3 — Start Client B:**
```bash
python client.py
```

Enter a display name in each client, type a message, and press **Enter** to chat in real time. Type `/quit` to exit a client cleanly, and press `Ctrl+C` in Terminal 1 to stop the server.

## Connecting Across Laptops
- **Same Wi-Fi / LAN:** Replace `"localhost:50051"` in your friend's `client.py` with your computer's IPv4 address (found via `ipconfig`) and allow TCP port `50051` through your firewall.
- **Over the Internet:** Use a private mesh VPN like [Tailscale](https://tailscale.com/) and connect using the server laptop's Tailscale IP.

## Future Improvements
- Add timestamps and join/leave notifications
- Support multiple chat rooms
- Containerize `server.py` with Docker