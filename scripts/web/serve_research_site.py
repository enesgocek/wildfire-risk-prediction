"""Start the local map-first website on reviewed, stored research results."""

import argparse

from wildfire_risk_prediction.presentation_api import PresentationStore, assets, server


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535")
    http = server(PresentationStore(), port=args.port, static=assets())
    print(f"Local research site: http://127.0.0.1:{http.server_port}", flush=True)
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        http.server_close()


if __name__ == "__main__":
    main()
