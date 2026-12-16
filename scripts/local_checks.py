"""Build and verify local images and observability. Only loopback UI ports."""
import base64
import getpass
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import time
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
COMPOSE = ["docker", "compose", "-f", "docker-compose.yml", "-f", "monitoring/local.yaml"]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def run(*cmd, **kwargs):
    return subprocess.run(cmd, check=True, **kwargs)


def request(url, auth=None):
    headers = {"Authorization": "Basic " + auth} if auth else {}
    with opener.open(urllib.request.Request(url, headers=headers), timeout=6) as r:
        return json.load(r)


def ready(auth):
    for uid in ["pfa-application", "pfa-mysql"]:
        doc = request("http://127.0.0.1:13000/api/dashboards/uid/" + uid, auth)
        if not doc["dashboard"]["panels"]:
            return False
    for expr in ['up{job="pfa-api"}', 'mysql_up', 'sum(pfa_http_requests_total)']:
        url = "http://127.0.0.1:19090/api/v1/query?" + urllib.parse.urlencode({"query": expr})
        data = request(url)["data"]["result"]
        if not data or float(data[0]["value"][1]) < 1:
            return False
    return True


def main():
    run("docker", "info", stdout=subprocess.DEVNULL)
    if not Path(".env").exists():
        raise SystemExit("Initialiser le projet avec scripts/local.py avant cette verification.")
    scanner = shutil.which("trivy") or str(ROOT.parent / "tools/trivy/trivy.exe")
    run(scanner, "--version")
    print("La saisie reste invisible. Validez chaque mot de passe avec Entree.")
    app = getpass.getpass("Mot de passe PredictEdu existant : ")
    while not app:
        app = getpass.getpass("PredictEdu vide. Retapez votre mot de passe existant : ")
    password = getpass.getpass("Mot de passe Grafana local (12 caracteres minimum, conserver) : ")
    while len(password) < 12:
        password = getpass.getpass("Grafana trop court. Retapez au moins 12 caracteres : ")
    db = secrets.token_hex(32)
    os.environ.update(ADMIN_EMAIL="admin@example.org", ADMIN_PASSWORD=app,
                      GRAFANA_PASSWORD=password, EXPORTER_PASSWORD=db)
    run(*COMPOSE, "config", "--quiet")
    run(*COMPOSE, "build", "api", "web")
    report = ROOT.parent / "rapports"
    report.mkdir(exist_ok=True)
    failures = []
    for name in ["api", "web"]:
        image = "pfa-examen-" + name
        path = report / (name + ".json")
        cmd = [scanner, "image", "--image-src", "docker", "--scanners", "vuln,secret",
               "--severity", "HIGH,CRITICAL", "--format", "json", "--output", str(path),
               "--exit-code", "1", image]
        result = subprocess.run(cmd)
        if result.returncode:
            failures.append(name)
        else:
            print("Trivy OK", image)
    if failures:
        raise SystemExit("Scan bloque pour " + ", ".join(failures) + ". Aucun nouveau deploiement.")
    run(*COMPOSE, "up", "-d", "--no-build", "--wait", "--wait-timeout", "240", "mysql", "api", "web")
    sql = ("CREATE USER IF NOT EXISTS 'pfa_metrics'@'%' IDENTIFIED BY '" + db + "';"
           "ALTER USER 'pfa_metrics'@'%' IDENTIFIED BY '" + db + "' WITH MAX_USER_CONNECTIONS 3;"
           "GRANT PROCESS, REPLICATION CLIENT ON *.* TO 'pfa_metrics'@'%';"
           "GRANT SELECT ON performance_schema.* TO 'pfa_metrics'@'%';")
    run(*COMPOSE, "exec", "-T", "mysql", "sh", "-c",
        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot', input=sql.encode(),
        stderr=subprocess.DEVNULL)
    run(*COMPOSE, "up", "-d", "--no-deps", "mysql-exporter", "prometheus", "grafana")
    auth = base64.b64encode(("admin:" + password).encode()).decode()
    for _ in range(45):
        try:
            if ready(auth):
                print("API et MySQL collectes. Tableaux Grafana presents sur http://127.0.0.1:13000")
                return
        except (OSError, KeyError, ValueError):
            pass
        time.sleep(3)
    raise SystemExit("Verifier les cibles Prometheus et le compte Grafana initial.")


if __name__ == "__main__":
    main()
