#!/usr/bin/env python3
"""Synchronize a verified Android dependency commit into the release recipe, without publishing."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from recipe_pins import workflow_anchor

SOURCE = "generated/magicnet-android"
REPO = "LIghtJUNction/MagicNet"
ANDROID = "LIghtJUNction/magicnet-android"
SHA = r"[0-9a-f]{40}"
WORKFLOWS = (".github/workflows/exec.yml", ".github/workflows/android-kernelsu-acceptance.yml")


def require(value, message):
    if not value:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()


def api(path):
    return json.loads(gh("api", path))


def read(root, path):
    return (root / path).read_text()


def gitlink(root, ref, path):
    fields = git(root, "ls-tree", ref, "--", path).split()
    require(len(fields) == 4 and fields[:2] == ["160000", "commit"] and re.fullmatch(SHA, fields[2]),
            f"Invalid {path} pin")
    return fields[2]


def replace_exact(text, old, new, expected=1):
    require(text.count(old) == expected, f"Canonical dependency field changed: {old}")
    return text.replace(old, new)


def status_verified(sha):
    result = api(f"repos/{ANDROID}/commits/{sha}/status")
    status = next((item for item in result["statuses"] if item["context"] == "magicnet-dependencies"), None)
    return status is not None and status["state"] == "success"


def verified_workflows(source, anchor, candidate):
    for path in WORKFLOWS:
        require(git(source, "rev-parse", f"{anchor}:{path}") == git(source, "rev-parse", f"{candidate}:{path}"),
                "Reusable gate workflow changed; review and update release.yml explicitly")


def source_metadata(source, ref):
    rule = json.loads(git(source, "show", f"{ref}:rules-release.json"))
    require(rule["schema"] == 1 and re.fullmatch(r"rules-[0-9]{8}-[0-9a-f]{16}", rule["tag"])
            and re.fullmatch(r"[0-9a-f]{64}", rule["manifest_sha256"])
            and rule["recipe_commit"] == gitlink(source, ref, "rules"), "Invalid rule pin")
    core = gitlink(source, ref, "sing-box")
    version = git(source, "show", f"{ref}:sing-box.version")
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-(?:alpha|beta|rc)\.[0-9]+)?", version), "Invalid core version")
    return rule, core, version


def plan_files(root, source, old, candidate, anchor):
    old_rule, old_core, old_version = source_metadata(source, old)
    rule, core, version = source_metadata(source, candidate)
    require((old_rule, old_core) != (rule, core), "No changed rules or core")
    result = {}
    old_tree, tree = (git(source, "rev-parse", f"{ref}^{{tree}}") for ref in (old, candidate))
    for path in ("README.md", "README.en.md", "README.ru.md", "recipes/magicnet/BUILD_PROMPT.md", "recipes/magicnet/DEPENDENCIES.md"):
        result[path] = replace_exact(read(root, path), old, candidate)
    result["README.md"] = replace_exact(result["README.md"], f"\x60{old_core}\x60 / \x60{old_version}\x60", f"\x60{core}\x60 / \x60{version}\x60")
    dep = "recipes/magicnet/DEPENDENCIES.md"
    result[dep] = replace_exact(result[dep], old_tree, tree)
    result[dep] = replace_exact(result[dep], old_core, core)
    old_phrase = "gitlink、可复用工作流和三语 README 使用同一固定值"
    new_phrase = "gitlink 与三语 README 记录源码固定值；自动依赖更新仅复用内容完全一致的固定工作流"
    if old_phrase in result[dep]:
        result[dep] = replace_exact(result[dep], old_phrase, new_phrase)
    engine = "recipes/magicnet-packet-engine/BUILD_PROMPT.md"
    engine_text = read(root, engine)
    if old_core != core:
        result[engine] = replace_exact(engine_text, old_core, core)
        result[engine] = replace_exact(result[engine], f"LIghtJUNction.{old_core[:12]}", f"LIghtJUNction.{core[:12]}")
        if old_version != version:
            result[engine] = replace_exact(result[engine], old_version, version, 2)
        if re.search(r"已同步上游 testing `[0-9a-f]{40}`", result[engine]):
            result[engine] = re.sub(r"已同步上游 testing `[0-9a-f]{40}`",
                                   "通过 fork 的 magicnet-upstream-sync 验证", result[engine], count=1)
    for path, counts in ((dep, (1,1,1)), ("recipes/magicnet/BUILD_PROMPT.md", (1,0,0)),
                         ("recipes/magicnet-routing-policy/BUILD_PROMPT.md", (1,1,1)),
                         ("recipes/magicnet-routing-policy/POLICY_INVENTORY.md", (2,2,1))):
        text = result.get(path, read(root,path))
        for key, count in zip(("recipe_commit","tag","manifest_sha256"), counts):
            if count:
                text = replace_exact(text, old_rule[key], rule[key], count)
        result[path] = text
    result["dependency-release.json"] = json.dumps(
        {"schema": 1, "source_sha": candidate, "workflow_sha": anchor}, indent=2) + "\n"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    root = Path.cwd()
    source = root / SOURCE
    require(not git(root, "status", "--porcelain"), "Automatic release requires a clean checkout")
    old = gitlink(root, "HEAD", SOURCE)
    anchor = workflow_anchor(lambda p: read(root, p), old)
    # Fetch public source history, not a cross-repository write token.
    if git(source, "rev-parse", "--is-shallow-repository") == "true":
        git(source, "fetch", "--unshallow", "--no-tags", "origin", "main")
    else:
        git(source, "fetch", "--no-tags", "origin", "main")
    candidate = git(source, "rev-parse", "FETCH_HEAD")
    require(re.fullmatch(SHA, candidate), "Invalid source commit")
    changed = False
    if candidate != old and status_verified(candidate):
        git(source, "merge-base", "--is-ancestor", old, candidate)
        verified_workflows(source, anchor, candidate)
        files = plan_files(root, source, old, candidate, anchor)
        changed = True
        print(f"Verify automatic dependency update {old} -> {candidate}; gates: {anchor}")
        if not args.dry_run:
            for path, text in files.items():
                (root/path).write_text(text)
            git(source, "checkout", "--detach", candidate)
            git(root, "add", SOURCE, *files)
    else:
        print("No newer dependency commit with a successful refresh status")
        candidate = old
    # Reconcile only auto-selected source pins; never auto-publish a manual source update.
    binding_exists = (root / "dependency-release.json").is_file()
    release_needed = changed or binding_exists
    if release_needed:
        with tempfile.TemporaryDirectory(prefix="magicnet-published-source-") as temp:
            gh("release", "download", "--repo", REPO, "--pattern", "build-source.json", "--dir", temp)
            published = json.loads((Path(temp) / "build-source.json").read_text())
            require(published["repository"] == REPO and published["source_repository"] == ANDROID
                    and re.fullmatch(SHA, published["source_sha"]), "Invalid latest published source identity")
            release_needed = published["source_sha"] != candidate
    print(json.dumps({"changed": changed, "release_needed": release_needed, "source_sha": candidate}))
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a") as stream:
            stream.write(f"changed={str(changed and not args.dry_run).lower()}\n"
                         f"release_needed={str(release_needed and not args.dry_run).lower()}\nsource_sha={candidate}\n")


if __name__ == "__main__":
    main()

