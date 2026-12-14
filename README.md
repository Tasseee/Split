# FarmSplit

Client-side Fabric mod for Minecraft **1.21.11**.

This repository contains the reviewed FarmSplit source package in `.source/farmsplit-source.zip`. GitHub Actions extracts it, builds the remapped mod JAR with Java 21 and Gradle, then publishes the JAR.

## Download the mod

The latest successful build is published here:

[Download the latest FarmSplit JAR](https://github.com/Tasseee/Split/releases/latest/download/farmsplit-1.0.0.jar)

You can also find the build logs under the **Actions** tab.

## Build details

- Minecraft: 1.21.11
- Fabric Loader: 0.18.4
- Fabric API: 0.141.1+1.21.11
- Java: 21
- Fabric Loom: 1.14

## Payout safety

FarmSplit cannot independently verify whether a server-side economy plugin accepted `/pay`. After the server confirms the payment, use `/farmsplit confirm`; if the server rejects it, use `/farmsplit cancel`. The open balance is not cleared just by sending the command.
