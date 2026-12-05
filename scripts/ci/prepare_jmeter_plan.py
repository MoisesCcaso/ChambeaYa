"""Prepare a CLI copy of the JMeter plan without GUI listeners."""

import argparse
import xml.etree.ElementTree as ET
from pathlib import Path


LISTENER_NAMES = {"Summary Report", "View Results Tree"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()

    tree = ET.parse(args.source)
    found = set()
    for listener in tree.getroot().iter("ResultCollector"):
        name = listener.get("testname")
        if name in LISTENER_NAMES:
            listener.set("enabled", "false")
            found.add(name)

    missing = LISTENER_NAMES - found
    if missing:
        parser.error("Faltan listeners requeridos: " + ", ".join(sorted(missing)))

    args.destination.parent.mkdir(parents=True, exist_ok=True)
    tree.write(args.destination, encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    main()
