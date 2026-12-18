"""Exercise the standalone Org launcher with People and stock Brain in a dev session."""

import argparse
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile
import time


ORG = Path(__file__).resolve().parents[1]
SLUG = "org-launcher-proof"


class Session:
    def __init__(self, cli, people, people_sha, root):
        self.cli, self.people, self.root = cli, people, root
        self.channel = {"stable": "stable", "nightly": "next"}[os.environ["LASTDB_CHANNEL"]]
        if self.channel != os.environ["PEOPLE_CHANNEL"]:
            raise RuntimeError("People came from the wrong Registry channel")
        # People comes from its App Registry release, which has no .git: the release names its commit.
        self.release_shas = {people: people_sha}
        self.links = root / ".local" / "bin"
        self.links.mkdir(mode=0o700, parents=True)
        for command in ("lastdb", "org"):
            (self.links / command).symlink_to(cli)
        self.env = {name: os.environ[name] for name in ("PATH", "LANG", "LC_ALL") if name in os.environ}
        # Older releases strip LASTDB_* from internal status calls, but preserve CI.
        self.env.update(CI="true", LASTDB_TELEMETRY="off")
        self.env.update(HOME=str(root), PATH=str(self.links) + os.pathsep + self.env.get("PATH", os.defpath),
                        GIT_TERMINAL_PROMPT="0", LASTSEEK_BIN=str(root / "absent-lastseek"))

    def dev(self, *args, input=None, check=True, timeout=150):
        result = subprocess.run([self.cli, "dev", *args], cwd=self.root, env=self.env, input=input,
                                text=True, capture_output=True, timeout=timeout)
        if check and result.returncode:
            raise RuntimeError(f"lastdb dev {args[0]} failed: {result.stderr.strip()[-1200:]}")
        return result

    def start(self):
        state = json.loads(self.dev("up", "--preset", "org", "--channel", self.channel,
                                    "--people-source", self.people,
                                    "--json", timeout=240).stdout)
        relay = state["relay"]
        if relay["kind"] != "local" or not relay["url"].startswith("http://127.0.0.1:"):
            raise RuntimeError("the operation requires its own loopback relay")
        self.homes = {node["name"]: Path(node["home"]) for node in state["nodes"]}

    def check_usage(self):
        # The owner is deliberately offline at the end of the operation.
        result = subprocess.run([self.cli, "--data-dir", self.homes["owner"], "telemetry", "status", "--json"],
                                cwd=self.root, env=self.env, capture_output=True, check=True, timeout=30)
        usage = json.loads(result.stdout)["usage"]
        if usage["enabled"] is not False or usage["install_id"] is not None:
            raise RuntimeError("Org owner must have usage disabled and no install ID")
        if any((home / "telemetry" / "install-id").exists() for home in self.homes.values()):
            raise RuntimeError("A temporary Org role created an install ID")
        print(f"Anonymous usage disabled. No install IDs on {len(self.homes)} temporary Org homes.")

    def install_checkout(self, role, source):
        """Register the manifest normally and give the dev launcher a local checkout."""
        self.dev("install", role, source)
        manifest = json.loads((source / "lastdb-app.json").read_text())
        app, version = manifest["app_id"], manifest["version"]
        sha = self.release_shas.get(source) or subprocess.check_output(
            ["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
        home = self.homes[role]
        # dev install registers the real grant and schemas. A local receipt in the
        # disposable session lets app run exercise the regular executable resolver.
        root = home.parent / "apps" / home.name / app
        root.resolve().relative_to(self.root.resolve())
        active = root / "versions" / sha
        active.mkdir(parents=True)
        (active / "source").symlink_to(source, target_is_directory=True)
        created = "1970-01-01T00:00:00Z"
        listing = {
            "app_id": app, "channel": self.channel, "app_version": version, "sha": sha,
            "source": manifest["source"], "api_version": manifest["app_api_version"], "lastdb_build": "local-dev",
            "publisher_account": "local-dev", "publisher_key": "", "publisher_sig": "",
            "status": "listed", "published_at": created,
            "access": {
                "read": {},
                "write": {},
                "extensions": manifest.get("access", {}).get("extensions", []),
            },
            # Keep the manifest's versioned declaration in this disposable
            # receipt. Dependency resolution has its own LastDB CI operation.
            "dependencies": manifest["dependencies"],
        }
        receipt = {
            "app_id": app, "sha": sha, "version": 1, "app_version": version, "channel": self.channel,
            "index": "local-dev", "trust": "local_checkout", "publisher": "local-dev",
            "consent_hash": "", "inactive": False, "installed_at_ms": 0, "listing": listing,
        }
        (active / "lastdb-app-install.json").write_text(json.dumps(receipt))
        (root / "current").symlink_to(Path("versions") / sha, target_is_directory=True)

    def install_brain(self, role):
        home = self.root / f"install-{role}"
        bin_dir = home / ".local" / "bin"
        bin_dir.mkdir(mode=0o700, parents=True)
        (bin_dir / "lastdb").symlink_to(self.cli)
        setup = ["exec", role, "--", "/usr/bin/env", f"HOME={home}", self.cli,
                 "setup", "--app", "brain", "--non-interactive",
                 "--env", "prod", "--channel", self.channel, "--json"]
        result = self.dev(*setup, check=False, timeout=300)
        plan = re.search(r"--accept-dependency-plan ([0-9a-f]{64})", result.stderr)
        if result.returncode and plan:
            # Brain's release brings dependencies. Log the plan setup showed, then accept
            # exactly that plan on this throwaway node; a different plan fails again.
            print(f"brain dependency plan for {role}: {plan.group(1)}")
            print(result.stdout.strip()[-4000:])
            result = self.dev(*setup, "--accept-dependency-plan", plan.group(1), check=False, timeout=300)
        if result.returncode:
            raise RuntimeError(f"lastdb dev exec failed: {result.stderr.strip()[-1200:]}")

        # Verify the installed release, including its signed listing, in this role's app root.
        node = self.homes[role]
        receipt_path = node.parent / "apps" / node.name / "brain/current/lastdb-app-install.json"
        receipt = json.loads(receipt_path.read_text())
        listing = receipt["listing"]
        if (receipt["channel"] != self.channel or listing["channel"] != self.channel
                or listing["app_id"] != "brain" or receipt["sha"] != listing["sha"]):
            raise RuntimeError("Brain receipt differs from the requested Registry release")
        print(f"Installed Brain {listing['app_version']} on {self.channel} for {role}")

    def people_cli(self, role, *args, **options):
        return self.dev("exec", role, "--", self.cli, "app", "run", "people", "people", *args, **options)

    def people_json(self, role, *args):
        return json.loads(self.people_cli(role, *args).stdout)

    def brain(self, role, scope, *args, **options):
        if scope is None:
            return self.dev("exec", role, "--", self.cli, "app", "run", "brain", "brain", *args, **options)
        return self.dev("exec", role, "--", self.links / "org", scope, "brain", *args, **options)

    def contact(self, role):
        """The role's node key and its contact file, from `people contact` on the running node.

        People signs the contact as the installed `people` app, so the role needs
        People installed and its daemon running.
        """
        target = self.root / f"{role}.contact"
        made = self.people_json(role, "contact", "--out", target)
        key = made.get("nodeKey")
        if (not isinstance(key, str) or not re.fullmatch(r"[0-9a-f]{64}", key)
                or made.get("out") != str(target) or not target.read_text(encoding="ascii").strip()):
            raise RuntimeError(f"People did not make a contact for {role}")
        return key, target


def refused(result, expected):
    if result.returncode == 0 or expected not in result.stderr:
        raise RuntimeError(f"expected refusal {expected!r}, got {result.stderr.strip()[-600:]!r}")


def wait_for(description, action):
    deadline = time.monotonic() + 120
    while True:
        result = action()
        if result.returncode == 0:
            return result
        if time.monotonic() >= deadline:
            raise RuntimeError(f"timed out waiting for {description}: {result.stderr.strip()[-300:]}")
        time.sleep(1)


def note(body):
    return f"---\ntype: concept\ntitle: Org launcher proof\n---\n{body}\n"


def require_note(session, role, scope, slug, expected):
    result = session.brain(role, scope, "get", slug, "--type", "concept", "--json")
    if json.loads(result.stdout)["body"] != expected:
        raise RuntimeError(f"{role} read a different note in {scope or 'personal'}")


def exercise_owner(session):
    run = session.people_json
    session.install_checkout("owner", ORG)
    # A missing current path may fail canonicalization before LastDB can read the receipt.
    owner = session.homes["owner"]
    try:
        (owner.parent / "apps" / owner.name / "people/current").lstat()
    except FileNotFoundError:
        pass
    else:
        raise RuntimeError("expected a fresh owner without an active People release")
    direct = session.people_cli("owner", "db", "app-binding", "--", "work", "brain", check=False)
    error = direct.stderr.strip()
    if direct.returncode == 0 or not ("app 'people' is not installed" in error
                                      or error == "error: No such file or directory (os error 2)"):
        raise RuntimeError("LastDB did not refuse the absent People launcher")
    refused(session.brain("owner", "work", "get", SLUG, check=False), "org: " + " ".join(error.split()))
    session.install_checkout("owner", session.people)
    session.install_brain("owner")
    refused(session.brain("owner", "work", "get", SLUG, check=False), "work has no binding")

    work = run("owner", "db", "create", "work", "--org")
    if (work.get("state") != "ready" or (work.get("may") or {}).get("grant") is not True
            or "policy" in work):
        raise RuntimeError("People did not create a ready grant-controlled owner database")
    family = run("owner", "db", "create", "family", "--org")
    for database, alias in ((work, "work"), (family, "home")):
        args = ("db", "attach-app", database["id"], "brain", "--org", alias)
        binding = run("owner", *args)
        if binding["databaseId"] != database["id"] or run("owner", *args) != binding:
            raise RuntimeError("People did not keep the exact database binding")
    conflict = session.people_cli("owner", "db", "attach-app", family["id"], "brain",
                                  "--org", "work", check=False)
    refused(conflict, "work already has a different binding for brain")

    notes = ((None, "Personal note"), ("work", "Work note"), ("home", "Family note"))
    for scope, value in notes:
        session.brain("owner", scope, "init")
        session.brain("owner", scope, "put", SLUG, input=note(value))
        require_note(session, "owner", scope, SLUG, value)
    session.dev("stop", "owner")
    session.dev("start", "owner")
    for scope, value in notes:
        require_note(session, "owner", scope, SLUG, value)

    print("Standalone Org resolved People bindings and kept the same Brain slug separate across personal and two Org databases, before and after restart.")
    return work


def exercise_members(session, work):
    run = session.people_json
    owner_key, _ = session.contact("owner")
    for role, grant in (("writer", "write"), ("reader", "read")):
        session.install_checkout(role, session.people)
        session.install_checkout(role, ORG)
        session.install_brain(role)
        key, path = session.contact(role)
        run("owner", "person", "add", role, "--node-key", key, "--contact", path)
        run("owner", "grant", "set", work["id"], key, "--role", grant, "--apply")
        receipt = session.root / f"{role}.consent"
        run("owner", "invite", work["id"], key, "--out", receipt)
        joined = run(role, "db", "accept", receipt, "--publisher", owner_key, "--name", "work")
        attached = wait_for(f"{role} to receive the Brain schemas",
                            lambda: session.people_cli(role, "db", "attach-app", "work", "brain", check=False))
        if joined["id"] != work["id"] or json.loads(attached.stdout)["databaseId"] != work["id"]:
            raise RuntimeError(f"{role} bound Brain to a different database")
        session.brain(role, "work", "init")

    session.dev("stop", "owner")
    if session.dev("exec", "owner", "--", "true", check=False).returncode == 0:
        raise RuntimeError("the owner is still running")
    slug, value = "org-member-proof", "Shared from the writer"
    session.brain("writer", "work", "put", slug, input=note(value))
    wait_for("the reader to see the member's note",
             lambda: session.brain("reader", "work", "get", slug, "--type", "concept", "--json", check=False))
    require_note(session, "reader", "work", slug, value)
    result = session.brain("reader", "work", "put", slug + "-denied", input=note(value), check=False)
    if result.returncode == 0:
        raise RuntimeError("a read-only member could publish a note")
    session.dev("stop", "reader")
    session.dev("start", "reader")
    require_note(session, "reader", "work", slug, value)
    print("A write grant let stock Brain publish directly with the owner offline. A reader saw it after restart and was refused on write.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--people", type=Path, required=True, help="extracted People release")
    parser.add_argument("--people-sha", required=True, help="source commit the signed People listing names")
    args = parser.parse_args()
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("run this product operation in CI")
    with tempfile.TemporaryDirectory(prefix="o-", dir="/tmp") as directory:
        session = Session(args.cli.resolve(strict=True), args.people.resolve(strict=True), args.people_sha,
                          Path(directory))
        try:
            session.start()
            session.check_usage()
            exercise_members(session, exercise_owner(session))
            session.check_usage()
        finally:
            session.dev("down", "--delete")


if __name__ == "__main__":
    main()
