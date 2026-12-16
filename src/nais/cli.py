"""NAIS command-line entry point."""
import argparse

def main() -> int:
    parser = argparse.ArgumentParser(prog="nais", description="NAIS market intelligence")
    parser.add_argument("--version", action="store_true", help="show package version")
    args = parser.parse_args()
    if args.version:
        from nais import __version__
        print(__version__)
        return 0
    parser.print_help()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
