# PICO 4 series via SteamVR on Linux

A PICO 4 series headset displayed the XR Interaction Toolkit 3.7.0 Starter Assets DemoScene
in Unity 6000.7.0f1 Play Mode with LinuxXR 0.3.3 and SteamVR/OpenXR 2.19.7.
This community test covers one headset and the `pico_linux` driver. Other models and
individual controller bindings remain unverified.

## Prepare the project

1. Start SteamVR and confirm that your existing Linux streaming driver connects the headset.
2. [Install LinuxXR](INSTALL.md) in a test copy of your project. Enable LinuxXR as the only
   Standalone loader, enable Initialize XR on Startup and leave runtime selection on Auto.
   Restart the Editor after native plug-in installation. The WiVRn steps can be skipped.
3. Close the Editor before launching with the script below.

## Build the optional Vulkan workaround

On the tested system Unity omitted `VK_KHR_timeline_semaphore` and crashed after the first image.
Enabling timeline semaphores with [Stridemann's Vulkan layer](https://github.com/Stridemann/Unity-XR-on-Linux-for-Meta-Quest/blob/cfc8ede76481a88b427e0eb8e3e8a26406da868d/NativeFix/vulkan_layer/force_timeline_sem.c)
allowed the session to reach `FOCUSED`. The launcher requires this locally built layer.
It applies to the launched process and its children. No system-wide installation is needed.

From the LinuxXR repository root, with a C compiler, Vulkan development headers and curl installed,
download and review the pinned source before compiling it.

```bash
curl -fLsS https://raw.githubusercontent.com/Stridemann/Unity-XR-on-Linux-for-Meta-Quest/cfc8ede76481a88b427e0eb8e3e8a26406da868d/NativeFix/vulkan_layer/force_timeline_sem.c -o scripts/steamvr/force.c
echo '671e364eff4c37218d7326e5b68226eae8bedd1fc4e62b474ff82e760d5090f5  scripts/steamvr/force.c' | sha256sum -c -
```

```bash
cc -fPIC -shared -o scripts/steamvr/force.so scripts/steamvr/force.c -ldl
./scripts/steamvr/launch.sh "$HOME/Unity/Hub/Editor/6000.7.0f1/Editor/Unity" "/path/to/project"
```

For a custom Steam library, export `LINUXXR_RUNTIME` with the absolute path to
`SteamVR/steamxr_linux64.json` before launching. The script selects Vulkan and passes
additional arguments to Unity. Starting from Unity Hub skips the workaround.

## Verify Play Mode

Open a scene with an XR Origin, press Play, wear the headset and dismiss the SteamVR dashboard.
Check the Editor log for `SteamVR/OpenXR : pico_linux` and `VISIBLE -> FOCUSED`.
If the session stays at `SYNCHRONIZED`, check whether the headset is in standby.
