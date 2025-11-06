from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import random
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def create_app() -> Flask:
    app = Flask(__name__)

    # Configure JSON responses to ensure consistent behavior
    app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True
    app.config['JSON_SORT_KEYS'] = False

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(name)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    logger.info("Starting Flask app initialization")

    base_dir = Path(__file__).resolve().parent

    @app.route('/')
    def serve_smoke_test():
        """
        Serve the smoke-test HTML page for UI preview without static folder dependency.
        """
        filename = 'test_index.html'
        file_path = base_dir / filename
        if not file_path.is_file():
            logger.error(f"Smoke test file '{filename}' not found in {base_dir}")
            return "Smoke test page not found.", 404
        return send_from_directory(base_dir, filename)

    @app.route('/api/health', methods=['GET'])
    def health_check():
        """
        Health check endpoint for automated monitoring.
        """
        return jsonify({"status": "ok"})

    return app

def find_free_port() -> int:
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def parse_args():
    parser = argparse.ArgumentParser(description="Run the Carpool backend Flask server.")
    parser.add_argument('--host', type=str, default='127.0.0.1',
                        help='Host IP to bind the server (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=None,
                        help='Port number to bind the server (default: env PREVIEW_SERVER_PORT or PORT or random free port)')
    return parser.parse_args()

app = create_app()

if __name__ == "__main__":
    args = parse_args()

    # Determine host
    host = args.host

    # Determine port with priority: CLI arg > PREVIEW_SERVER_PORT > PORT > random free port
    port = args.port
    if port is None:
        port_env = os.getenv('PREVIEW_SERVER_PORT') or os.getenv('PORT')
        if port_env:
            try:
                port = int(port_env)
            except ValueError:
                logging.warning(f"Invalid port environment variable value: {port_env}. Falling back to random port.")
                port = None
        if port is None:
            port = find_free_port()

    logging.info(f"Starting server on {host}:{port} (debug=False)")
    # Run Flask app with debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)