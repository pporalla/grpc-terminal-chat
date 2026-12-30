import queue
import threading
import grpc

import chat_pb2
import chat_pb2_grpc


def run():
    username = input("Enter your name: ").strip() or "Anonymous"
    outgoing = queue.Queue()

    # Connect to the local gRPC server
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = chat_pb2_grpc.ChatServiceStub(channel)

        def send_messages():
            """Generator that yields messages to the server as you type them."""
            while True:
                text = outgoing.get()
                if text is None:
                    break
                yield chat_pb2.ChatMessage(user=username, text=text)

        # Start the bi-directional stream
        responses = stub.ChatStream(send_messages())

        def receive_messages():
            """Background thread that prints messages coming from the server."""
            try:
                for message in responses:
                    # Skip printing your own message twice
                    if message.user != username:
                        print(f"\n[{message.user}]: {message.text}")
            except grpc.RpcError:
                print("\nDisconnected from server.")

        # Listen for incoming messages without blocking input()
        listener = threading.Thread(target=receive_messages, daemon=True)
        listener.start()

        print("Connected! Type a message and press Enter (type /quit to exit).")
        try:
            while True:
                text = input()
                if text.strip().lower() == "/quit":
                    break
                if text.strip():
                    outgoing.put(text)
        except (KeyboardInterrupt, EOFError):
            pass
        finally:
            # Signal send_messages() to close the stream cleanly
            outgoing.put(None)


if __name__ == "__main__":
    run()