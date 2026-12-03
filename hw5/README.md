# RAID Simulation and Performance Analysis

## 1. Project Overview

The goal of this project is to implement and compare
four different RAID levels: RAID 0, RAID 1, RAID 4,
and RAID 5.

But in this case, instead of using real physical disks,
I used five files to simulate them.

This project compares how each RAID level stores
data, its storage capacity, and its read and write
performance.

## 2. Project Files

- disk.py: Creates the disks and handles reading and writing.
- raid.py: Contains the four RAID implementations.
- test_raid.py: Tests if the RAID implementations work correctly.
- benchmark.py: Measures read and write performance.
- pilot_results.csv: Contains the initial benchmark results.
- results.csv: Contains the results of the 24 main experiments.
- final_check.csv: Contains the final benchmark verification.
- README.md: Explains the project and its results.
- .gitignore: Tells Git which files to ignore.

## 3. Disk Configuration

For this project, I used the following configuration:

- Number of disks: 5
- Block size: 4096 bytes (4 KiB)
- Number of blocks per disk: 32768
- Capacity per disk: 128 MiB
- Total physical capacity: 640 MiB

Each disk is represented by a file named disk0.dat
through disk4.dat.

I chose 128 MiB per disk to have enough space
when I run the 100 MiB benchmark, including RAID 1,
which stores the same data into the five disks.

To find the position of a block inside a disk,
the program uses the formula:

    offset = block_num * block_size

The program uses seek() to move to the correct
position before reading or writing data.
After each write, I used flush() and fsync()
to synchronize the data with storage.

## 4. RAID Implementations

### RAID 0 - Striping

RAID 0 shares data across all five disks.
Each disk stores different blocks of data.
To find where a logical block is stored,
I used the following formulas:

    disk_index = block_num % 5
    physical_block = block_num // 5

For example, logical block 13 is stored on
disk 3 at physical block 2.

RAID 0 uses the entire storage capacity but
does not provide redundancy.

### RAID 1 - Mirroring

RAID 1 stores the same data on all five disks.

When writing data, the program writes to every
disk. When reading, it only reads from the first
disk because all five disks contain the same data.

The logical block number is the same as the
physical block number.

This provides redundancy, but the usable
capacity is equal to the capacity of one disk.

### RAID 4 - Dedicated Parity

RAID 4 uses four disks to store data and
reserves disk 4 to store parity.

To find the location of the data, I used:

    disk_index = block_num % 4
    physical_block = block_num // 4

When writing new data, the program reads
the old data and the old parity.

It then calculates the new parity using XOR:

    new_parity = old_parity XOR old_data XOR new_data

Finally, the program writes the new data
and updates the parity.

Each logical write requires two physical
reads and two physical writes.

### RAID 5 - Distributed Parity

RAID 5 works similarly to RAID 4. The main
difference is that parity is distributed
across all five disks.

To find the location of the data and parity,
I used the following formulas:

    stripe = block_num // 4
    parity_disk = 4 - (stripe % 5)
    disk_index = block_num % 4

    if disk_index >= parity_disk:
        disk_index += 1

The parity disk changes for every stripe.
The program skips the parity disk when
selecting the disk that will store the data.

RAID 5 uses the same XOR calculation as RAID 4.
Distributing parity helps avoid relying on
one dedicated parity disk for every write.

## 5. Storage Efficiency

Each disk has a capacity of 128 MiB.
The total capacity of the five disks is 640 MiB.

Storage efficiency is calculated using:

    Efficiency = (Usable capacity / Total capacity) * 100

| RAID Level | Total Capacity | Usable Capacity | Efficiency |
|------------|----------------|-----------------|------------|
| RAID 0 | 640 MiB | 640 MiB | 100% |
| RAID 1 | 640 MiB | 128 MiB | 20% |
| RAID 4 | 640 MiB | 512 MiB | 80% |
| RAID 5 | 640 MiB | 512 MiB | 80% |

RAID 0 provides the most usable storage because
it does not store redundant information.

RAID 1 provides the least usable storage because
the same data is copied onto all five disks.

RAID 4 and RAID 5 provide a balance between
storage capacity and redundancy.

