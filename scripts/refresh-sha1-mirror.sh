#!/usr/bin/env bash
# Publish a SHA-1 Git directory at .lab-sha1.git for the controller.
#
# Jenkins loads a Pipeline from SCM with JGit. JGit rejects SHA-256 object
# ids, so `file:///lab` fails with "mismatched algorithms: client sha1;
# server sha256" when this checkout is SHA-256. The host repository is not
# rewritten. Compose mounts the mirror over /lab/.git inside the lab
# containers only.

set -euo pipefail

unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX GIT_OBJECT_DIRECTORY \
    GIT_COMMON_DIR GIT_NAMESPACE GIT_DEFAULT_HASH GIT_CONFIG_COUNT \
    GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

mirror="${ROOT}/.lab-sha1.git"
format="$(git rev-parse --show-object-format)"

publish() {
    local src_git="$1"
    mkdir -p "${mirror}"
    find "${mirror}" -mindepth 1 -delete
    cp -a "${src_git}/." "${mirror}/"
    git --git-dir="${mirror}" config --unset core.worktree >/dev/null 2>&1 || true
    chmod -R a+rX "${mirror}"
}

if [[ "${format}" == "sha1" ]]; then
    publish "${ROOT}/.git"
    echo "SHA-1 mirror matches this repository (${mirror})."
    exit 0
fi

if [[ "${format}" != "sha256" ]]; then
    echo "Refusing to mirror unknown object format: ${format}" >&2
    exit 1
fi

if ! git symbolic-ref -q HEAD >/dev/null; then
    echo "Cannot mirror a detached HEAD. Check out the branch Jenkins should build." >&2
    exit 1
fi

branch="$(git symbolic-ref --short HEAD)"
mapfile -t refs < <(git for-each-ref --format='%(refname)' refs/heads refs/tags)
if [[ "${#refs[@]}" -eq 0 ]]; then
    echo "No local branches to mirror. Create a commit on ${branch} first." >&2
    exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "${tmp}"' EXIT

git fast-export --reencode=yes "${refs[@]}" > "${tmp}/stream"
git init -q -b "${branch}" --object-format=sha1 "${tmp}/sha1"
git -C "${tmp}/sha1" fast-import --quiet --force < "${tmp}/stream"
git -C "${tmp}/sha1" symbolic-ref HEAD "refs/heads/${branch}"

mkdir -p "${tmp}/old" "${tmp}/new"
git archive HEAD | tar -C "${tmp}/old" -xf -
git -C "${tmp}/sha1" archive HEAD | tar -C "${tmp}/new" -xf -
if ! diff -rq "${tmp}/old" "${tmp}/new" >/dev/null; then
    echo "Refusing to publish the SHA-1 mirror: file contents differ from HEAD." >&2
    diff -rq "${tmp}/old" "${tmp}/new" >&2 || true
    exit 1
fi

mirrored="$(git -C "${tmp}/sha1" rev-parse --show-object-format)"
if [[ "${mirrored}" != "sha1" ]]; then
    echo "Refusing to publish the SHA-1 mirror: format is ${mirrored}." >&2
    exit 1
fi

publish "${tmp}/sha1/.git"
echo "SHA-1 mirror updated at ${mirror}. Host repository remains ${format}."
echo "Jenkins will see different commit ids than git log on the host."
