// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Tyroonis
#pragma once
// Frame-timing rules shared by the display and input providers (no Unity dependency, unit-tested).
//
// Unity's XR SDK order per frame (IUnityXRDisplay.h): PopulateNextFrameDesc (xrWaitFrame/xrBeginFrame
// for frame N) -> main thread BeforeRender input update (camera pose) -> rendering -> SubmitCurrentFrame(N).
// So a pose sampled while frame N is open is the pose Unity renders frame N with.

#include <openxr/openxr.h>

#include <cstdint>

namespace lxr {

// Display time to predict Unity's poses for.
// openTime: predicted display time of the frame begun but not yet submitted (0 = none open).
// lastTime/period: last xrWaitFrame result. Returns 0 if no frame was ever waited for.
inline XrTime poseTargetTime(XrTime openTime, XrTime lastTime, XrDuration period) {
  if (openTime != 0) return openTime;          // the frame Unity is about to render
  if (lastTime != 0) return lastTime + period;  // between submit and the next wait: best guess
  return 0;
}

// Display intervals the runtime skipped between two consecutive predicted display times
// (0 if none, or if the input is not a forward step).
inline long skippedIntervals(XrTime prev, XrTime cur, XrDuration period) {
  if (prev <= 0 || cur <= prev || period <= 0) return 0;
  long n = static_cast<long>((cur - prev + period / 2) / period) - 1;
  return n > 0 && n < 1000 ? n : 0;
}

// The layer pose must be the pose Unity rendered the frame with; a pose is only usable if it was
// sampled while that frame was open (seq != 0 and equal).
inline bool poseBelongsToFrame(uint64_t poseSeq, uint64_t frameSeq) { return poseSeq != 0 && poseSeq == frameSeq; }

}  // namespace lxr
