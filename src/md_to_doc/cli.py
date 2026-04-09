from argparse import ArgumentParser


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(prog="md-to-doc")
    subparsers = parser.add_subparsers(dest="command", required=True)

    convert_parser = subparsers.add_parser("convert")
    convert_parser.add_argument("--input", required=True)
    convert_parser.add_argument("--template", required=True)
    convert_parser.add_argument("--output", required=True)
    convert_parser.add_argument("--config", default="config/mapping.yaml")
    convert_parser.add_argument("--temp-dir")
    convert_parser.add_argument("--recursive", action="store_true")
    convert_parser.add_argument("--keep-intermediate", action="store_true")
    convert_parser.add_argument("--disable-word-postprocess", action="store_true")

    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("--template")
    check_parser.add_argument("--config")
    return parser
