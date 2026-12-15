// bandwidth: how fast the GPU, and then the CPU, can read one big block of the shared memory pool.
// GB/s = bytes read / time, best of RUNS runs. GPU time from the GPU's own timestamps; CPU time from the wall clock.
import Foundation
import Metal

let shader = """
#include <metal_stdlib>
using namespace metal;
kernel void readall(device const float4 *x [[buffer(0)]], device float *out [[buffer(1)]],
                    constant uint &n4 [[buffer(2)]], uint i [[thread_position_in_grid]], uint threads [[threads_per_grid]]) {
    float4 s = 0;
    for (uint k = i; k < n4; k += threads) s += x[k];
    out[i] = s.x + s.y + s.z + s.w;
}
"""

@main struct Bandwidth {
    static func main() {
        let outPath = CommandLine.arguments.dropFirst().first
        let bytes = 4_000_000_000             // 4.0 GB in billions of bytes, the unit of GB/s in Apple's specs
        let n4 = UInt32(bytes / 16)
        let threads = 1 << 20
        let ps = pipeline(shader, "readall")
        let buf = device.makeBuffer(length: bytes, options: .storageModeShared)!
        let out = device.makeBuffer(length: threads * 4, options: .storageModeShared)!
        memset(buf.contents(), 1, bytes)
        var nn = n4
        print("reading \(gb(bytes)) of shared memory, best of \(RUNS) runs")
        var g: [Double] = []
        _ = dispatch(ps, threads) { $0.setBuffer(buf, offset: 0, index: 0); $0.setBuffer(out, offset: 0, index: 1); $0.setBytes(&nn, length: 4, index: 2) }
        for _ in 0..<RUNS { g.append(gpuSeconds(dispatch(ps, threads) { $0.setBuffer(buf, offset: 0, index: 0); $0.setBuffer(out, offset: 0, index: 1); $0.setBytes(&nn, length: 4, index: 2) })) }
        let gBest = g.min()!
        print(String(format: "GPU: %@  ->  %.0f GB/s", ms(gBest), Double(bytes) / gBest / GB))

        // CPU: every core reads its own slice of the same buffer.
        let cores = ProcessInfo.processInfo.activeProcessorCount
        let words = bytes / 8
        let p = buf.contents().bindMemory(to: UInt64.self, capacity: words)
        var c: [Double] = []
        var sink: UInt64 = 0
        for _ in 0...RUNS {
            let sums = UnsafeMutablePointer<UInt64>.allocate(capacity: cores)
            let t0 = DispatchTime.now().uptimeNanoseconds
            DispatchQueue.concurrentPerform(iterations: cores) { k in
                let lo = words * k / cores, hi = words * (k + 1) / cores
                var s: UInt64 = 0
                for w in lo..<hi { s &+= p[w] }
                sums[k] = s
            }
            c.append(Double(DispatchTime.now().uptimeNanoseconds - t0) / 1e9)
            for k in 0..<cores { sink &+= sums[k] }
            sums.deallocate()
        }
        c.removeFirst()                       // first run warms up the threads
        let cBest = c.min()!
        print(String(format: "CPU: %@  ->  %.0f GB/s  (%d cores)", ms(cBest), Double(bytes) / cBest / GB, cores))
        if let o = outPath {
            json(["bytes": bytes, "gpu_best_s": gBest, "gpu_gbps": Double(bytes) / gBest / GB, "gpu_runs": g,
                  "cpu_best_s": cBest, "cpu_gbps": Double(bytes) / cBest / GB, "cpu_runs": c, "cpu_cores": cores,
                  "runs": RUNS, "checksum": String(sink % 1000)], to: o)
        }
    }
}
