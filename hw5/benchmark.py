import time
import random
import csv
import argparse

from raid import RAID0, RAID1, RAID4, RAID5


BLOCK_SIZE = 4096
RAID_LEVELS = [RAID0, RAID1, RAID4, RAID5]


def benchmark(raid_class, workload, size_mib, trial):
    num_blocks = size_mib * 1024 * 1024 // BLOCK_SIZE

    # Initialize a fresh RAID array
    raid = raid_class()

    if num_blocks > raid.capacity:
        raise ValueError("Workload exceeds RAID capacity")

    # Generate same random data for each RAID
    rng = random.Random(42)

    data = [
        rng.randbytes(BLOCK_SIZE)
        for _ in range(num_blocks)
    ]

    # Create a list of blocks
    blocks = list(range(num_blocks))
    # Shuffle the blocks for random workload
    if workload == "random":
        random.Random(trial).shuffle(blocks)

    print(
        f"Testing {raid_class.__name__}, "
        f"{workload}, trial {trial}",
        flush=True
    )

    # Start write timer and write data to all blocks
    start = time.perf_counter()

    for block in blocks:
        raid.write(block, data[block])

    write_time = time.perf_counter() - start

    # Start read timer and read all written blocs
    start = time.perf_counter()

    received = [raid.read(block) for block in blocks]

    read_time = time.perf_counter() - start

    # Check if data is correct
    for block, result in zip(blocks, received):
        if result != data[block]:
            raise RuntimeError(f"Data mismatch at block {block}")

    # Calculate the read and write speed
    write_speed = size_mib / write_time
    read_speed = size_mib / read_time

    # Calculate the average time per block in milliseconds
    write_latency = write_time / num_blocks * 1000
    read_latency = read_time / num_blocks * 1000


    # Display results
    print(f"Write time: {write_time:.4f} s")
    print(f"Read time: {read_time:.4f} s")
    print(f"Write throughput: {write_speed:.2f} MiB/s")
    print(f"Read throughput: {read_speed:.2f} MiB/s")
    print("Data verification: PASSED\n")


    # Return results
    return [
        raid_class.__name__,
        workload,
        trial,
        size_mib,
        num_blocks,
        write_time,
        read_time,
        write_speed,
        read_speed,
        write_latency,
        read_latency
    ]


if __name__ == "__main__":
    # Allow user to choose the benchmark settings
    parser = argparse.ArgumentParser()

    parser.add_argument("--size", type=int, default=100)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--output", default="results.csv")

    args = parser.parse_args()
    # Make sure settings are valid
    if args.size <= 0 or args.trials <= 0:
        parser.error("Size and trials must be positive")
    # Create a csv file to store the results
    with open(args.output, "w", newline="") as file:
        writer = csv.writer(file)
        # Write the column names
        writer.writerow([
            "RAID",
            "Workload",
            "Trial",
            "Size_MiB",
            "Blocks",
            "Write_Time_s",
            "Read_Time_s",
            "Write_MiB_s",
            "Read_MiB_s",
            "Write_Latency_ms",
            "Read_Latency_ms"
        ])
        # Test every RAID with both workloads
        for raid_class in RAID_LEVELS:
            for workload in ["sequential", "random"]:
                for trial in range(1, args.trials + 1):
                    result = benchmark(
                        raid_class,
                        workload,
                        args.size,
                        trial
                    )
                    # Save the result after each experiment
                    writer.writerow(result)
                    file.flush()

    print(f"Results saved to {args.output}")
