# MagicNet

<!-- readmeter:views -->
![README](https://github.com/LIghtJUNction/gh-readmeter/releases/download/portfolio-readmeters/repo-998453022.gif)![README views (estimated)](https://img.shields.io/github/downloads/LIghtJUNction/gh-readmeter/portfolio-readmeters/repo-998453022.gif.svg?label=README+%E6%9F%A5%E7%9C%8B%E6%AC%A1%E6%95%B0%EF%BC%88%E4%BC%B0%E7%AE%97%EF%BC%89&style=flat-square&labelColor=24292f&color=087f70&displayAssetName=false)
<!-- /readmeter:views -->

After installing the module, add one subscription URL to get started.

[简体中文](README.zh-CN.md) · [English](README.en.md) · [Русский](README.ru.md)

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

<details>
<summary>For AI agents and developers · source, builds and verification</summary>

Recipe version: 0.3.58; current gitlink: `77136184ed43550f46cb5447941efed98889e0dd`; current Android release: [v1.9.51 / 10669](https://github.com/LIghtJUNction/MagicNet/releases/tag/v1.9.51). [Release and installation notes](docs/releases/v1.9.51.md).

The primary repository stores Markdown product contracts; `generated/magicnet-android/` pins the maintained implementation. Start with [requirements](recipes/magicnet/BUILD_PROMPT.md), [acceptance](recipes/magicnet/ACCEPTANCE.md) and [verification](recipes/magicnet/VERIFICATION.md). Independent reconstruction uses an empty implementation directory and the full recipe closure. Source, secrets and device state stay outside recipe archives.

Clone with `git clone --recurse-submodules https://github.com/LIghtJUNction/MagicNet.git`. For an existing checkout, run `git submodule update --init --recursive generated/magicnet-android`. Follow the [source build guide](generated/magicnet-android/docs/build.md), then run `kam build -j 2` inside the source submodule. The [main guide](README.md#rebuild-from-the-recipe) provides recipe validation and prompt generation commands.

[Build and release MagicNet](https://github.com/LIghtJUNction/MagicNet/actions/workflows/release.yml) supports `build`, `verify` and `publish`, `patch/minor/major` bumps, exact versions and an optional `source_ref`. Build and Android acceptance use the same immutable source and version. Publication verifies uploaded assets before updating the stable index; prereleases preserve it. See [release instructions and recovery](docs/releasing.md).

A locally built `v1.9.1 / 10619` candidate from source [`5169e071`](https://github.com/LIghtJUNction/magicnet-android/commit/5169e07155a47d16f3c5e610a8aa368cc2d08b02) has been checked on one ARM64 phone: upgrade with configuration retention, HTTPS from an ordinary app UID with a real subscription, navigation across 14 pages, a physical tap opening Zashboard with local node data, and a 10-second cellular interruption followed by 180 seconds of observation. Application HTTPS recovered after the interruption, while the strict upstream connectivity check retained an endpoint-specific degraded result. This device evidence belongs to that candidate; the newer gitlink above has separate CI evidence.

broader OEM coverage, minimum Android/WebView versions and sustained mobile performance remain open. [Verification](recipes/magicnet/VERIFICATION.md) separates these limits from completed source, emulator and device checks. Historical v1.8.0 import and v1.8.1 release evidence retain their own identities in [provenance](recipes/magicnet/PROVENANCE.md).

MagicNet uses the [MIT License](LICENSE); third-party licenses remain applicable.

</details>
