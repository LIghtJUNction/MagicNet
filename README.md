<div align="center">
  <img src="icon.png" width="112" alt="MagicNet icon">
  <h1>MagicNet</h1>

<!-- readmeter:views -->
![README](https://github.com/LIghtJUNction/gh-readmeter/releases/download/portfolio-readmeters/repo-998453022.gif)![README views (estimated)](https://img.shields.io/github/downloads/LIghtJUNction/gh-readmeter/portfolio-readmeters/repo-998453022.gif.svg?label=README+%E6%9F%A5%E7%9C%8B%E6%AC%A1%E6%95%B0%EF%BC%88%E4%BC%B0%E7%AE%97%EF%BC%89&style=flat-square&labelColor=24292f&color=087f70&displayAssetName=false)
<!-- /readmeter:views -->
  <p>After installing the module, add one subscription URL to get started.</p>

  [![Android release](https://img.shields.io/badge/Android-v1.9.52%20%2F%2010670-111111?style=flat-square&logo=android)](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.52)
  [![Recipe](https://img.shields.io/badge/recipe-0.3.58-111111?style=flat-square)](recipes/magicnet/BUILD_PROMPT.md)
  [![License](https://img.shields.io/github/license/LIghtJUNction/MagicNet?style=flat-square)](LICENSE)

  [简体中文](README.zh-CN.md) · [English](README.en.md) · [Русский](README.ru.md) · [Download](https://github.com/LIghtJUNction/MagicNet/releases) · [Evidence](recipes/magicnet/VERIFICATION.md)
</div>

## Sponsors

<p align="center">
  <a href="https://www.jtti.cc/zh?g=zzChromaOS" target="_blank" rel="sponsored noopener">
    <img src="docs/images/jtti-banner.png" alt="Jtti.cc HK/JP/US/SG CN2 Cloud Servers" width="420" />
  </a>
</p>

Special thanks to **[Jtti.cc](https://www.jtti.cc/zh?g=zzChromaOS)** for sponsoring open-source server infrastructure for MagicNet.

- Jtti.cc HK/JP/US/SG CN2 servers from 40% OFF — premium CN2 GIA / 9929 / CMIN2 routes, no overselling, top choice for web hosting.
- Jtti.cc first-hand owned hardware and IP resources — stable during peak hours, lifetime recurring discount, supports USDT / Alipay / PayPal.

MagicNet uses its own configuration by default. For advanced setups, you can choose a provider’s complete sing-box configuration and apply [configuration overrides](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/config-overrides.md).


The default imports subscription nodes into the module’s bundled policy template; it supplies no subscription or nodes. Provider mode requires one source containing a complete sing-box JSON configuration. Node lists, share links and Clash subscriptions use the default mode. Provider DNS, business rules and groups are preserved, with Android inbound, DNS loop prevention and local management API adaptations. The WebUI starts an update for existing subscriptions after saving the choice; the CLI setter only saves it and needs a subsequent subscription update. A successful update commits the new base.

Overrides use JSON Merge Patch: objects merge, arrays replace, and `null` removes a field. For example, `{"log":{"level":"info"}}` changes only the log level. Saving a draft does not activate it; use **Save and apply**. Reset removes override effects while keeping the current base. Use dedicated controls for managed inbounds and APIs. Provider mode restricts MagicNet policy controls for apps, DNS, Wi-Fi and hotspots; use overrides or return to the default mode. See [configuration sources](https://github.com/LIghtJUNction/magicnet-android/blob/3192a0f6b03e64a6fc1b0811e9d0c3d5ebce269e/docs/configuration-sources.md).

Saved source choice, committed configuration, running core and working connectivity are separate states. Connectivity checks probe specific HTTPS endpoints through the selected proxy path. Success does not establish connectivity for every app, domain or network; failure does not establish a complete traffic outage. Node latency tests do not replace actual application traffic checks.

## Also by the MagicNet maintainer: SSMCP

Want your AI assistant to work across devices? **[SSMCP (Secure Sharing MCP)](https://github.com/LIghtJUNction/ssmcp)** is a self-hostable MCP gateway and CLI. Connect selected files, commands and local MCP services to AI clients through explicitly authorized mounts. It is a separate, optional project.

[Explore SSMCP on GitHub](https://github.com/LIghtJUNction/ssmcp) · [Quickstart](https://ssmcp.lmm.best/guide/en)

## Install on your phone

<a href="https://github.com/LIghtJUNction/MagicNet/releases/latest"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-install.gif" alt="A MagicNet ZIP enters a rooted Android phone. Restart to load the module. Open the downloads." width="100%" /></a>

**For rooted Android arm64 phones with Magisk, KernelSU or APatch.** Open [the latest software release](https://github.com/LIghtJUNction/MagicNet/releases/latest) and choose your package.

| Download | Use it when |
| --- | --- |
| `MagicNet.zip` | The phone can download components during installation |
| `MagicNet-full.zip` | You need the components bundled for offline installation |

Install the ZIP in your root manager, restart, and open the module WebUI. Turn off Android **Private DNS** so DNS follows the module's configured path.

## Bring your own subscription

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#url-与本地订阅"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-subscription.gif" alt="A subscription is imported, checked and expanded into nodes A, B and C. Open the setup guide." width="100%" /></a>

Open **Subscriptions**, paste your public HTTPS subscription URL and choose **Add and enable**. MagicNet prepares and validates the configuration before applying it. Local file imports are also available. If validation fails, the previous working configuration stays in place. Subscriptions and nodes are supplied by you.

[URL and file imports](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#url-与本地订阅) · [First-use guide](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#第一次使用跟着新手引导完成)

## Optional: per-app routing

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#应用策略"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-routing.gif" alt="The browser switches from Proxy to Direct after passing through MagicNet. Other apps keep their routes. Open app policy instructions." width="100%" /></a>

For per-app adjustments, open **Apps** and choose a policy. The animation shows one browser changing its route.

| Policy | What happens |
| --- | --- |
| **Proxy** | MagicNet sends the app through the proxy |
| **Direct** | MagicNet handles the app and uses a direct outbound connection |
| **Bypass** | The app skips MagicNet's traffic and DNS capture |

You can also set [Wi-Fi rules](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#wi-fi-ssidbssid-策略) and choose the route for devices on an [existing hotspot](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#热点).

## Optional: nodes and connection checks

<a href="https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md#节点测试与自动组"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/readme-gifs-v1.0.0/magicnet-nodes.gif" alt="Select node B and watch the active exit move with the selection. Open node and status instructions." width="100%" /></a>

Use **Nodes** when you want to test latency, select a node or choose an automatic group. Then check **Overview** and **Diagnostics**. The default is **TUN**. Advanced eBPF mode depends on the device's kernel.

These loops illustrate the controls and routing choices. [Open the full user guide](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md) for configuration and troubleshooting, or [report a problem](https://github.com/LIghtJUNction/MagicNet/issues).

## One link. That is all.

<a href="https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link.mp4"><img src="https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link-preview.gif" alt="After module installation, enter one subscription URL and choose Add and enable. The input becomes a ready state, then zero manual configuration. Open the 14-second silent film." width="100%" /></a>

An illustration of the default setup after module installation: one subscription URL, **Add and enable**, then automatic configuration. The example URL and timing are illustrative.

[Download the film · 14 s, silent MP4](https://github.com/LIghtJUNction/MagicNet/releases/download/promo-2026-12-11-one-link-v1/magicnet-one-link.mp4) · [Animation source](docs/promo/one-link/)

## 作者推荐 · Author’s recommendation

- [YumeBox](https://github.com/YumeYucca/YumeBox)：基于 Mihomo 的 Android 网络代理客户端。

<details>
<summary>For AI agents and developers · source, builds and verification</summary>

MagicNet manages subscriptions, app/domain/Wi-Fi/hotspot routing, DNS, selectors and Tailscale through a multilingual web console and CLI. It supports explicit `tun|ebpf` modes, defaults to TUN, and packages a sing-box-compatible runtime for Android root/arm64 with Magisk, KernelSU or APatch.

## Start here

| Goal | Entry point |
| --- | --- |
| Install and use MagicNet | [Releases](https://github.com/LIghtJUNction/MagicNet/releases) and [v1.9.52 installation notes](docs/releases/v1.9.52.md) |
| Build the maintained implementation | [Source repository](https://github.com/LIghtJUNction/magicnet-android) and [build guide](generated/magicnet-android/docs/build.md) |
| Rebuild from requirements | [Product recipe](recipes/magicnet/BUILD_PROMPT.md) and [acceptance](recipes/magicnet/ACCEPTANCE.md) |
| Publish a version | [Release guide](docs/releasing.md) |

## Current state

| Layer | Current state |
| --- | --- |
| Published Android package | [`v1.9.52 / 10670`](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.52) |
| Recipe | `0.3.58` |
| Fixed implementation commit | `11c94022da8079c29a7b464023fa22f0e496202a` |
| Fixed sing-box core | `4899fb136d3932a4bdc92a6a93bd628424e8067f` / `1.15.0-alpha.13` |

The recipe defines required behavior; the pinned source provides the maintained implementation; Releases provide installable artifacts. [Verification](recipes/magicnet/VERIFICATION.md) records source tests, package checks, Android emulator results and physical-device observations separately.

A locally built `v1.9.1 / 10619` candidate from source [`5169e071`](https://github.com/LIghtJUNction/magicnet-android/commit/5169e07155a47d16f3c5e610a8aa368cc2d08b02) has been checked on one ARM64 phone: upgrade with configuration retention, HTTPS from an ordinary app UID with a real subscription, navigation across 14 pages, a physical tap opening Zashboard with local node data, and a 10-second cellular interruption followed by 180 seconds of observation. Application HTTPS recovered after the interruption, while the strict upstream connectivity check retained an endpoint-specific degraded result. This device evidence belongs to that candidate; the newer implementation pinned above has separate CI evidence.

Broader OEM coverage, minimum Android/WebView versions and sustained mobile performance remain open; see [verification](recipes/magicnet/VERIFICATION.md), [performance](recipes/magicnet/PERFORMANCE.md) and [Issue tracking](recipes/magicnet/ISSUE_TRIAGE_2026-11-06.md).

## Build the maintained implementation

```bash
git clone --recurse-submodules https://github.com/LIghtJUNction/MagicNet.git
cd MagicNet
git submodule update --init --recursive generated/magicnet-android
cd generated/magicnet-android
kam build -j 2
```

Follow the [build guide](generated/magicnet-android/docs/build.md) for the pinned Rust, Go, Node, Java and Android toolchains. The complete local package is `generated/magicnet-android/dist/MagicNet.zip` relative to the primary repository.

## Rebuild from the recipe

Install Git and the Recipkg CLI, then render the complete requirements for an implementation agent:

```bash
set -eu
recipkg check recipes/magicnet
recipe_tmp="$(mktemp -d)"
trap 'rm -rf "$recipe_tmp"' EXIT
recipkg pack recipes/magicnet -o "$recipe_tmp/magicnet.recipe.tar.gz"
recipkg check "$recipe_tmp/magicnet.recipe.tar.gz"
recipkg build "$recipe_tmp/magicnet.recipe.tar.gz" --lang zh-CN
```

`recipkg build` renders a prompt. The agent must implement the product and execute [ACCEPTANCE.md](recipes/magicnet/ACCEPTANCE.md). Independent reconstruction starts with an empty implementation directory and the complete Markdown dependency closure; its permitted external assets are defined in the recipe. Keep `.env`, subscriptions, credentials and private device data outside source, archives and prompts.

The eight packages cover the product, control plane, network runtime, packet engine, routing policy, web console, module delivery and shared quality requirements. [DEPENDENCIES.md](recipes/magicnet/DEPENDENCIES.md) maps their responsibilities.

## Development and release

Update affected recipes, interfaces and acceptance cases with behavior changes. Verify and push source changes before updating the primary repository's gitlink. [Build and release MagicNet](https://github.com/LIghtJUNction/MagicNet/actions/workflows/release.yml) supports `build`, `verify` and `publish`, version bumping and exact versions; [releasing.md](docs/releasing.md) owns the inputs and recovery procedure.

Local checks:

```bash
python3 scripts/check-recipes.py
python3 scripts/test-release.py
python3 scripts/test-release-plan.py
python3 scripts/test-check-recipes.py
```

## Sources and license

[SOURCE_AUDIT.md](recipes/magicnet/SOURCE_AUDIT.md) records inspected source; [PROVENANCE.md](recipes/magicnet/PROVENANCE.md) retains attribution and historical anchors, including the v1.8.0 import. MagicNet uses the [MIT License](LICENSE); third-party components retain their own licenses.

</details>
