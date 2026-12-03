import os
class Disk:
    def __init__(self, filename, block_size=4096, num_blocks=32768):
        self.filename = filename
        self.block_size = block_size
        self.num_blocks = num_blocks

        # Create a file to simulate a physical disk
        with open(self.filename, "wb") as disk:
            disk.truncate(self.block_size * self.num_blocks)

    def write(self, block_num, data):
        # Check if the data has the correct block size
        if len(data) != self.block_size:
            raise ValueError("Invalid data size")

        # Find the position of the block
        offset = block_num * self.block_size

        # Open the disk and write the data to the correct block
        with open(self.filename, "r+b") as disk:
            disk.seek(offset)
            disk.write(data)

            # Ensure that data is written to storage
            disk.flush()
            os.fsync(disk.fileno())

    def read(self, block_num):
        # Find the position of the block
        offset = block_num * self.block_size

        # Open the disk and read data from the correct block
        with open(self.filename, "rb") as disk:
            disk.seek(offset)
            return disk.read(self.block_size)
