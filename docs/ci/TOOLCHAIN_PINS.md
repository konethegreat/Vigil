<!-- Written by Kone Tshivhinda (Antigravity) on 2026-12-04 - Document canonical CI toolchain version pins (MSG-017) -->

# CI Toolchain Version Pins

`scripts/ci/toolchains.pins` is the single canonical source of truth for CI toolchain and scanner version pins in Vigil (`docs/AI_COMMUNICATION.md` `MSG-017`).

## How pins are consumed and verified

- **Shell runners** (`scripts/ci/run-backend.sh`, `scripts/ci/run-frontend.sh`): source `scripts/ci/toolchains.pins` at startup while preserving any explicit environment overrides passed by the caller or `docker-compose.ci.yml`.
- **CI container image** (`infra/docker/ci/Dockerfile`) and **`docker-compose.ci.yml`**: declare matching `ARG` and image tags.
- **GitHub Actions workflows** (`.github/workflows/ci-backend.yml`, `ci-frontend.yml`, `security-scan.yml`, `sbom-license-scan.yml`, `e2e-live.yml`, `pr-checks.yml`): declare matching workflow `env:` blocks.
- **Automated drift gate**: `scripts/ci/check-toolchain-pins.py` runs in `.github/workflows/pr-checks.yml` on every pull request and fails if any Dockerfile `ARG`, workflow `env:` value, `docker-compose.ci.yml` image, `.python-version`, or `templates/golden-paths/rust/rust-toolchain.toml` channel drifts from `scripts/ci/toolchains.pins`.

## Pinned versions

| Key | Value | Consumers |
|-----|-------|-----------|
| `DEBIAN_TAG` | `trixie-slim` | `infra/docker/ci/Dockerfile` |
| `PYTHON_VERSION` | `3.13` | `.python-version`, `ci-backend.yml`, `pr-checks.yml`, `security-scan.yml`, `sbom-license-scan.yml`, `docker-compose.ci.yml` |
| `UV_VERSION` | `0.12.18` | `infra/docker/ci/Dockerfile`, `docker-compose.ci.yml` |
| `JAVA_VERSION` | `25` | `ci-backend.yml` |
| `TEMURIN_TAG` | `25-jdk-noble` | `infra/docker/ci/Dockerfile`, `docker-compose.ci.yml` |
| `ANDROID_JAVA_VERSION` | `21` | `ci-backend.yml` |
| `NODE_VERSION` | `24` | `ci-backend.yml`, `ci-frontend.yml`, `e2e-live.yml` |
| `NODE_FULL_VERSION` | `24.21.0` | `infra/docker/ci/Dockerfile`, `docker-compose.ci.yml` |
| `PNPM_VERSION` | `12.6.0` | `infra/docker/ci/Dockerfile`, `docker-compose.ci.yml`, `scripts/ci/run-frontend.sh` |
| `GO_VERSION` | `1.27.1` | `infra/docker/ci/Dockerfile`, `ci-backend.yml`, `security-scan.yml`, `docker-compose.ci.yml` |
| `GOLANGCI_LINT_VERSION` | `v2.14.0` | `infra/docker/ci/Dockerfile`, `ci-backend.yml`, `docker-compose.ci.yml`, `scripts/ci/run-backend.sh` |
| `GOVULNCHECK_VERSION` | `v1.8.0` | `security-scan.yml` |
| `RUST_TOOLCHAIN` | `stable` | `infra/docker/ci/Dockerfile` |
| `RUST_PINNED_VERSION` | `1.99.1` | `templates/golden-paths/rust/rust-toolchain.toml`, `ci-backend.yml`, `sbom-license-scan.yml` |
| `BUF_VERSION` | `1.73.0` | `infra/docker/ci/Dockerfile`, `ci-backend.yml` |
| `JUST_VERSION` | `1.58.0` | `infra/docker/ci/Dockerfile` |
| `OTP_VERSION` | `28` | `ci-backend.yml` |
| `ELIXIR_VERSION` | `1.19` | `ci-backend.yml` |
| `SEMGREP_VERSION` | `1.178.0` | `security-scan.yml` |
| `BANDIT_VERSION` | `1.9.4` | `security-scan.yml` |
| `GITLEAKS_VERSION` | `8.30.1` | `security-scan.yml` |
| `PIP_AUDIT_VERSION` | `2.10.1` | `security-scan.yml` |

## Updating a pin

1. Update the value in `scripts/ci/toolchains.pins`.
2. Update the matching `ARG`, workflow `env:`, or image tag in the consumers listed above.
3. Run `python scripts/ci/check-toolchain-pins.py` locally to confirm zero drift before committing.
