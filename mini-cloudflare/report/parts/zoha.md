## Part 3: Sockets, testing and whoami

Zoha Sohail (BSCS25020)

This part of the report covers:

- the socket programs
- the socket tests
- the live connection seen in netstat
- the /whoami endpoint
- the smoke test
- answers to Q1–Q4
- how the three of us worked together using Git

Evidence paths are relative to report/.

### 3.1 Testing setup

- **Laptop (server):** Windows 11, LAN IP 192.168.100.230
- **Partner device:** Android phone with Termux (Python 3.13), LAN IP 192.168.100.229
- **Network:** same home Wi-Fi, mobile data off on the phone
- **Ports:** 9000 (sockets) and 8000 (API), both allowed in Windows Defender Firewall

We are working on the same project from 3 different homes, so we're all connected to different networks. Instead of using my partner's laptop, I tested the system with my phone on the same Wi-Fi network as my laptop. The phone has its own IP and connects from outside, so it does the same job as a second laptop.

### 3.2 The socket programs

I wrote two small programs using Python's socket module: server.py and client.py. Both are in the sockets/ folder.

**server.py** is a TCP server that listens on port 9000. You give it the address to bind to when you run it, either 127.0.0.1 or 0.0.0.0. It creates a socket, binds it, starts listening and then waits in accept(). When a client connects, accept() gives back a new socket just for that client. The server prints the client's IP and port, reads the message, and replies with LOCAL or REMOTE. Each client gets its own thread, so more than one can connect at the same time, and the server keeps running after a client leaves.

To decide LOCAL or REMOTE, the server checks the client's IP. If it starts with 127. or it is one of the laptop's own addresses, it is LOCAL. Anything else is REMOTE. To check if an IP belongs to the laptop, the server tries to bind a small UDP socket to it. The OS only allows that for addresses the laptop actually owns, so if it works, the IP is ours.

**client.py** connects to the server's IP on port 9000, sends a message (--msg) and prints the reply. With --hold 30 it keeps the connection open for 30 seconds so I could see it in netstat. If the connection doesn't work, it prints CONNECTION REFUSED, or FAILED with the reason, after 5 seconds instead of crashing. It only uses the standard library, so I could copy it straight onto my phone and run it in Termux.

### 3.3 The four socket tests

Screenshots and console output for every test are in evidence/01-socket-tests/.

**Test 1**

- Server bound to: 127.0.0.1
- Client ran on: the laptop
- Client connected to: 127.0.0.1
- Result: connected, and the server replied LOCAL. It saw the client as 127.0.0.1:60740.

This passed.

**Test 2**

- Server bound to: 127.0.0.1
- Client ran on: my phone
- Client connected to: 192.168.100.230 (the laptop's LAN IP)
- Result: the phone could not connect. It printed FAILED: timed out.

This passed, because the connection was supposed to fail. It didn't say "connection refused" like the PDF says, the phone just timed out after 5 seconds. At first I thought something was wrong, but it's because of Windows. When nothing is listening on a port, Windows Defender Firewall drops the packet without replying (this is called stealth mode), so the phone never gets an answer. On Linux the laptop would send back a reset and the client would say refused straight away. Either way it means the same thing: nothing was listening on the LAN IP, because the server was only bound to 127.0.0.1. To show this, I also ran the client on the laptop itself against its own LAN IP, and that one did say CONNECTION REFUSED (T02-laptop-lan-refused).

**Test 3**

- Server bound to: 0.0.0.0
- Client ran on: the laptop
- Client connected to: 192.168.100.230 (the laptop's own LAN IP)
- Result: connected, and the server replied LOCAL. It saw the client as 192.168.100.230:57789, not 127.0.0.1.

This passed.

**Test 4**

- Server bound to: 0.0.0.0
- Client ran on: my phone
- Client connected to: 192.168.100.230
- Result: connected, and the server replied REMOTE. It saw the client as 192.168.100.229:51302, which is my phone's IP.

This passed.

### 3.4 Live connection in netstat

For this I ran the server on 0.0.0.0, and on the phone I ran client.py 192.168.100.230 --hold 30 to keep the connection open. While it was open I ran netstat -an | grep 9000 on the laptop, and it showed two lines for port 9000.

**First line (LISTENING)**

- Local address: 0.0.0.0:9000
- Remote address: 0.0.0.0:0 (no one yet)
- State: LISTENING

This is the listening socket. It is just waiting for new clients.

**Second line (ESTABLISHED)**

- Local address: 192.168.100.230:9000 (the laptop)
- Remote address: 192.168.100.229:46446 (my phone)
- State: ESTABLISHED

This is the connected socket for my phone. It shows the four values that identify this TCP connection:

- server IP: 192.168.100.230
- server port: 9000
- client IP: 192.168.100.229 (my phone)
- client port: 46446 (picked by the phone's OS)

Evidence: evidence/02-connections/T05-netstat-9000.
