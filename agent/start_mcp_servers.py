"""
Start all three MCP HTTP servers for the grocery stores.
=========================================================
Launches Zepto (8001), Blinkit (8002), BigBasket (8003) as
Flask subprocesses, then prints the registration details
needed for platform.armoriq.ai.

Usage:
    python start_mcp_servers.py
"""

import sys
import os
import time
import signal
import subprocess

# Store → port mapping
SERVERS = {
    "zepto":     8001,
    "blinkit":   8002,
    "bigbasket": 8003,
}

processes = []


def start_servers():
    """Start each MCP server in a subprocess."""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp_server.py")
    python = sys.executable  # use the same Python that launched this script

    for store, port in SERVERS.items():
        print(f"🚀 Starting {store.title()} MCP server on port {port} …")
        proc = subprocess.Popen(
            [python, script, store, str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        processes.append((store, port, proc))
        time.sleep(0.5)  # small stagger

    print()
    print("=" * 60)
    print("✅ All MCP servers are running!")
    print("=" * 60)
    print()

    # Print registration details
    print("📋 ArmorIQ Platform Registration Details")
    print("─" * 50)
    for store, port, _ in processes:
        print(f"\n  🏪 {store.upper()}")
        print(f"     Name:     {store.title()} Grocery MCP")
        print(f"     URI:      mcp://{store}-grocery")
        print(f"     Endpoint: http://localhost:{port}")
        print(f"     Health:   http://localhost:{port}/health")
    print()
    print("─" * 50)
    print("Register these on https://platform.armoriq.ai")
    print("Press Ctrl+C to stop all servers.\n")


def stop_servers(sig=None, frame=None):
    """Gracefully shut down all subprocess servers."""
    print("\n🛑 Stopping all MCP servers …")
    for store, port, proc in processes:
        proc.terminate()
        print(f"   Stopped {store} (:{port})")
    for _, _, proc in processes:
        proc.wait()
    print("Done.\n")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, stop_servers)
    signal.signal(signal.SIGTERM, stop_servers)

    start_servers()

    # Keep running until interrupted
    try:
        while True:
            # Check if any server died
            for store, port, proc in processes:
                if proc.poll() is not None:
                    print(f"⚠️  {store} server (:{port}) exited unexpectedly!")
            time.sleep(5)
    except KeyboardInterrupt:
        stop_servers()


if __name__ == "__main__":
    main()