## 6. How to Run the Program

### Requirements

The project was developed and tested using:

- Windows 11
- Ubuntu through WSL
- Python 3.14.4
- Git for local version control

No external Python libraries are required.

The program uses the following standard libraries:

- os: Used to synchronize written data.
- time: Used to measure execution time.
- random: Used to generate data and random workloads.
- csv: Used to save benchmark results.
- argparse: Used to configure benchmark settings.

Python does not require a separate compilation step.

### Run the Correctness Tests

Run the following command:

```bash
python3 test_raid.py
```

### Run a Small Benchmark

```bash
python3 benchmark.py --size 1 --trials 1 --output pilot_results.csv
```

### Run the Full Benchmark

```bash
python3 benchmark.py --size 100 --trials 3 --output results.csv
```

The size argument represents the workload size in MiB.

The trials argument represents the number of times
each experiment is repeated.

The output argument specifies the CSV file where
the results will be saved.

Running a new experiment creates fresh simulated
disks and resets their previous contents.

The output CSV file is also overwritten if it
already exists.

## 7. Correctness Testing

Before running the benchmarks, I tested all four
RAID implementations to make sure they worked correctly.

The automated testing program performs the following:

- Checks the storage capacity of each RAID.
- Writes random data to 100 logical blocks.
- Reads the data and verifies its correctness.
- Overwrites 20 randomly selected blocks.
- Checks if the data is still correct.
- Checks if unwritten blocks remain zero.
- Verifies all mirrored copies for RAID 1.
- Verifies parity for RAID 4 and RAID 5.

To verify parity, the program performs XOR on
all five blocks in each tested stripe.

If parity is correct, the result should be zero.

All four RAID implementations passed these tests.

The tests were also repeated after simplifying
the code comments and removing a duplicate RAID4
class. All tests passed again.

## 8. Benchmark Methodology

The purpose of the benchmark is to compare
the read and write performance of each RAID level
under the same conditions.

I used two different workloads:

### Sequential Workload

The program accesses logical blocks in order,
starting from block 0.

For example:

    0, 1, 2, 3, 4, 5, ...

This represents operations such as writing
or reading a large file.

### Random Workload

The program accesses the same logical blocks
in a random order.

For example:

    4, 1, 7, 2, 0, 6, ...

This represents operations where different
locations are accessed without a specific order.

Each block is accessed once during the write phase
and once during the read phase.

Comparing these two workloads helps determine
how the access order affects RAID performance.

### Why These Workloads Are Useful

The random workload spreads writes across many
different stripes. In RAID 4, every write still
updates parity on disk 4, while RAID 5 spreads
the parity writes across all five disks. This can
show whether the dedicated parity disk becomes
a bottleneck.

The sequential workload shows how much each RAID
level benefits when blocks are accessed in order,
for example from operating system read-ahead.
Comparing both shows how sensitive each RAID
level is to the access pattern.

### Benchmark Configuration

| Parameter | Value |
|-----------|-------|
| Number of disks | 5 |
| Block size | 4096 bytes |
| Capacity per disk | 128 MiB |
| Workload size | 100 MiB |
| Logical blocks per experiment | 25600 |
| Workloads | Sequential and random |
| Repetitions per workload | 3 |
| Total experiments | 24 |

The number of logical blocks is calculated using:

    num_blocks = size_mib * 1024 * 1024 // block_size

I used the same logical data size and the same
randomly generated data for each RAID level.

A fixed random seed was used to make the data
reproducible. Random access orders were generated
using the trial number as the seed.

Each experiment starts with fresh simulated disks.

I used time.perf_counter() to measure the total
write and read execution times separately.

Data generation and correctness verification
were performed outside the measured sections.

To make the comparison consistent, every physical
write uses flush() and fsync().

### Performance Metrics

The benchmark measures:

- Total write execution time.
- Total read execution time.
- Write throughput in MiB/s.
- Read throughput in MiB/s.
- Average write time per logical block.
- Average read time per logical block.

Throughput is calculated using:

    Throughput = Data size / Execution time

Average latency in milliseconds is calculated using:

    Latency = Execution time / Number of blocks * 1000

