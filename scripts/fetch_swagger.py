"""
Fetch Swagger JSON specs from both services and extract endpoint lists.
"""
import json
import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

URLS = {
    "settings": "https://pickpro-settings-service-qa.azurewebsites.net/swagger/v1/swagger.json",
    "orders":   "https://pickpro-order-service-qa.azurewebsites.net/swagger/v1/swagger.json",
}

for name, url in URLS.items():
    try:
        req = urllib.request.urlopen(url, context=ctx, timeout=30)
        data = req.read()
        out = f"reports/{name}_swagger.json"
        with open(out, "wb") as f:
            f.write(data)
        spec = json.loads(data)
        paths = spec.get("paths", {})
        print(f"\n=== {name.upper()} SERVICE ({len(paths)} paths) ===")
        for path, methods in sorted(paths.items()):
            for method in sorted(methods.keys()):
                if method in ("get","post","put","patch","delete"):
                    print(f"  {method.upper():7} {path}")
    except Exception as e:
        print(f"ERROR fetching {name}: {e}")
