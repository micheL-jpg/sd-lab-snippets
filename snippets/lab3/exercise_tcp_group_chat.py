from snippets.lab3 import *
import sys

remote_peers = set()

def send_message(msg, sender):
    if len(remote_peers) == 0:
        print("No peer connected, message is lost")
    elif msg:
        for p in remote_peers: p.send(message(msg.strip(), sender))
    else:
        print("Empty message, not sent")


def on_message_received(event, payload, connection, error):
    match event:
        case 'message':
            print(payload)
        case 'close':
            print(f"Connection with peer {connection.remote_address} closed")
            # global remote_peers;
            remote_peers.discard(connection)
        case 'error':
            print(error)

def on_new_connection(event, connection, address, error):
    match event:
        case 'listen':
            print(f"I will listen on port {address[1]} at {', '.join(local_ips())}")
        case 'connect':
            print(f"Open ingoing connection from: {address}")
            connection.callback = on_message_received
            global remote_peers; remote_peers.add(connection)
        case 'stop':
            print(f"Stop listening for new connections")
        case 'error':
            print(error)

# contact known peers passed as arguments
remote_servers = [address(peer) for peer in sys.argv[2:]]
remote_peers = set([Client(s, on_message_received) for s in remote_servers])

# create a server to be contacted by other peers at the given port
port = int(sys.argv[1])
server = Server(port, on_new_connection)

username = input('Enter your username to start the chat:\n')
print('Type your message and press Enter to send it. Messages from other peers will be displayed below.')
while True:
    try:
        content = input()
        send_message(content, username)
    except (EOFError, KeyboardInterrupt):
        # if remote_peer:
        #     remote_peer.close()
        for p in remote_peers.copy(): p.close() 
        break
server.close()
