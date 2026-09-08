#!/usr/bin/env python
"""
Inspect Swagger tags and path distribution for all 3 services.
Used to determine correct service classification logic.
"""

import sys
import json
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.swagger_parser import fetch_swagger_json, count_apis_from_spec, SWAGGER_URLS

def inspect_swagger():
    for service_name, url in SWAGGER_URLS.items():
        print(f"\n{'='*70}")
        print(f"SERVICE: {service_name}")
        print(f"URL: {url}")
        print(f"{'='*70}")
        try:
            spec = fetch_swagger_json(url)
            count, apis = count_apis_from_spec(spec)
            print(f"Total operations: {count}")

            # Collect all tags
            tag_counts = {}
            paths = spec.get("paths", {})
            for path, path_item in paths.items():
                for method_name, operation in path_item.items():
                    if method_name in {"get","post","put","patch","delete"}:
                        tags = operation.get("tags", ["(no tag)"])
                        for tag in tags:
                            tag_counts[tag] = tag_counts.get(tag, 0) + 1

            print(f"\nTags distribution:")
            for tag, cnt in sorted(tag_counts.items(), key=lambda x: -x[1]):
                print(f"  {tag:45} {cnt:4} APIs")

            # Show path prefixes
            prefix_counts = {}
            for api_op in apis:
                parts = api_op.split(" ", 1)
                if len(parts) == 2:
                    path = parts[1]
                    # Get first 3 path segments
                    segs = [s for s in path.split("/") if s]
                    prefix = "/" + "/".join(segs[:2]) if segs else "/"
                    prefix_counts[prefix] = prefix_counts.get(prefix, 0) + 1

            print(f"\nTop path prefixes:")
            for prefix, cnt in sorted(prefix_counts.items(), key=lambda x: -x[1])[:20]:
                print(f"  {prefix:45} {cnt:4} APIs")

        except Exception as e:
            print(f"  ERROR: {e}")

if __name__ == "__main__":
    inspect_swagger()
