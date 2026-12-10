package dev.shiva.nexus;

import java.util.Arrays;

/**
 * High-resolution JVM microbenchmark harness with JIT warmup and percentile emission.
 */
public final class MicroBench {

    private MicroBench() {}

    public record BenchResult(String name, int iterations, long p50Ns, long p95Ns, long p99Ns, double opsPerSec) {
        public String toJson() {
            return String.format(
                "{\"name\":\"%s\",\"iterations\":%d,\"p50Ns\":%d,\"p95Ns\":%d,\"p99Ns\":%d,\"opsPerSec\":%.2f}",
                name, iterations, p50Ns, p95Ns, p99Ns, opsPerSec
            );
        }
    }

    public static BenchResult measure(String name, int warmup, int iterations, Runnable workload) {
        if (iterations <= 0) {
            throw new IllegalArgumentException("iterations must be > 0");
        }
        for (int i = 0; i < warmup; i++) {
            workload.run();
        }
        long[] samples = new long[iterations];
        long totalStart = System.nanoTime();
        for (int i = 0; i < iterations; i++) {
            long t0 = System.nanoTime();
            workload.run();
            samples[i] = System.nanoTime() - t0;
        }
        long totalNs = Math.max(1L, System.nanoTime() - totalStart);
        Arrays.sort(samples);

        long p50 = samples[Math.min(iterations - 1, (int) Math.ceil(0.50 * iterations) - 1)];
        long p95 = samples[Math.min(iterations - 1, (int) Math.ceil(0.95 * iterations) - 1)];
        long p99 = samples[Math.min(iterations - 1, (int) Math.ceil(0.99 * iterations) - 1)];
        double opsPerSec = (iterations * 1_000_000_000.0) / totalNs;
        return new BenchResult(name, iterations, p50, p95, p99, opsPerSec);
    }

    public static void main(String[] args) {
        BenchResult shaWorkload = measure("fnv1a-64-hash-4kb", 500, 2000, () -> {
            long hash = 0xcbf29ce484222325L;
            for (int i = 0; i < 256; i++) {
                hash ^= (i & 0xff);
                hash *= 0x100000001b3L;
            }
            if (hash == 42L) {
                throw new AssertionError("unreachable");
            }
        });
        System.out.println(shaWorkload.toJson());
    }
}
