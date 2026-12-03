from raid import RAID0, RAID1, RAID4, RAID5
import random


def test_raid(raid_class, expected_capacity):
    print(f"\nTesting {raid_class.__name__}")

    raid = raid_class()
    block_size = raid.block_size

    # Check the storage capacity
    assert raid.capacity == expected_capacity
    print("Capacity: PASSED")

    # Generate the same random data for each RAID
    rng = random.Random(42)
    expected_data = {}

    # Write the data to 100 blocks
    for block in range(100):
        data = rng.randbytes(block_size)
        raid.write(block, data)
        expected_data[block] = data

    # Verify all written blocks
    for block, data in expected_data.items():
        assert raid.read(block) == data

    print("Read/write: PASSED")

    # Overwrite randomly the data in 20 selected blocks
    for block in rng.sample(range(100), 20):
        data = rng.randbytes(block_size)
        raid.write(block, data)
        expected_data[block] = data

    # Check if data is still correct
    for block, data in expected_data.items():
        assert raid.read(block) == data

    print("Overwrite: PASSED")

    # Verify that an unwritten block remains zero
    assert raid.read(100) == bytes(block_size)
    print("Unwritten block: PASSED")

    # Verify if the five disks all have the same data
    if raid_class == RAID1:
        for disk in raid.disks:
            for block, data in expected_data.items():
                assert disk.read(block) == data

        print("Mirroring: PASSED")

    # Check if parity is correct
    if raid_class in (RAID4, RAID5):
        for stripe in range(25):
            parity = 0

            for disk in raid.disks:
                data = disk.read(stripe)
                parity ^= int.from_bytes(data, "little")

            assert parity == 0

        print("Parity: PASSED")

    print("ALL TESTS PASSED")

# Run tests for all four RAID levels
if __name__ == "__main__":
    test_raid(RAID0, 163840)
    test_raid(RAID1, 32768)
    test_raid(RAID4, 131072)
    test_raid(RAID5, 131072)

    print("\nAll RAID implementations passed!")
