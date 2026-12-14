# Frigate NVR

## Documentation

- [Frigate setup](https://docs.frigate.video/guides/getting_started/) covers cameras and the web interface.
- [Recording and retention](https://docs.frigate.video/configuration/record/) explains disk use and deletion.
- [Camera recommendations](https://docs.frigate.video/frigate/camera_setup/) covers video streams and codecs.

## What you get on StartOS

View and record local IP cameras in your browser. You need a camera that offers a network stream such as RTSP. Start with one camera. No cloud account is required for Frigate.

## Getting set up

1. Decide where video will live **before adding a camera**. The default uses the server's data drive. For a separate drive, give Frigate NVR read and write access to a dedicated Shared Volume in StartOS. With the service stopped, open **Actions → Recording storage**, select that volume and save. Only use a volume you trust.
2. Start Frigate NVR. When it is ready, open **Actions → Initial password**. Copy the password and open **Web UI** over HTTPS. Sign in as **admin** and change the password in Frigate's user settings. The action always shows the original generated password.
3. In Frigate, add a camera using its local stream and a camera account. Prefer H.264. Use a fixed local address and keep camera passwords private. Do not forward camera ports on your router.
4. Check the live view, wait a minute and play back a recording. Confirm the available space in Frigate's storage settings.

## Using Frigate NVR

Continuous recording is enabled for one day by default. A 2 Mbps stream uses about 22 GB a day. Set a shorter retention or use a separate drive if space is tight. Object detection starts off. CPU detection can use significant resources. Hardware passthrough is not configured.

Use a dedicated writable shared volume for footage you want to keep separately. Frigate manages the **frigate-nvr** folder on that volume. If the volume is unavailable, recording stops. Restore access to the same volume and start the service again. Switching targets does not copy recordings. Export important clips before switching.

## Limit recording storage

1. Export any clips you want to keep. Stop Frigate NVR in StartOS.
2. In **Actions → Recording limits**, enable **Manage rolling storage**. Choose the hours to keep, maximum video storage and free space to leave on the selected drive. Save and start Frigate NVR.
3. Check **Health → Recording limits** for video usage, free space and the number of segments rotated for space since startup. Check playback on the camera timeline.

The suggested settings keep up to 48 hours of continuous video across recording-enabled cameras, with a total of 25 GB for recordings and 75 GB left free. Adjust the reserve to fit your drive. Each GB is one billion bytes. Rotation removes the oldest eligible recordings first. Higher bitrates or additional cameras can shorten the window. Timed cleanup runs about every five minutes. Exports, snapshots, previews, temporary files and the database take extra space.

If the drive cannot meet the reserve, new footage can be lost until space is available. Check the health message. Other apps can still use that space. Disable managed limits to go back to the retention settings in Frigate. Reducing a limit can permanently remove recordings after startup.

## Backups and limitations

StartOS service backups include configuration, the database, camera credentials and login information. Protect these backups. Video, snapshots and exports are **excluded**. Back up a shared volume separately or download important clips before uninstalling. Restoring the service alone cannot bring footage back.

Only the authenticated web interface is exposed. Frigate connects to your configured cameras. Upstream version checks, optional models, notifications or cloud integrations may contact external servers. MQTT starts off. Avoid sharing configuration, camera links and raw logs.
