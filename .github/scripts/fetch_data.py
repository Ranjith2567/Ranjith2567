#!/usr/bin/env python3

import json
import os
import sys
import urllib.request
import urllib.error

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")

API_BASE = "https://api.github.com"


def github_api(endpoint):
    url = f"{API_BASE}/{endpoint}"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Ranjith2567-Profile",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    request = urllib.request.Request(
        url,
        headers=headers
    )

    try:
        with urllib.request.urlopen(
            request, timeout=30
        ) as response:
            return json.loads(
                response.read().decode("utf-8")
            )

    except urllib.error.HTTPError as error:
        print(f"GitHub API error: {error.code} - {url}")

    except Exception as error:
        print(f"Request failed: {error}")

    return None


def normalize_repo(repo):
    return (
        repo.strip()
        .replace("https://github.com/", "")
        .replace("http://github.com/", "")
        .removesuffix("/")
        .removesuffix(".git")
    )


def fetch_project(project):

    repo = normalize_repo(project.get("repo", ""))

    print(f"Fetching: {repo}")

    repo_data = github_api(f"repos/{repo}")
    languages = github_api(f"repos/{repo}/languages")

    merged = dict(project)

    merged["repo"] = repo

    if repo_data:
        merged["stars"] = repo_data.get(
            "stargazers_count", 0
        )

        merged["pushed_at"] = repo_data.get(
            "pushed_at", ""
        )

        merged["forks"] = repo_data.get(
            "forks_count", 0
        )

        merged["language"] = repo_data.get(
            "language", ""
        )

        if not merged.get("description"):
            merged["description"] = (
                repo_data.get("description") or ""
            )

    else:
        merged["stars"] = 0
        merged["pushed_at"] = ""
        merged["forks"] = 0
        merged["language"] = ""

    merged["languages"] = languages or {}

    print(f"Completed: {project.get('name', repo)}")

    return merged


def main():

    source = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "projects.json"
    )

    output = (
        sys.argv[2]
        if len(sys.argv) > 2
        else "merged.json"
    )

    with open(source, "r", encoding="utf-8") as file:
        projects = json.load(file)

    merged_projects = []

    for project in projects:
        merged_projects.append(
            fetch_project(project)
        )

    with open(output, "w", encoding="utf-8") as file:
        json.dump(
            merged_projects,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("-" * 50)
    print(f"Total projects: {len(merged_projects)}")
    print(f"Output generated: {output}")
    print("-" * 50)


if __name__ == "__main__":
    main()