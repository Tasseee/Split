# FarmSplit 2.1.0

Client-side Fabric mod for **Minecraft 1.21.11** with a live HUD, earnings tracking, payout management, history, levels, a forecast dashboard and JSON backups.

## Download

[Download the latest FarmSplit JAR](https://github.com/Tasseee/Split/releases/latest/download/farmsplit-2.1.0.jar)

## Features

- Open the main menu with **O** or \`/farmsplit\`.
- Open the **FarmSplit Control Center** from the main menu.
- View estimated earnings for the next 1, 4 and 8 active hours. The estimate blends the last 60-minute income rate with the active-hour average; it is a projection, not a server guarantee.
- View today's earnings, all-time earnings, level progress and personal records.
- Create a backup of all FarmSplit statistics and settings from the Control Center.
- Restore the newest backup from the Control Center. Before restoring, FarmSplit preserves the current configuration as a separate safety copy.

Backups are stored in \`.minecraft/config/farmsplit-backups\`. FarmSplit keeps up to 25 regular timestamped backups. The main settings and statistics file remains \`.minecraft/config/farmsplit.json\`.

## Build details

- Minecraft: 1.21.11
- Fabric Loader: 0.18.4
- Fabric API: 0.141.1+1.21.11
- Java: 21
- Fabric Loom: 1.14.6

## Payout safety

FarmSplit cannot independently verify whether a server-side economy plugin accepted \`/pay\`. The automatic payout detection depends on the server's confirmation message and its configured text pattern. Check the server response and payout history after a transfer.
