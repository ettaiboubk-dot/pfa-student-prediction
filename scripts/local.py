import sys, getpass, json, os, secrets, subprocess, time, urllib.request
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])
def compose(*args):
    subprocess.run(["docker", "compose", *args], check=True)

def verify(path, body=None):
    url = "http://127.0.0.1:18080" + path
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=8) as response:
        return response.read()

if __name__ == "__main__":
    env = Path(".env")
    if not env.exists():
        with env.open("x", encoding="ascii") as f:
            for key in ("MYSQL_PASSWORD", "MYSQL_ROOT_PASSWORD", "SECRET_KEY"):
                print(key + "=" + secrets.token_hex(32), file=f)
    print("Compte local admin@example.org. Reutiliser le meme mot de passe aux prochains lancements.")
    pwd = getpass.getpass("Mot de passe local (12 a 72 octets) : ")
    if not 12 <= len(pwd.encode()) <= 72:
        raise SystemExit("Longueur incorrecte")
    os.environ.update(ADMIN_EMAIL="admin@example.org", ADMIN_PASSWORD=pwd)
    compose("config", "--quiet")
    options = ["-d", "--wait", "--wait-timeout", "240"]
    offline = "--offline" in sys.argv
    if offline:
        print("Mode hors ligne : images locales potentiellement anciennes.")
        try:
            compose("up", "--no-build", "--pull", "never", *options)
        except subprocess.CalledProcessError:
            raise SystemExit("Demarrage hors ligne impossible. Voir le message Docker ci-dessus.")
    else:
        compose("up", "--build", *options)
    for attempt in range(15):
        try:
            verify("/")
            info = json.loads(verify("/api/health/ready"))
            if offline and info == {"status": "ok"}:
                spec = json.loads(verify("/api/openapi.json"))
                if spec.get("info", {}).get("title") != "PFA Student Prediction API":
                    raise SystemExit("API inattendue")
                print("Ancienne version API detectee. Reconstruction necessaire apres reconnexion.")
                break
            if info.get("service") != "pfa-student" or info.get("status") != "ok":
                raise SystemExit("Service inattendu sur le port 18080")
            break
        except OSError:
            if attempt == 14:
                raise
            time.sleep(2)
    result = json.loads(verify("/api/auth/login", {"email": os.environ["ADMIN_EMAIL"], "password": pwd}))
    if not result.get("access_token"):
        raise SystemExit("Echec de connexion")
    print("OK : interface, API, MySQL et connexion. http://localhost:18080")