## 9. Experimental Results

### Pilot Experiment

Before running the full benchmark, I performed
a smaller experiment using 1 MiB of data.

The purpose was to verify that the benchmarking
program worked correctly and estimate the time
needed for the full benchmark.

All eight pilot experiments passed.

### Full Benchmark

The full benchmark used 100 MiB of data for
each experiment, with three repetitions for
each RAID level and workload.

All 24 experiments completed successfully,
and all written data was verified.

The complete results are available in results.csv.

### Average Execution Time

The following table presents the average
execution time across three trials.

| RAID | Workload | Write Time (s) | Read Time (s) |
|------|----------|----------------|---------------|
| RAID 0 | Sequential | 78.25 | 0.6774 |
| RAID 0 | Random | 75.79 | 0.9391 |
| RAID 1 | Sequential | 428.54 | 0.7557 |
| RAID 1 | Random | 449.82 | 1.0857 |
| RAID 4 | Sequential | 180.19 | 0.6258 |
| RAID 4 | Random | 163.40 | 0.7411 |
| RAID 5 | Sequential | 147.89 | 0.5644 |
| RAID 5 | Random | 146.84 | 0.7128 |

### Average Write Throughput

| RAID Level | Sequential (MiB/s) | Random (MiB/s) |
|------------|--------------------|----------------|
| RAID 0 | 1.29 | 1.32 |
| RAID 1 | 0.23 | 0.22 |
| RAID 4 | 0.55 | 0.61 |
| RAID 5 | 0.68 | 0.68 |

### Average Read Throughput

| RAID Level | Sequential (MiB/s) | Random (MiB/s) |
|------------|--------------------|----------------|
| RAID 0 | 147.65 | 106.66 |
| RAID 1 | 132.94 | 92.48 |
| RAID 4 | 161.01 | 135.44 |
| RAID 5 | 177.29 | 140.33 |

The throughput values are averages of the
three individual trial throughputs, rounded
for presentation.

## 10. Performance Analysis

### Write Performance

RAID 0 had the best write performance for
both sequential and random workloads.

This makes sense because RAID 0 only needs
to write data to one physical disk for
each logical write.

RAID 1 had the slowest write performance.

This is because the same data must be written
to all five disks. Each physical write also
requires synchronization with storage.

RAID 4 and RAID 5 were slower than RAID 0
but faster than RAID 1 in my experiments.

Both RAID levels need to read the old data
and parity before writing the new data
and updated parity.

The following table shows the number of
simulated physical operations required
for one logical write in my implementation.

| RAID Level | Physical Reads | Physical Writes |
|------------|----------------|-----------------|
| RAID 0 | 0 | 1 |
| RAID 1 | 0 | 5 |
| RAID 4 | 2 | 2 |
| RAID 5 | 2 | 2 |

This helps explain the differences in
write performance.

### Read Performance

RAID 5 had the highest average read throughput
for both sequential and random workloads.

However, the differences between RAID levels
were much smaller for reading than for writing.

This is because all four implementations
only perform one physical read for each
logical read request.

RAID 4 and RAID 5 do not need to read parity
during a normal read operation.

Reading was also much faster than writing.
One possible explanation is that the operating
system cached the data during the write phase.

Unlike writing, reading does not require fsync().

### Sequential vs Random Workloads

Sequential reading was faster than random
reading for all four RAID levels.

This may be because the operating system
can access consecutive data more efficiently.

For writing, the results were different.

RAID 0 and RAID 4 had slightly better random
write throughput than sequential write throughput.

RAID 5 had similar results for both workloads,
while RAID 1 was slightly faster sequentially.

I think these differences may be related
to operating system caching, file allocation,
storage behavior and other system activity.

The experiment does not establish that random
writing is generally faster than sequential writing.

### RAID 4 vs RAID 5

RAID 4 and RAID 5 have the same storage
efficiency of 80%.

However, RAID 4 always stores parity on
disk 4, while RAID 5 distributes parity
across all five disks.

In my full benchmark, RAID 5 had better
average read and write performance than RAID 4.

The distributed parity design is intended
to reduce the dedicated parity disk bottleneck.

