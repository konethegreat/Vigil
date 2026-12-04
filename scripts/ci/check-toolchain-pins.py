#!/usr/bin/env python3
# Written by Kone Tshivhinda (Antigravity) on 2026-12-04 - Verify CI toolchain pins match scripts/ci/toolchains.pins (MSG-017)
"""Verify that CI toolchain version pins stay consistent across the repository.

Canonical source of truth: scripts/ci/toolchains.pins.
Checked targets:
  - infra/docker/ci/Dockerfile
  - .github/workflows/*.yml
  - docker-compose.ci.yml
  - .python-version
  - templates/golden-paths/rust/rust-toolchain.toml

Standard library only; Python 3.10+.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLCHAINS_ENV = ROOT / "scripts" / "ci" / "toolchains.pins"


def parse_env_file(path: Path) -> dict[str, str]:
    pins: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        pins[key.strip()] = val.strip().strip('"').strip("'")
    return pins


def check_match(
    errors: list[str],
    label: str,
    actual: str | None,
    expected: str,
) -> None:
    if actual != expected:
        errors.append(f"{label}: expected {expected!r}, found {actual!r}")


def extract_regex(text: str, pattern: str) -> str | None:
    match = re.search(pattern, text, re.MULTILINE)
    return match.group(1) if match else None


def main() -> int:
    if not TOOLCHAINS_ENV.is_file():
        print(f"ERROR: missing canonical pin file: {TOOLCHAINS_ENV}", file=sys.stderr)
        return 2

    pins = parse_env_file(TOOLCHAINS_ENV)
    errors: list[str] = []

    # 1. infra/docker/ci/Dockerfile
    dockerfile = (ROOT / "infra" / "docker" / "ci" / "Dockerfile").read_text(encoding="utf-8")
    docker_map = {
        "DEBIAN_TAG": "DEBIAN_TAG",
        "TEMURIN_TAG": "TEMURIN_TAG",
        "GO_VERSION": "GO_VERSION",
        "NODE_VERSION": "NODE_FULL_VERSION",
        "UV_VERSION": "UV_VERSION",
        "BUF_VERSION": "BUF_VERSION",
        "PNPM_VERSION": "PNPM_VERSION",
        "JUST_VERSION": "JUST_VERSION",
        "GOLANGCI_LINT_VERSION": "GOLANGCI_LINT_VERSION",
        "RUST_TOOLCHAIN": "RUST_TOOLCHAIN",
    }
    for arg_name, pin_key in docker_map.items():
        actual = extract_regex(dockerfile, rf"^ARG\s+{re.escape(arg_name)}=([^\s#]+)")
        check_match(errors, f"infra/docker/ci/Dockerfile ARG {arg_name}", actual, pins[pin_key])

    # 2. .github/workflows/ci-backend.yml
    ci_backend = (ROOT / ".github" / "workflows" / "ci-backend.yml").read_text(encoding="utf-8")
    for key in (
        "PYTHON_VERSION",
        "JAVA_VERSION",
        "NODE_VERSION",
        "ANDROID_JAVA_VERSION",
        "GO_VERSION",
        "GOLANGCI_LINT_VERSION",
        "OTP_VERSION",
        "ELIXIR_VERSION",
        "BUF_VERSION",
    ):
        actual = extract_regex(ci_backend, rf'^\s+{re.escape(key)}:\s*"([^"]+)"')
        check_match(errors, f".github/workflows/ci-backend.yml env.{key}", actual, pins[key])

    # 3. .github/workflows/ci-frontend.yml
    ci_frontend = (ROOT / ".github" / "workflows" / "ci-frontend.yml").read_text(encoding="utf-8")
    check_match(
        errors,
        ".github/workflows/ci-frontend.yml env.NODE_VERSION",
        extract_regex(ci_frontend, r'^\s+NODE_VERSION:\s*"([^"]+)"'),
        pins["NODE_VERSION"],
    )

    # 4. .github/workflows/security-scan.yml
    sec_scan = (ROOT / ".github" / "workflows" / "security-scan.yml").read_text(encoding="utf-8")
    for key in (
        "PYTHON_VERSION",
        "SEMGREP_VERSION",
        "BANDIT_VERSION",
        "GITLEAKS_VERSION",
        "PIP_AUDIT_VERSION",
        "GOVULNCHECK_VERSION",
        "GO_VERSION",
    ):
        actual = extract_regex(sec_scan, rf'^\s+{re.escape(key)}:\s*"([^"]+)"')
        check_match(errors, f".github/workflows/security-scan.yml env.{key}", actual, pins[key])

    # 5. .github/workflows/sbom-license-scan.yml
    sbom = (ROOT / ".github" / "workflows" / "sbom-license-scan.yml").read_text(encoding="utf-8")
    for key in ("PYTHON_VERSION", "RUST_PINNED_VERSION"):
        actual = extract_regex(sbom, rf'^\s+{re.escape(key)}:\s*"([^"]+)"')
        check_match(errors, f".github/workflows/sbom-license-scan.yml env.{key}", actual, pins[key])

    # 6. .github/workflows/e2e-live.yml
    e2e = (ROOT / ".github" / "workflows" / "e2e-live.yml").read_text(encoding="utf-8")
    check_match(
        errors,
        ".github/workflows/e2e-live.yml env.NODE_VERSION",
        extract_regex(e2e, r'^\s+NODE_VERSION:\s*"([^"]+)"'),
        pins["NODE_VERSION"],
    )

    # 7. .github/workflows/pr-checks.yml
    pr_checks = (ROOT / ".github" / "workflows" / "pr-checks.yml").read_text(encoding="utf-8")
    check_match(
        errors,
        ".github/workflows/pr-checks.yml python-version",
        extract_regex(pr_checks, r'^\s+python-version:\s*"([^"]+)"'),
        pins["PYTHON_VERSION"],
    )

    # 8. docker-compose.ci.yml
    compose_ci = (ROOT / "docker-compose.ci.yml").read_text(encoding="utf-8")
    check_match(
        errors,
        "docker-compose.ci.yml GOLANGCI_LINT_VERSION",
        extract_regex(compose_ci, r"^\s+GOLANGCI_LINT_VERSION:\s*([^\s#]+)"),
        pins["GOLANGCI_LINT_VERSION"],
    )
    check_match(
        errors,
        "docker-compose.ci.yml PNPM_VERSION",
        extract_regex(compose_ci, r'^\s+PNPM_VERSION:\s*"([^"]+)"'),
        pins["PNPM_VERSION"],
    )
    check_match(
        errors,
        "docker-compose.ci.yml ci-frontend node image",
        extract_regex(compose_ci, r"^\s+image:\s*node:([0-9.]+)-"),
        pins["NODE_FULL_VERSION"],
    )
    check_match(
        errors,
        "docker-compose.ci.yml ci-python uv image",
        extract_regex(compose_ci, r"^\s+image:\s*ghcr\.io/astral-sh/uv:([0-9.]+)-python"),
        pins["UV_VERSION"],
    )
    check_match(
        errors,
        "docker-compose.ci.yml ci-java temurin image",
        extract_regex(compose_ci, r"^\s+image:\s*eclipse-temurin:([^\s#]+)"),
        pins["TEMURIN_TAG"],
    )
    check_match(
        errors,
        "docker-compose.ci.yml ci-go golang image",
        extract_regex(compose_ci, r"^\s+image:\s*golang:([0-9.]+)-"),
        pins["GO_VERSION"],
    )

    # 9. .python-version
    py_ver = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    check_match(errors, ".python-version", py_ver, pins["PYTHON_VERSION"])

    # 10. templates/golden-paths/rust/rust-toolchain.toml
    rust_toml = (ROOT / "templates" / "golden-paths" / "rust" / "rust-toolchain.toml").read_text(
        encoding="utf-8"
    )
    check_match(
        errors,
        "templates/golden-paths/rust/rust-toolchain.toml channel",
        extract_regex(rust_toml, r'^channel\s*=\s*"([^"]+)"'),
        pins["RUST_PINNED_VERSION"],
    )

    if errors:
        print("CI toolchain pin drift detected (canonical: scripts/ci/toolchains.pins):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OK: all CI toolchain pins match scripts/ci/toolchains.pins ({len(pins)} pins checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
