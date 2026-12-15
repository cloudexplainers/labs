// zerocopy: the CPU writes numbers into one shared buffer, the GPU changes them in place, and the CPU
// reads the GPU's answer back at the same address. Then the same work the "split memory" way: copy the
// numbers into a GPU-only (private) buffer, work there, copy the answer back. GPU times are the GPU's own
// timestamps (gpuStartTime/gpuEndTime). Read-only lab: no system setting is touched.
import Foundation
import Metal

let shader = """
#include <metal_stdlib>
using namespace metal;
kernel void work(device float *x [[buffer(0)]], uint i [[thread_position_in_grid]]) { x[i] = x[i] * 2.0f + 1.0f; }
"""

@main struct ZeroCopy {
    static func main() {
        let outPath = CommandLine.arguments.dropFirst().first
        let n = GiB / 4                       // 268,435,456 floats = 1 GB as macOS counts memory
        let bytes = n * 4
        let ps = pipeline(shader, "work")
        print("GPU: \(device.name)   unified memory: \(device.hasUnifiedMemory)   (median of \(RUNS) runs)")

        // 1. Zero-copy: one shared buffer the CPU and GPU both use.
        let shared = device.makeBuffer(length: bytes, options: .storageModeShared)!
        let p = shared.contents()
        let f = p.bindMemory(to: Float.self, capacity: n)
        for i in 0..<n { f[i] = Float(i % 1000) }
        let wrote = hex(p)
        print("CPU wrote \(n.formatted()) numbers (\(gib(bytes))) at \(wrote)")
        _ = dispatch(ps, n) { $0.setBuffer(shared, offset: 0, index: 0) }   // warm-up run, not timed
        var zc: [Double] = []
        for _ in 0..<RUNS {                    // median of RUNS timed runs, each on fresh numbers
            for i in 0..<n { f[i] = Float(i % 1000) }
            zc.append(gpuSeconds(dispatch(ps, n) { $0.setBuffer(shared, offset: 0, index: 0) }))
        }
        let zeroCopy = median(zc)
        let read = hex(shared.contents())
        print("GPU changed them in place: \(ms(zeroCopy))")
        print("CPU reads the answer at   \(read)")
        print(String(format: "first numbers now: %.0f %.0f %.0f (were 0 1 2)", f[0], f[1], f[2]))

        // 2. The split-memory way: copy in, work, copy out (GPU-only private buffer, blit copies).
        let priv = device.makeBuffer(length: bytes, options: .storageModePrivate)!
        func blit(_ a: MTLBuffer, _ b: MTLBuffer) -> Double {
            let c = queue.makeCommandBuffer()!; let e = c.makeBlitCommandEncoder()!
            e.copy(from: a, sourceOffset: 0, to: b, destinationOffset: 0, size: bytes); e.endEncoding()
            c.commit(); c.waitUntilCompleted(); return gpuSeconds(c)
        }
        _ = blit(shared, priv); _ = blit(priv, shared)                    // warm-up, not timed
        var ci: [Double] = [], wk: [Double] = [], co: [Double] = []
        for _ in 0..<RUNS {
            for i in 0..<n { f[i] = Float(i % 1000) }
            ci.append(blit(shared, priv))
            wk.append(gpuSeconds(dispatch(ps, n) { $0.setBuffer(priv, offset: 0, index: 0) }))
            co.append(blit(priv, shared))
        }
        let copyIn = median(ci), work = median(wk), copyOut = median(co)
        let split = copyIn + work + copyOut
        print("split-memory way (private GPU buffer):")
        print("  copy in  \(gib(bytes))   \(ms(copyIn))")
        print("  GPU work          \(ms(work))")
        print("  copy out \(gib(bytes))   \(ms(copyOut))")
        print("  total             \(ms(split))")
        print("zero-copy way       \(ms(zeroCopy))")

        if let o = outPath {
            json(["gpu": device.name, "unified": device.hasUnifiedMemory, "numbers": n, "bytes": bytes,
                  "cpu_wrote_at": wrote, "cpu_read_at": read, "gpu_address": "0x" + String(shared.gpuAddress, radix: 16),
                  "zero_copy_s": zeroCopy, "copy_in_s": copyIn, "work_s": work, "copy_out_s": copyOut, "split_total_s": split,
                  "after_first3": [f[0], f[1], f[2]], "runs": RUNS, "zero_copy_runs": zc, "copy_in_runs": ci, "work_runs": wk, "copy_out_runs": co], to: o)
        }
    }
}
