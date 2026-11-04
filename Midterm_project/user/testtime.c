#include "kernel/types.h"
#include "user/user.h"

int
main(void)
{
  uint64 before;
  uint64 after;

  before = gettime(11);
  for(int i = 0; i < 1000; i++){
  getpid();
  }

  after = gettime(11);
  printf("getpid time before: %ld\n", before);
  printf("getpid time after: %ld\n", after);
  printf("time difference: %ld ticks\n", after - before);

  exit(0);
}
