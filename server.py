from concurrent import futures
import queue
import threading
import grpc

import chat_pb2
import chat_pb2_grpc


class ChatService(chat_pb2_grpc.ChatServiceServicer):
    def __init__(self):
        # One thread-safe Queue per connected client
        self.clients = set()
        # Lock ensures we never modify self.clients from two threads at once
        self.lock = threading.Lock()

    def broadcast(self, message):
        """Send an incoming message to every connected client's queue."""
        with self.lock:
            for client_queue in self.clients:
                client_queue.put(message)

    def ChatStream(self, request_iterator, context):
        """Called once per connected terminal client."""
        client_queue = queue.Queue()

        # Register this new client
        with self.lock:
            self.clients.add(client_queue)
        print(f"Client connected. Total clients: {len(self.clients)}")

        # If the client disconnects abruptly, unblock client_queue.get() below
        context.add_callback(lambda: client_queue.put(None))

        def read_incoming():
            """Read messages arriving FROM this client and broadcast them."""
            try:
                for message in request_iterator:
                    print(f"[{message.user}]: {message.text}")
                    self.broadcast(message)
            except grpc.RpcError:
                pass
            finally:
                # Signal the outgoing loop below to stop
                client_queue.put(None)

        # Run the reader in a background thread so we can read AND write at once
        reader_thread = threading.Thread(target=read_incoming, daemon=True)
        reader_thread.start()

        try:
            # Yield messages from this client's queue TO this client
            while True:
                message = client_queue.get()
                if message is None:
                    break
                yield message
        finally:
            # Always clean up when the client leaves
            with self.lock:
                self.clients.discard(client_queue)
            print(f"Client disconnected. Total clients: {len(self.clients)}")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    chat_pb2_grpc.add_ChatServiceServicer_to_server(ChatService(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    print("Chat server running on port 50051... (Press Ctrl+C to stop)")

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.stop(0)


if __name__ == "__main__":
    serve()