# Updating Frigate NVR

Use stable tags from https://github.com/blakeblackshear/frigate/releases and the matching ghcr.io/blakeblackshear/frigate image without the leading v. Check both linux/arm64 and linux/amd64 in the OCI index and pin its digest in startos/manifest/index.ts. Review upstream changes to the login generator and reset paths before updating assets/start.sh. Confirm the overlay and s6 entrypoint, config schema version and permissions. Add a version node with release notes and migrations using the StartOS packaging guide.

Run npm ci, make format, npx tsc --noEmit and make. Inspect each signed package. On isolated StartOS verify fresh and upgrade logins, a test stream, a playable clip after restart, external volume loss, and config restore. Check logs for password disclosure. Recheck asset guards and existing credentials before publication.

Review the hashes and hook sites in assets/install_limits.py against the pinned Frigate image on both architectures. An unexpected source stops startup. Keep the admission check in the single recording writer before publication and preserve native timed cleanup. Test in a disposable image with a synthetic stream. Check an existing clip after upgrade with management off, then run with tight limits and verify playback, blocked writes, oldest-first eviction and health recovery.
