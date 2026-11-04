#include "kernel/types.h"
#include "user/user.h"

int
main(void)
{
  uint64 before;
  uint64 after;

  // Read time already spent in pause().
  before = gettime(13);

  // Pause long enough for several timer ticks to pass.
  pause(20);
  // Read total time again.
  after = gettime(13);
  printf("pause time before: %ld\n", before);
  printf("pause time after: %ld\n", after);
  printf("time difference: %ld ticks\n", after - before);

  exit(0);
}
