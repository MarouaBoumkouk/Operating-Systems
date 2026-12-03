from disk import Disk


class RAID0:
    def __init__(self, block_size=4096, num_blocks=32768):
        self.block_size = block_size
        self.num_disks = 5

        # Create the five disks
        self.disks = [
            Disk(f"disk{i}.dat", block_size, num_blocks)
            for i in range(self.num_disks)
        ]

        # Calculate the usable storage in the blocks
        self.capacity = self.num_disks * num_blocks

    def write(self, block_num, data):
        # Find which disk and block will store the data
        disk_index = block_num % self.num_disks
        physical_block = block_num // self.num_disks

        # Write the data to selected disk
        self.disks[disk_index].write(physical_block, data)

    def read(self, block_num):
        # Find where the logical block is stored
        disk_index = block_num % self.num_disks
        physical_block = block_num // self.num_disks

        # Read from the selected disk
        return self.disks[disk_index].read(physical_block)


class RAID1:
    def __init__(self, block_size=4096, num_blocks=32768):
        self.block_size = block_size
        self.num_disks = 5

        # Create the five disks
        self.disks = [
            Disk(f"disk{i}.dat", block_size, num_blocks)
            for i in range(self.num_disks)
        ]

        # All disks store the same data
        self.capacity = num_blocks

    def write(self, block_num, data):
        # Write this data to every disk
        for disk in self.disks:
            disk.write(block_num, data)

    def read(self, block_num):
        # Read from the first disk because they all have the same data
        return self.disks[0].read(block_num)


def xor_blocks(block1, block2):
    # Apply XOR to each pair of bytes
    return bytes(a ^ b for a, b in zip(block1, block2))


class RAID4:
    def __init__(self, block_size=4096, num_blocks=32768):
        self.block_size = block_size
        self.num_disks = 5
        self.data_disks = 4
        self.parity_disk = 4

        # Create the five disks
        self.disks = [
            Disk(f"disk{i}.dat", block_size, num_blocks)
            for i in range(self.num_disks)
        ]

        # One disk is reserved for parity
        self.capacity = self.data_disks * num_blocks

    def write(self, block_num, data):
        # Find which disk and block will store the data
        disk_index = block_num % self.data_disks
        physical_block = block_num // self.data_disks

        # Read the existing data and parity
        old_data = self.disks[disk_index].read(physical_block)
        old_parity = self.disks[self.parity_disk].read(physical_block)

        # Calculate the new parity with xor
        new_parity = xor_blocks(
            xor_blocks(old_parity, old_data), data
        )

        # Write new data and updated parity
        self.disks[disk_index].write(physical_block, data)
        self.disks[self.parity_disk].write(physical_block, new_parity)

    def read(self, block_num):
        # Find where the logical block is stored
        disk_index = block_num % self.data_disks
        physical_block = block_num // self.data_disks

        return self.disks[disk_index].read(physical_block)


class RAID5:
    def __init__(self, block_size=4096, num_blocks=32768):
        self.block_size = block_size
        self.num_disks = 5
        self.data_disks = 4

        # Create the five disks
        self.disks = [
            Disk(f"disk{i}.dat", block_size, num_blocks)
            for i in range(self.num_disks)
        ]

        # Each row has four data blocks and one parity block
        self.capacity = self.data_disks * num_blocks

    def map_block(self, block_num):
        # Find the physical block
        stripe = block_num // self.data_disks
        # Find which disk will store the parity
        parity_disk = 4 - (stripe % self.num_disks)

        # Find the initial data disk
        disk_index = block_num % self.data_disks

        # Skip the parity disk
        if disk_index >= parity_disk:
            disk_index += 1

        return disk_index, stripe, parity_disk

    def write(self, block_num, data):
        disk_index, stripe, parity_disk = self.map_block(block_num)

        # Read existing data and parity
        old_data = self.disks[disk_index].read(stripe)
        old_parity = self.disks[parity_disk].read(stripe)

        # Find the updated parity
        new_parity = xor_blocks(
            xor_blocks(old_parity, old_data), data
        )

        # Write new data and updated parity
        self.disks[disk_index].write(stripe, data)
        self.disks[parity_disk].write(stripe, new_parity)

    def read(self, block_num):
        disk_index, stripe, parity_disk = self.map_block(block_num)
        # Read from the selected disk
        return self.disks[disk_index].read(stripe)
