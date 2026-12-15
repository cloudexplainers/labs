// Shared helpers for the unified-memory lab (read-only: nothing here changes a system setting).
import Foundation
import Metal

let GB = 1_000_000_000.0          // decimal gigabytes, the unit Apple's specs use
let GiB = 1_073_741_824

func gb(_ bytes: Int) -> String { String(format: "%.1f GB", Double(bytes) / GB) }
func gb(_ bytes: UInt64) -> String { gb(Int(bytes)) }
/// Memory sizes the way macOS shows them (24 GB of memory = 24 x 1,073,741,824 bytes).
func gib(_ bytes: Int) -> String { String(format: "%.1f GB", Double(bytes) / Double(GiB)) }
func ms(_ s: Double) -> String { String(format: "%.1f ms", s * 1000) }
func hex(_ p: UnsafeMutableRawPointer) -> String { "0x" + String(UInt(bitPattern: p), radix: 16) }

func sysctlInt(_ name: String) -> Int {
    var v: Int64 = 0; var size = MemoryLayout<Int64>.size
    if sysctlbyname(name, &v, &size, nil, 0) != 0 { return -1 }
    return size == 4 ? Int(Int32(truncatingIfNeeded: v)) : Int(v)
}

/// Swap in use, from vm.swapusage.
func swapUsed() -> Int {
    var x = xsw_usage(); var size = MemoryLayout<xsw_usage>.size
    sysctlbyname("vm.swapusage", &x, &size, nil, 0)
    return Int(x.xsu_used)
}

/// Pages held by the memory compressor and the page size, from host_statistics64.
func vmStats() -> (compressor: Int, wired: Int, free: Int) {
    var stats = vm_statistics64(); var count = mach_msg_type_number_t(MemoryLayout<vm_statistics64>.size / MemoryLayout<integer_t>.size)
    _ = withUnsafeMutablePointer(to: &stats) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(count)) { host_statistics64(mach_host_self(), HOST_VM_INFO64, $0, &count) } }
    let page = Int(vm_kernel_page_size)
    return (Int(stats.compressor_page_count) * page, Int(stats.wire_count) * page, Int(stats.free_count) * page)
}

/// This process's physical footprint (what Activity Monitor calls "Memory").
func physFootprint() -> Int {
    var info = task_vm_info_data_t(); var count = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / MemoryLayout<natural_t>.size)
    let kr = withUnsafeMutablePointer(to: &info) { $0.withMemoryRebound(to: integer_t.self, capacity: Int(count)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &count) } }
    return kr == KERN_SUCCESS ? Int(info.phys_footprint) : -1
}

let RUNS = 5
func median(_ a: [Double]) -> Double { let s = a.sorted(); return s[s.count / 2] }

func gpuSeconds(_ cb: MTLCommandBuffer) -> Double { cb.gpuEndTime - cb.gpuStartTime }

let device: MTLDevice = {
    guard let d = MTLCreateSystemDefaultDevice() else { fatalError("no Metal device") }
    return d
}()
let queue = device.makeCommandQueue()!

func pipeline(_ src: String, _ fn: String) -> MTLComputePipelineState {
    let lib = try! device.makeLibrary(source: src, options: nil)
    return try! device.makeComputePipelineState(function: lib.makeFunction(name: fn)!)
}

/// Run one compute kernel over n threads and wait; returns the command buffer (for timing and errors).
@discardableResult
func dispatch(_ ps: MTLComputePipelineState, _ n: Int, _ bind: (MTLComputeCommandEncoder) -> Void) -> MTLCommandBuffer {
    let cb = queue.makeCommandBuffer()!
    let enc = cb.makeComputeCommandEncoder()!
    enc.setComputePipelineState(ps)
    bind(enc)
    let w = min(ps.maxTotalThreadsPerThreadgroup, 1024)
    enc.dispatchThreads(MTLSize(width: n, height: 1, depth: 1), threadsPerThreadgroup: MTLSize(width: w, height: 1, depth: 1))
    enc.endEncoding()
    cb.commit(); cb.waitUntilCompleted()
    return cb
}

func json(_ obj: Any, to path: String) {
    let d = try! JSONSerialization.data(withJSONObject: obj, options: [.prettyPrinted, .sortedKeys])
    try! d.write(to: URL(fileURLWithPath: path))
}
