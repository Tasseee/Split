# FarmSplit 1.2.0

Client-side Fabric mod for Minecraft **1.21.11** with a live HUD, session stats and target tracking.

The reviewed project source is stored in `.source/farmsplit-source.tar.xz.b64`. The GitHub Actions workflow decodes and extracts it, builds the remapped mod JAR with Java 21 and Gradle, uploads the JAR as a workflow artifact, and publishes successful builds as GitHub Releases.

## Download the mod

[Download the latest FarmSplit JAR](https://github.com/Tasseee/Split/releases/latest/download/farmsplit-1.2.0.jar)

The HUD can be toggled with **H** or `/farmsplit hud`. Set a target with `/farmsplit goal 5000` and remove it with `/farmsplit goal clear`.\n\nThe menu (opened with **O** or `/farmsplit`) now also has buttons to confirm or cancel a pending payout, adjust the recipient and split percentage, toggle the HUD, cycle income goals, and reset the current period.

Build logs and the temporary workflow artifact are available under the **Actions** tab.

## Build details

- Minecraft: 1.21.11
- Fabric Loader: 0.18.4
- Fabric API: 0.141.1+1.21.11
- Java: 21
- Fabric Loom: 1.14.6

## Payout safety

FarmSplit cannot independently verify whether a server-side economy plugin accepted `/pay`. After the server confirms the payment, use `/farmsplit confirm`; if the server rejects it, use `/farmsplit cancel`. The open balance is not cleared just by sending the command.
