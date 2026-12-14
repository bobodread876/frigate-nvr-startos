<p align="center"><img src="icon.svg" width="120" alt="Frigate NVR"></p>

# Frigate NVR on StartOS

Record video from local IP cameras on StartOS. Set a rolling time window, cap recording storage and leave space for other services. See [setup and operating instructions](instructions.md) and [upstream Frigate](https://github.com/blakeblackshear/frigate). The package ID distinguishes this recorder from the Bitcoin service named Frigate.

## Table of Contents

[Runtime](#image-and-container-runtime) · [Volumes](#volume-and-data-layout) · [Models](#file-models) · [Dependencies](#dependencies) · [Network](#network-access-and-interfaces) · [Setup](#installation-and-first-run-flow) · [Actions](#actions) · [Tasks](#tasks) · [Checks](#health-checks) · [Backup](#backups-and-restore) · [Limits](#limitations-and-differences) · [Reference](#quick-reference-for-ai-consumers)

## Image and Container Runtime

The pinned official multi-platform image runs s6 as PID 1. The launcher installs the initial camera-free configuration if absent and redirects the two upstream bootstrap password log lines to a mode 0600 file. If those lines change, startup fails for review. No camera secret is bundled.

## Volume and Data Layout

| Volume | Container path | Contents |
|---|---|---|
| config | /config | Frigate YAML, database, keys, model cache |
| private | /bootstrap | Storage target ID, optional recording limits and bootstrap password |
| media or a writable shared volume | /storage | frigate-nvr/ contains recordings, snapshots and exports |

The launcher points /media/frigate at the recorder directory. A shared mount is essential and selected by GUID. Use a dedicated volume because the entire grant is accessible to the service. It must support writing, reading and deleting video files.

## File Models

The SDK reads storage.json and login.json on the private volume. A missing first selection means service storage. The package seeds config.yml once and leaves subsequent edits to Frigate.

## Dependencies

No other StartOS service. For real use supply a LAN camera that supports a compatible video stream.

## Network Access and Interfaces

Only authenticated port 8971 is bound to the Web UI through StartOS. StartOS handles TLS. Do not expose 5000, 1984, 8554 or 8555. Cameras, optional MQTT and other integrations use outbound connections. The upstream app can check for updates and fetch models.

## Installation and First-Run Flow

Use Recording storage before first start to choose an external volume. Start the service, retrieve the initial admin password, change it in Frigate, then add a camera. Keep camera credentials off shared media.

## Actions

- **Initial password** shows the generated login in a masked field. Changing the password in Frigate leaves the initial value stale.
- **Recording storage** runs with the service stopped. Select private storage or a dedicated writeable grant. No migration or reindexing is performed.

- **Recording limits** overrides runtime retention for recording-enabled cameras when enabled. The writer checks the remuxed segment size before copying from scratch space and rotates indexed segments oldest first. A drive reserve uses filesystem free bytes. Export clips to keep them past normal expiry.

## Tasks

None. The recorder can start without a camera.

## Health Checks

An internal API request confirms that Frigate is serving requests. With limits on, a separate check reads the recording writer heartbeat and reports missing or stale checks, blocked writes and cleanup problems. Check the camera timeline separately for recording health.

## Backups and Restore

The package includes config and private volumes only. Export important clips independently. Back up the shared volume separately, then restore its grant or select its replacement with the service stopped. The recordings index alone does not hold video.

## Limitations and Differences

Defaults are one day of continuous recording, MQTT off, and object detection disabled for modest hardware. No accelerator mapping or external RTSP restream. A camera requiring a vendor cloud or a battery doorbell without RTSP may be incompatible. The Frigate name and logo belong to their owner.

## Quick Reference for AI Consumers

- Package ID `frigate-nvr`, daemon `recorder`, subcontainer `frigate`, interface `ui` on host `ui-multi`.
- `initial-password` is sensitive. Never include its result or camera configuration in a log.
- `recording-storage` accepts `target` as `private` or a writable volume ID.
- `recording-limits` accepts `enabled`, `hours`, `capacity` (GB) and `reserve` (GB) while stopped.
- Build with StartOS workspace tooling using `npm ci`, `make arm` and `make x86`. See [maintenance](UPDATING.md).
