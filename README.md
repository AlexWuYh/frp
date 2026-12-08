# frp

![Docker Image Version](https://img.shields.io/docker/v/wuuyh/frps)
![Docker Image Size](https://img.shields.io/docker/image-size/wuuyh/frps/latest)
![Docker Pulls](https://img.shields.io/docker/pulls/wuuyh/frps)
![Docker Stars](https://img.shields.io/docker/stars/wuuyh/frps)

![Docker Image Version](https://img.shields.io/docker/v/wuuyh/frpc)
![Docker Image Size](https://img.shields.io/docker/image-size/wuuyh/frpc/latest)
![Docker Pulls](https://img.shields.io/docker/pulls/wuuyh/frpc)
![Docker Stars](https://img.shields.io/docker/stars/wuuyh/frpc)

Docker Images for Frp Based on Alpine and Debian.

(amd64, arm32v5, arm32v6, arm32v7, arm64v8, i386, ppc64le, riscv64, s390x)

### [Documentation](https://gofrp.org/en/)

### [中文文档](https://gofrp.org/zh-cn/docs/)

## Usage

### Basic

```bash
docker run --restart=always --network host -d -v /etc/frp/frps.toml:/etc/frp/frps.toml --name frps wuuyh/frps
docker run --restart=always --network host -d -v /etc/frp/frpc.toml:/etc/frp/frpc.toml --name frpc wuuyh/frpc
```

### Alpine

```bash
docker run --restart=always --network host -d -v /etc/frp/frps.toml:/etc/frp/frps.toml --name frps wuuyh/frps:alpine
docker run --restart=always --network host -d -v /etc/frp/frpc.toml:/etc/frp/frpc.toml --name frpc wuuyh/frpc:alpine
```

### Debian

```bash
docker run --restart=always --network host -d -v /etc/frp/frps.toml:/etc/frp/frps.toml --name frps wuuyh/frps:debian
docker run --restart=always --network host -d -v /etc/frp/frpc.toml:/etc/frp/frpc.toml --name frpc wuuyh/frpc:debian
```

```bash
docker run --restart=always --network host -d -v /etc/frp/frps.toml:/etc/frp/frps.toml --name frps wuuyh/frps:trixie
docker run --restart=always --network host -d -v /etc/frp/frpc.toml:/etc/frp/frpc.toml --name frpc wuuyh/frpc:trixie
```

## Quick reference

- Where to file issues:

[https://github.com/wuuyh/frp/issues](https://github.com/wuuyh/frp/issues)

- Where to join discussions:

[https://github.com/wuuyh/frp/discussions](https://github.com/wuuyh/frp/discussions)

- Maintained by:

wuuyh

- Supported architectures: ([more info](https://github.com/docker-library/official-images#architectures-other-than-amd64))

Alpine (linux/386,linux/amd64,linux/arm/v6,linux/arm/v7,linux/arm64,linux/ppc64le,linux/riscv64,linux/s390x)

Debian (linux/386,linux/amd64,linux/arm/v5,linux/arm/v7,linux/arm64,linux/riscv64,linux/ppc64le,linux/s390x)

- Supported Tags:

Alpine:

    - latest
    - 0.72-alpine3.23
    - 0.72.0-alpine3.23
    - 0.72-alpine
    - 0.72.0-alpine
    - alpine3.23
    - alpine
    - 0.72
    - 0.72.0

Debian:

    - trixie
    - debian
    - 0.72-trixie
    - 0.72.0-trixie
    - 0.72-debian
    - 0.72.0-debian

## Base Images

> `:latest` (and untagged `wuuyh/frps` / `wuuyh/frpc`) points to the **Alpine** build. The Debian variant has no `:latest` — pull it explicitly with `:trixie` or `:debian`.

| Variant | Builder Stage               | Runtime Stage    |
|---------|-----------------------------|------------------|
| Alpine  | `golang:1.26-alpine3.23`    | `alpine:3.23.2`  |
| Debian  | `golang:1.26-trixie`        | `debian:trixie`  |

The table shows the local Dockerfile defaults. CI reads the selected upstream
release's `go.mod` and passes its Go major/minor version as `GOLANG_VERSION`.
The Debian builder uses Node.js 24 from `node:24-trixie-slim` for the web assets;
the final runtime image contains neither Node.js nor Go.

### Bumping base image versions

- **Alpine** — update the runtime `FROM` and builder's Alpine suffix in `alpine/{frpc,frps}/Dockerfile`. When changing the Alpine minor version, also update its tag aliases in `.github/workflows/publish.yml`.
- **Debian** — the `debian:trixie` runtime tag tracks Debian 13. When changing the Debian release, update both Dockerfiles and their corresponding aliases in `.github/workflows/publish.yml`.
- **Go** — local builds use the `ARG GOLANG_VERSION` default in each Dockerfile; CI resolves the version from upstream automatically. That Go version's image must be available for the selected Alpine/Debian base.

> Go's Docker Hub tags don't always ship the latest patch on every base. If a build fails with `image: not found`, verify the requested Go version is still being published for that base on the [golang tags page](https://hub.docker.com/_/golang/tags).

## Automatic source builds and Docker Hub publishing

`.github/workflows/publish.yml` builds the four combinations of Alpine/Debian
and frpc/frps. It resolves one stable release from `fatedier/frp` for all jobs,
downloads that release's source during the Docker build, builds the web assets
and Go binary, and publishes multi-platform images to Docker Hub.

Configure these repository settings under **Settings → Secrets and variables → Actions**:

| Setting | Kind | Purpose |
|---------|------|---------|
| `DOCKER_HUB_USERNAME` | Secret | Docker Hub login username |
| `DOCKER_HUB_TOKEN` | Secret | Access token with Read & Write access to both image repositories |
| `DOCKER_HUB_DESCRIPTION_TOKEN` | Secret, optional | Admin-scoped Docker Hub token used only to synchronize the README description |
| `DOCKER_HUB_NAMESPACE` | Variable, optional | Target username/organization; defaults to `wuuyh` |

Create `frpc` and `frps` repositories in that namespace and grant the token's
account permission to push to both. The README synchronization workflow uses
the same namespace variable when `DOCKER_HUB_DESCRIPTION_TOKEN` is configured.
That token needs Docker Hub admin scope; the image-push token does not.

The workflow runs daily at **03:17 Asia/Shanghai (19:17 UTC)**, on pushes to
`main` and development branches, on matching release tags, and manually.
Only the default branch and release tags publish images. Pull requests and
development branches compile `linux/amd64` without logging in to Docker Hub;
publishing runs build all listed architectures.

Every scheduled/default-branch build of the latest upstream release refreshes
`latest`, `alpine`, `alpine3.23`, `debian`, `trixie`, and the matching version
aliases. Scheduled runs also refresh the `nightly` aliases. The unqualified
`latest` remains Alpine. Manually building an older release or pushing a version
tag builds that exact release and publishes its full version tags; an older
release does not replace stable or minor-version aliases.

To publish immediately, open **Actions → Build and publish frp images → Run workflow**,
select `main`, and leave `frp_version` empty for the latest upstream release.
Specify a stable version such as `0.72.0` to build it explicitly. Job summaries
record the upstream version, image tags, and pushed image digest.

Public repositories can have scheduled workflows disabled after 60 days without
repository activity. If the workflow shows `disabled_inactivity`, re-enable it
in Actions or run `gh workflow enable publish.yml`, then run it once manually.
New workflow files must first be committed and pushed to the default branch.

Local release-selection checks:

```bash
python3 -m unittest discover -s .github/tests -v
shellcheck .github/scripts/resolve-release.sh
actionlint .github/workflows/publish.yml .github/workflows/description.yml
```

## Ads

1. [腾讯云](https://cloud.tencent.com/act/cps/redirect?redirect=2446&cps_key=d09c5e921f9fcf4ac9516564262f3b99&from=console)
1. [阿里云](https://www.aliyun.com/minisite/goods?userCode=dbgo15cy)
1. [华为云](https://activity.huaweicloud.com/cps.html?fromacct=7766b6ea-375c-416d-9ca5-bdbef333b645&utm_source=V1g3MDY4NTY=&utm_medium=cps&utm_campaign=201905)
1. [Bandwagonhost/搬瓦工](https://bandwagonhost.com/aff.php?aff=41583)
1. [Vultr](https://www.vultr.com/?ref=7265819)


## Website

1. [fatedier/frp](https://github.com/fatedier/frp)
1. [wuuyh/frp](https://github.com/wuuyh/frp)
1. [frpc images on Github](https://github.com/wuuyh/frp/pkgs/container/frpc)
1. [frps images on Github](https://github.com/wuuyh/frp/pkgs/container/frps)
1. [frpc images on Docker Hub ](https://hub.docker.com/r/wuuyh/frpc)
1. [frps images on Docker Hub ](https://hub.docker.com/r/wuuyh/frps)

## License

MIT

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=wuuyh/frp&type=Date)](https://star-history.com/#wuuyh/frp&Date)
