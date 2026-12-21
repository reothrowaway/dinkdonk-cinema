# Job 105 · Loading the joined cinema · 21 Dec 2026

[Results](three/p82/RESULTS-105-loading.md) · [Labeled stills](three/p82/out/job105/comparisons.html) · [Visit log](three/p82/out/job105/visits.md) · [City checks](three/p82/out/job105/pulls.md)

Worktree `standby-city`, branch `perf/loading-105`, base `53b37df4b914ea0d5f5170583fa181d4140d55ca`. Review only. Both entry URLs retain the joined lobby-first build, the same auditorium initialization and the full artwork checks. The room geometry, shaders, controls, film aperture, camera timing, render scale, existing pack and shipping manifests are unchanged. No promotion, packaging, OBS control, commits or deployment.

## Texture handoff

The local [staging directory](native105/) contains 179 BC7 KTX2 files, [index.json](native105/index.json) and [SHA256SUMS](native105/SHA256SUMS). The 180 hashes are relative to that directory. The folder is ignored. The normal package and hosted file lists still need a separate decision to include it. Preserve the existing Basis and PNG assets if promoting. The browser requests the new index only with BPTC support. A missing pack falls back through the existing index.

[Generator](tools/stage-bc7-105.cjs) runs with Node from the checkout root and requires a fresh output directory. It verifies the current Basis file against its entry, runs the vendored Basis transcoder with the same BC7 target and flags as KTX2Loader, and writes each mip with lossless Zstandard compression. It reads back the KTX2 and compares each decompressed level with the transcoder output. All 303 levels passed. The index keys are the original KTX2 digests. Native filenames use the output SHA-256. No PNG was resampled or re-encoded.

The loader retains the three-slot queue, packed-map filtering, channel, color space, wrapping, anisotropy and close-detail residency. The original index still has to match the PNG path, transfer function and packing. Native data must have BC7 format, the expected dimensions and mip count, and the expected block byte count for each level. Errors return to Basis, then PNG. Manifest verification is offline. The browser does not hash every download. [Local checks](three/p82/out/job105/verify.cjs) exercise absent capability, missing index, missing file, parser rejection, wrong format, native success and double failure. They also verify both manifests.

| Decimal sizes | Bytes |
|---|---:|
| Unchanged three-v1 pack | 636,029,516 |
| Existing 179 Basis files | 179,863,860 |
| Staged BC7 files and index | 189,723,988 |
| Manifest | 24,421 |
| Added disk space with both sets | 189,748,409 |
| Total on disk for both packs | 825,777,925 |
| Original 178 KTX2 requests at cold reveal | 174,900,640 |
| 178 native requests plus index at cold reveal | 184,444,544 |
| Extra cold transfer | 9,543,904 |

The two complete texture sets differ by 9.86 MB including the native index. The close detail map is conditional. Warm KTX2 responses plus the native index used about 79 KB versus 53 KB originally. The local browser still refetched the large lobby GLB. Transfer figures are top-document Resource Timing estimates including headers. They exclude unrelated room traffic and any savings from avoiding the Basis worker download. The additional bytes can matter on a slow hosted connection. No WAN speedup is inferred.

## Method and evidence

- The owner relay was offline. The packaged real DGG relay used 18780, the isolated server 18781 and the job's own muted headless Edge 18783 for CDP. The server had cached data. Every measured link used `everyone=1`, `fps=0`, `bridge=0`, `ctl=1`, `director=0`, `streamhost=0`, the QA relay and matching server and URL weather, 2 for Snow and 6 for Blizzard. Direct auditorium visits added `room=aud`. Hardware WebGL2 on the RTX 3050 Laptop, ANGLE D3D11, 2560 × 1440 at DPR 1.
- Each pair starts in a fresh browser data directory. Warm means a new tab in that same browser after closing the first tab. Local server cache, OS cache and driver cache were not flushed. The machine was shared and load varied. The portable QA OBS was present during some earlier visits. No paired timing assumes a fixed system load. Check the per-visit clocks and power. The interrupted ns32l profile was discarded. Completed visits were retained across the restart of the QA server and relay.
- [Probe](three/p82/out/job105/probe.cjs) serves the saved original or candidate in memory with job 104 timing marks and QA-only fixed camera positions. [Runner](three/p82/out/job105/run.mjs) records loading-card removal, program links, bitmap decodes, resource timing, GL time queries, server roster and [CPU profiles](three/p82/out/job105/profiles/). The 4× check sets the same camera coordinates for both versions, then waits for close detail. No chat or crowd is injected. Real people, posters, events, animation and snowfall change between captures.
- [Summary](three/p82/out/job105/summary.json) and [tables](three/p82/out/job105/tables.md) are local. File codes use b for the original, n for native, ns for native plus scenery, cns for all three. The first number is the repeat, the second is weather and the final letter is l or a. Shader name capture was added for the later City tests. The early-switch guard changed after cns26l. It is consulted after removal of the cover on ordinary starts. Earlier switch traces are retained separately in the results.
- GPU timers sample the first 800 ms after removal in the visit log. They include work through the end of each GL task. The City table uses the eight seconds from the first observed zoom below 0.995. RAF gaps, gaps between timed GL submissions and elapsed GPU queries measure different things. No capped runs. GPU shares are measured milliseconds times 3 and 6 percent, at the observed clocks. Power, limit masks and peak memory are board-wide. These short startup samples cannot establish steady streaming performance.
- The [job 104 research](NOTES-104-loading.md) and [opportunity list](three/p82/RESULTS-104-loading.md) inform this work. Job 105 calls native textures rank 4. Job 104 listed them at 5. The shader-source specialization experiment is outside the approved brief.

## Remaining opportunities

| Rank | Decision |
|---|---|
| 1 | Excluded by the owner. No auditorium-first path. |
| 6 | Tested three-way fixture decode with rank 3. The 15 small sprites retain sorted atlas positions. A worker adds transfer and lifetime management for little additional work. |
| 7 | Skip a new atlas. It needs new UVs, gutters and mip validation, and fixtures already share a sheet. |
| 8 | Skip persistent GLB storage. Quota, CEF support, invalidation and cleanup exceed a small local change. |
| 9 | Overlap independent bounds, items and poll manifests in the scenery trial. Both main GLBs already start together. Keep the dependent pack merges ordered. |
| 10 | Skip validator changes. Local ETags already revalidate, the host already compresses text, and immediate local invalidation matters. |
| 11 | Skip range streaming. GLTFLoader needs the complete model and there is no independently drawable boot subset. |
| 12 | Skip Draco. Existing models use meshopt and conversion would require geometry and precision review. |
