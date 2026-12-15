// fillpool: fill the one memory pool with GPU buffers, 2 GB at a time, and watch the whole Mac.
// Each step: allocate a shared buffer, have the GPU write every byte of it (so it really occupies memory),
// then have the GPU read every buffer held so far in one command buffer. After each step it records the
// pool's free share (kern.memorystatus_level, what `memory_pressure -Q` prints), swap in use, memory the
// compressor holds, this process's footprint, and whether the GPU's work succeeded.
// Safety: it stops early if macOS reports critical memory pressure, if free memory falls under 8 %, or if
// swap grows by more than 4 GB. Nothing is changed on the system; every buffer is freed when it exits.
import Foundation
import Metal

let shader = """
#include <metal_stdlib>
using namespace metal;
kernel void fill(device uint4 *x [[buffer(0)]], uint i [[thread_position_in_grid]]) { x[i] = uint4(i); }
kernel void readall(device const uint4 *x [[buffer(0)]], device uint *out [[buffer(1)]],
                    constant uint &n [[buffer(2)]], uint i [[thread_position_in_grid]], uint threads [[threads_per_grid]]) {
    uint4 s = 0;
    for (uint k = i; k < n; k += threads) s += x[k];
    out[i] = s.x ^ s.y ^ s.z ^ s.w;
}
"""

@main struct FillPool {
    static func main() {
        let outPath = CommandLine.arguments.dropFirst().first
        let pool = sysctlInt("hw.memsize")
        let budget = Int(device.recommendedMaxWorkingSetSize)
        let chunk = 2 * GiB
        let maxTotal = 20 * GiB
        let fillPS = pipeline(shader, "fill"), readPS = pipeline(shader, "readall")
        let threads = 1 << 18
        let out = device.makeBuffer(length: threads * 4, options: .storageModeShared)!

        print("memory pool: \(gib(pool))   GPU budget: \(gib(budget))   largest buffer: \(gib(device.maxBufferLength))")
        let swap0 = swapUsed()
        let base = ["free_pct": sysctlInt("kern.memorystatus_level"), "pressure": sysctlInt("kern.memorystatus_vm_pressure_level"),
                    "swap_used": swap0, "compressor": vmStats().compressor, "wired": vmStats().wired]
        print("before: free \(base["free_pct"]!)%   swap used \(gib(swap0))   compressed \(gib(base["compressor"]!))")
        var bufs: [MTLBuffer] = []
        var steps: [[String: Any]] = []
        var stopped = "reached \(gib(maxTotal))"
        while bufs.count * chunk < maxTotal {
            let lvl = sysctlInt("kern.memorystatus_level"), pr = sysctlInt("kern.memorystatus_vm_pressure_level")
            if pr >= 4 { stopped = "macOS reported critical memory pressure"; break }
            if lvl < 8 { stopped = "free memory fell to \(lvl)%"; break }
            if swapUsed() - swap0 > 4 * GiB { stopped = "swap grew by more than 4 GB"; break }
            let t0 = DispatchTime.now().uptimeNanoseconds
            guard let b = device.makeBuffer(length: chunk, options: .storageModeShared) else { stopped = "Metal refused the buffer"; break }
            let fcb = dispatch(fillPS, chunk / 16) { $0.setBuffer(b, offset: 0, index: 0) }
            bufs.append(b)
            let fillS = Double(DispatchTime.now().uptimeNanoseconds - t0) / 1e9
            // one command buffer that reads every buffer held so far: all of them must be in memory together
            let cb = queue.makeCommandBuffer()!
            let enc = cb.makeComputeCommandEncoder()!
            enc.setComputePipelineState(readPS)
            var n = UInt32(chunk / 16)
            for buf in bufs {
                enc.setBuffer(buf, offset: 0, index: 0); enc.setBuffer(out, offset: 0, index: 1); enc.setBytes(&n, length: 4, index: 2)
                enc.dispatchThreads(MTLSize(width: threads, height: 1, depth: 1), threadsPerThreadgroup: MTLSize(width: 1024, height: 1, depth: 1))
            }
            enc.endEncoding(); cb.commit(); cb.waitUntilCompleted()
            let held = bufs.count * chunk
            let ok = cb.status == .completed && fcb.status == .completed
            let err = (cb.error ?? fcb.error).map { ($0 as NSError).localizedDescription } ?? ""
            let readS = gpuSeconds(cb)
            let row: [String: Any] = ["gpu_holds": held, "metal_allocated": device.currentAllocatedSize, "fill_s": fillS,
                "read_all_s": readS, "ok": ok, "error": err, "free_pct": sysctlInt("kern.memorystatus_level"),
                "pressure": sysctlInt("kern.memorystatus_vm_pressure_level"), "swap_used": swapUsed(),
                "compressor": vmStats().compressor, "wired": vmStats().wired, "footprint": physFootprint(), "over_budget": held > budget]
            steps.append(row)
            let gbps = ok && readS > 0 ? String(format: "%4.0f GB/s", Double(held) / readS / GB) : "  failed"
            print(String(format: "GPU holds %@  free %2d%%  swap %@  compressed %@  read all: %@ %@%@",
                         gib(held), row["free_pct"] as! Int, gib(row["swap_used"] as! Int), gib(row["compressor"] as! Int),
                         ok ? ms(readS) : "", gbps, err.isEmpty ? "" : "  (\(err))"))
            if !ok { stopped = "the GPU's work failed: \(err)"; break }
        }
        print("stopped: \(stopped)")
        bufs.removeAll()
        if let o = outPath {
            json(["pool": pool, "gpu_budget": budget, "max_buffer": device.maxBufferLength, "chunk": chunk, "before": base,
                  "steps": steps, "stopped": stopped], to: o)
        }
    }
}
