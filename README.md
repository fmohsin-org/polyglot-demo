# polyglot-demo

Test repository for Endor Labs scanning. It has three small services, one each in Java, Python and Go.
Each service pins **intentionally outdated open-source dependencies with known CVEs**, so findings show up in a scan.
The code also calls into those libraries, so reachability analysis has call paths to follow.

The Python service also exposes an order API. Callers present a bearer token matched to an `ORDER_AUTH_<USER>` environment credential. `GET /api/orders` returns only that user's orders. `GET` and `PATCH /api/orders/<order_id>` load and update an order only when that user owns it. Requests without a matching credential are rejected.

> Do not deploy this code anywhere. It exists only for scan testing.

| Service | Build tool | Manifest | Notable vulnerable deps |
|---|---|---|---|
| `java-service` | Maven (JDK 17) | `pom.xml` | log4j-core 2.14.1, jackson-databind 2.9.10.1, commons-text 1.9, commons-collections 3.2.1, guava 29.0-jre, snakeyaml 1.30, junit 4.12 |
| `python-service` | pip | `requirements.txt` | flask 2.3.0, werkzeug 2.3.6, jinja2 3.1.2, requests 2.31.0, urllib3 1.26.5, certifi 2022.12.7, idna 3.6 |
| `go-service` | Go modules | `go.mod` | gin 1.9.0, dgrijalva/jwt-go 3.2.0, gopkg.in/yaml.v2 2.2.7, logrus 1.8.1 |

## Build

```bash
./build.sh
```

Or build one service at a time:

```bash
cd java-service   && mvn package
cd python-service && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd go-service     && go build ./...
```

## Scan with endorctl

```bash
endorctl init                      # authenticate once
endorctl scan --path . --namespace <your-namespace>
# include call-graph reachability:
endorctl scan --path . --namespace <your-namespace> --quick-scan=false
```

For Python, endorctl uses the active virtualenv if there is one. Activate it before scanning:
`source python-service/.venv/bin/activate`.