However, since my simulation uses regular files
and performs operations one at a time, I cannot
conclude that distributed parity alone caused
the observed performance differences.

### Different Workload Sizes

I also compared the 1 MiB pilot run with the
100 MiB full run. The pilot used only one trial,
so these numbers are less reliable.

| RAID | Write MiB/s (1 MiB, seq / rand) | Write MiB/s (100 MiB, seq / rand) |
|------|-------------------------------|---------------------------------|
| RAID 0 | 1.26 / 1.21 | 1.29 / 1.32 |
| RAID 1 | 0.26 / 0.29 | 0.23 / 0.22 |
| RAID 4 | 0.65 / 0.65 | 0.55 / 0.61 |
| RAID 5 | 0.66 / 0.63 | 0.68 / 0.68 |

The ranking stayed the same at both sizes:
RAID 0 was fastest and RAID 1 was slowest.
This suggests that write time is mostly set by
the number of fsync() calls per logical write,
not by the workload size.

## 11. Comparison with Textbook Theory

Chapter 38 of Operating Systems: Three Easy Pieces
explains the different RAID designs and compares
their capacity, reliability and performance.

Some of my results agree with the textbook theory.

RAID 0 provides the highest storage efficiency
because it does not store redundant information.

RAID 1 sacrifices storage capacity because
it stores multiple copies of the same data.

RAID 4 and RAID 5 provide redundancy using
parity while sacrificing the equivalent
capacity of one disk.

The textbook also explains that small writes
in parity-based RAID systems require additional
operations to update parity.

This is consistent with my RAID 4 and RAID 5
implementations, which perform two reads
and two writes for every logical write.

However, some performance results are different
from what would be expected from real RAID systems.

Real RAID systems can perform operations on
multiple physical disks at the same time.

My implementation performs these operations
sequentially using regular files on the same
underlying storage system.

My RAID 1 configuration also uses five-way
mirroring instead of traditional two-way mirroring.

These differences explain why the theoretical
performance rankings may not exactly match
my experimental results.

## 12. Limitations

There are several limitations in this project:

- The simulated disks are regular files, not separate
  physical disks.

- Disk operations are performed sequentially rather
  than in parallel.

- The operating system may cache recently written data,
  which can affect read performance.

- Using fsync() after every physical write increases
  write execution time.

- Disk failures and data recovery are not implemented.

- Requests beyond the available storage capacity
  are not handled by the RAID read and write methods.

- Only one block size was used for the experiments.

Because of these limitations, the results represent
the performance of my simulator rather than the
exact performance of real RAID hardware.

- disk.py opens and closes the file on every
  read and write, and this overhead is included
  in the measured times.

## 13. Conclusion

This project helped me understand how different
RAID levels organize and store data.

RAID 0 provided the best write performance
and the highest storage efficiency in my experiments.

RAID 1 provided the lowest storage efficiency
and write performance because it copies the
same data onto all five disks.

RAID 4 and RAID 5 provided a balance between
storage capacity and redundancy.

RAID 5 also achieved the highest average read
throughput in my experiments.

Overall, I learned that choosing a RAID level
depends on the importance of performance,
storage capacity and data protection.

I also learned how to use XOR to calculate
and update parity, map logical blocks to
physical locations, and design reproducible
performance experiments.

## 14. References

- R. H. Arpaci-Dusseau and A. C. Arpaci-Dusseau,
  *Operating Systems: Three Easy Pieces*, Chapter 38:
  Redundant Arrays of Inexpensive Disks (RAIDs).
  https://pages.cs.wisc.edu/~remzi/OSTEP/file-raid.pdf
- Python documentation for os.fsync, time.perf_counter
  and random. https://docs.python.org/3/

## 15. Group Members and Collaboration

- Maroua Boumkouk
- Oluchi Okeke


Collaborators outside the group: [None / list names]

## 16. AI Use

I used Claude (Anthropic) to review the project
before submitting. It checked the code, the tests
and the averages in this README. I made these changes
based on the review: fixed four rounding errors in the
result tables, fixed typos, added the "Why These
Workloads Are Useful" and "Different Workload Sizes"
sections, and added the references.
